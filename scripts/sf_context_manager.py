#!/usr/bin/env python3
"""Governed SkillFoundry project-context intake and human approval gate.

This tool does not connect directly to Teams, Outlook, meeting systems, or
ChatGPT. Approved adapters such as Power Automate/Copilot Studio export a
small JSON envelope. The tool validates project identity and provenance,
stages the envelope in the customer project's Inbox, and only writes an
approved projection into project Context after an explicit human approval
command.

Stdlib only. Customer content is never written into the central SkillFoundry
repository by this tool.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import project_context
from project_identity import ProjectIdentityError, read_project_identity, validate_project_id
from work_project_layout import project_areas

ENVELOPE_SCHEMA_VERSION = 1
RECORD_SCHEMA_VERSION = 1
MAX_ENVELOPE_BYTES = 4 * 1024 * 1024
SOURCE_TYPES = {
    "teams",
    "email",
    "meeting",
    "call",
    "chatgpt",
    "copilot",
    "document",
    "manual",
    "other",
}
ALLOWED_ENVELOPE_KEYS = {
    "schema_version",
    "project_id",
    "source_type",
    "source_system",
    "source_id",
    "occurred_at",
    "captured_at",
    "captured_by",
    "title",
    "summary",
    "content",
    "source_locator",
    "participants",
    "tags",
}
CONTRACT_REL = "skill-foundry-central/contracts/PROJECT_CONTEXT_MANAGER.md"
SCHEMA_REL = "skill-foundry-central/contracts/context-ingestion-envelope.schema.json"
TASK_REGISTER_REL = "governance/TASK_REGISTER.json"


class ContextManagerError(Exception):
    """Expected, user-facing context-manager problem."""


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ContextManagerError(f"{field} must be a non-empty ISO-8601 timestamp")
    raw = value.strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContextManagerError(f"{field} is not a valid ISO-8601 timestamp: {raw}") from exc
    if parsed.tzinfo is None:
        raise ContextManagerError(f"{field} must include a timezone offset or Z")
    return parsed.astimezone(timezone.utc)


def _required_string(data: dict, key: str, max_len: int = 20000) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ContextManagerError(f"{key} must be a non-empty string")
    stripped = value.strip()
    if len(stripped) > max_len:
        raise ContextManagerError(f"{key} exceeds maximum length {max_len}")
    return stripped


def _optional_string(data: dict, key: str, max_len: int = 20000, preserve: bool = False) -> str | None:
    if key not in data or data[key] is None:
        return None
    value = data[key]
    if not isinstance(value, str):
        raise ContextManagerError(f"{key} must be a string when provided")
    candidate = value if preserve else value.strip()
    if len(candidate) > max_len:
        raise ContextManagerError(f"{key} exceeds maximum length {max_len}")
    return candidate


def _string_list(data: dict, key: str, max_items: int = 200) -> list[str]:
    if key not in data or data[key] is None:
        return []
    value = data[key]
    if not isinstance(value, list) or len(value) > max_items:
        raise ContextManagerError(f"{key} must be a list with at most {max_items} items")
    out: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ContextManagerError(f"{key} items must be non-empty strings")
        out.append(item.strip())
    return out


def validate_envelope(data: object) -> dict:
    if not isinstance(data, dict):
        raise ContextManagerError("context envelope must be a JSON object")
    unknown = sorted(set(data) - ALLOWED_ENVELOPE_KEYS)
    if unknown:
        raise ContextManagerError("unexpected envelope fields: %s" % ", ".join(unknown))
    if data.get("schema_version") != ENVELOPE_SCHEMA_VERSION:
        raise ContextManagerError(
            f"schema_version must be {ENVELOPE_SCHEMA_VERSION}; found {data.get('schema_version')!r}"
        )
    try:
        project_id = validate_project_id(data.get("project_id"))
    except ProjectIdentityError as exc:
        raise ContextManagerError(str(exc)) from exc
    source_type = _required_string(data, "source_type", 40).lower()
    if source_type not in SOURCE_TYPES:
        raise ContextManagerError("source_type must be one of: %s" % ", ".join(sorted(SOURCE_TYPES)))
    occurred = parse_timestamp(data.get("occurred_at"), "occurred_at")
    captured = parse_timestamp(data.get("captured_at"), "captured_at")
    if captured < occurred:
        raise ContextManagerError("captured_at must not be earlier than occurred_at")

    normalized = {
        "schema_version": ENVELOPE_SCHEMA_VERSION,
        "project_id": project_id,
        "source_type": source_type,
        "source_system": _required_string(data, "source_system", 200),
        "source_id": _required_string(data, "source_id", 500),
        "occurred_at": data["occurred_at"].strip(),
        "captured_at": data["captured_at"].strip(),
        "captured_by": _required_string(data, "captured_by", 200),
        "title": _required_string(data, "title", 1000),
        "summary": _required_string(data, "summary", 20000),
    }
    content = _optional_string(data, "content", 2_000_000, preserve=True)
    locator = _optional_string(data, "source_locator", 4000)
    participants = _string_list(data, "participants")
    tags = _string_list(data, "tags")
    if content is not None:
        normalized["content"] = content
    if locator is not None:
        normalized["source_locator"] = locator
    if participants:
        normalized["participants"] = participants
    if tags:
        normalized["tags"] = tags
    return normalized


def canonical_envelope_bytes(envelope: dict) -> bytes:
    return (json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def envelope_sha256(envelope: dict) -> str:
    return hashlib.sha256(canonical_envelope_bytes(envelope)).hexdigest()


def identity_key(envelope: dict) -> str:
    return "%s|%s|%s" % (envelope["project_id"], envelope["source_type"], envelope["source_id"])


def load_envelope_file(path: Path) -> dict:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise ContextManagerError(f"cannot read context envelope {path}: {exc}") from exc
    if len(raw) > MAX_ENVELOPE_BYTES:
        raise ContextManagerError(f"context envelope exceeds {MAX_ENVELOPE_BYTES} bytes")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContextManagerError(f"context envelope is not valid UTF-8 JSON: {exc}") from exc
    return validate_envelope(data)


def resolve_project(project_root: Path | None) -> dict:
    if project_root is None:
        try:
            state = project_context.load_state()
            record = project_context.active_record_from_state(state)
        except Exception as exc:
            raise ContextManagerError(f"could not resolve active project: {exc}") from exc
        if record is None:
            raise ContextManagerError("no active project; use project-context open or provide --project-root")
        return record

    root = project_root.expanduser().resolve()
    if not root.is_dir():
        raise ContextManagerError(f"project root does not exist: {root}")
    try:
        identity = read_project_identity(root)
    except ProjectIdentityError as exc:
        raise ContextManagerError(str(exc)) from exc
    if identity is None:
        raise ContextManagerError(
            f"project identity is missing at {root / '.skillfoundry/project.json'}; initialize/activate the project first"
        )
    areas = project_areas(root)
    return {
        "id": root.name,
        "project_id": identity["project_id"],
        "path": str(root),
        "layout": areas.get("layout"),
        "areas": areas,
    }


def _required_project_area(record: dict, name: str) -> Path:
    value = (record.get("areas") or {}).get(name)
    if not value:
        raise ContextManagerError(
            f"project has no {name} area; context automation requires the current Work project layout"
        )
    path = Path(value).expanduser().resolve()
    if not path.is_dir():
        raise ContextManagerError(f"project {name} area does not exist: {path}")
    return path


def context_dirs(record: dict) -> tuple[Path, Path]:
    inbox = _required_project_area(record, "inbox")
    context = _required_project_area(record, "context")
    return inbox / "context-intake" / "pending", context / "context-intake" / "approved"


def safe_component(value: str, limit: int = 80) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip())
    safe = re.sub(r"-+", "-", safe).strip("-._")
    return (safe or "item")[:limit]


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContextManagerError(f"cannot read valid context record {path}: {exc}") from exc


def _iter_json(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(p for p in directory.glob("*.json") if p.is_file())


def _record_identity(record: dict) -> tuple[str | None, str | None]:
    return record.get("identity_key"), record.get("envelope_sha256")


def find_existing(record: dict, key: str, digest: str) -> tuple[str, Path] | None:
    pending_dir, approved_dir = context_dirs(record)
    for state, directory in (("approved", approved_dir), ("pending", pending_dir)):
        for path in _iter_json(directory):
            raw = _read_json(path)
            item = validate_approved_record(raw, record) if state == "approved" else validate_pending_record(raw, record)
            item_key, item_digest = _record_identity(item)
            if item_key != key:
                continue
            if item_digest == digest:
                return state, path
            raise ContextManagerError(
                f"source identity conflict for {key}: existing {state} record has a different digest ({path})"
            )
    return None


def _write_exclusive_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    try:
        with path.open("x", encoding="utf-8") as handle:
            handle.write(serialized)
    except FileExistsError as exc:
        raise ContextManagerError(f"refusing to overwrite existing context record: {path}") from exc


def ingest_envelope(envelope: dict, record: dict) -> tuple[str, Path]:
    if envelope["project_id"] != record["project_id"]:
        raise ContextManagerError(
            "cross-project context blocked: envelope project_id %s does not match active/target project_id %s"
            % (envelope["project_id"], record["project_id"])
        )
    digest = envelope_sha256(envelope)
    key = identity_key(envelope)
    existing = find_existing(record, key, digest)
    if existing is not None:
        return "already-%s" % existing[0], existing[1]

    pending_dir, _ = context_dirs(record)
    name = "%s-%s-%s.json" % (
        safe_component(envelope["source_type"], 30),
        safe_component(envelope["source_id"], 80),
        digest[:12],
    )
    path = pending_dir / name
    wrapper = {
        "record_schema_version": RECORD_SCHEMA_VERSION,
        "state": "PENDING_HUMAN_REVIEW",
        "ingested_at": utc_now_iso(),
        "project_id": record["project_id"],
        "identity_key": key,
        "envelope_sha256": digest,
        "envelope": envelope,
    }
    _write_exclusive_json(path, wrapper)
    return "pending", path


def validate_pending_record(data: object, record: dict) -> dict:
    if not isinstance(data, dict) or data.get("record_schema_version") != RECORD_SCHEMA_VERSION:
        raise ContextManagerError("pending record has an unsupported record schema")
    if data.get("state") != "PENDING_HUMAN_REVIEW":
        raise ContextManagerError("record is not in PENDING_HUMAN_REVIEW state")
    envelope = validate_envelope(data.get("envelope"))
    digest = envelope_sha256(envelope)
    if data.get("envelope_sha256") != digest:
        raise ContextManagerError("pending record envelope digest mismatch; record may have been modified")
    if data.get("identity_key") != identity_key(envelope):
        raise ContextManagerError("pending record identity_key mismatch")
    if envelope["project_id"] != record["project_id"] or data.get("project_id") != record["project_id"]:
        raise ContextManagerError("cross-project approval blocked by project identity mismatch")
    return {**data, "envelope": envelope, "envelope_sha256": digest}


def validate_approved_record(data: object, record: dict) -> dict:
    if not isinstance(data, dict) or data.get("record_schema_version") != RECORD_SCHEMA_VERSION:
        raise ContextManagerError("approved record has an unsupported record schema")
    if data.get("state") != "APPROVED_PROJECT_CONTEXT":
        raise ContextManagerError("record is not in APPROVED_PROJECT_CONTEXT state")
    envelope = validate_envelope(data.get("envelope"))
    digest = envelope_sha256(envelope)
    if data.get("envelope_sha256") != digest:
        raise ContextManagerError("approved record envelope digest mismatch; record may have been modified")
    if data.get("identity_key") != identity_key(envelope):
        raise ContextManagerError("approved record identity_key mismatch")
    if envelope["project_id"] != record["project_id"] or data.get("project_id") != record["project_id"]:
        raise ContextManagerError("cross-project approved context blocked by project identity mismatch")
    return {**data, "envelope": envelope, "envelope_sha256": digest}


def _ensure_pending_path(path: Path, pending_dir: Path) -> Path:
    resolved = path.expanduser().resolve()
    try:
        resolved.relative_to(pending_dir.resolve())
    except ValueError as exc:
        raise ContextManagerError(f"approval input must be under {pending_dir}") from exc
    if not resolved.is_file():
        raise ContextManagerError(f"pending record does not exist: {resolved}")
    return resolved


def _frontmatter_value(value: object) -> str:
    text = str(value).replace("\r", " ").replace("\n", " ").strip()
    return json.dumps(text, ensure_ascii=False)


def render_approved_markdown(approved: dict) -> str:
    env = approved["envelope"]
    lines = [
        "---",
        "context_record_schema_version: %s" % RECORD_SCHEMA_VERSION,
        "state: APPROVED_PROJECT_CONTEXT",
        "project_id: %s" % env["project_id"],
        "source_type: %s" % env["source_type"],
        "source_system: %s" % _frontmatter_value(env["source_system"]),
        "source_id: %s" % _frontmatter_value(env["source_id"]),
        "occurred_at: %s" % env["occurred_at"],
        "captured_at: %s" % env["captured_at"],
        "approved_at: %s" % approved["approved_at"],
        "approved_by: %s" % _frontmatter_value(approved["approved_by"]),
        "envelope_sha256: %s" % approved["envelope_sha256"],
        "---",
        "",
        "# %s" % env["title"],
        "",
        "## Summary",
        "",
        env["summary"],
        "",
        "## Provenance",
        "",
        "- Source type: `%s`" % env["source_type"],
        "- Source system: %s" % env["source_system"],
        "- Source ID: `%s`" % env["source_id"],
        "- Captured by: %s" % env["captured_by"],
        "- Approval reason: %s" % approved["approval_reason"],
    ]
    if env.get("source_locator"):
        lines.append("- Source locator: %s" % env["source_locator"])
    if env.get("participants"):
        lines.append("- Participants: %s" % ", ".join(env["participants"]))
    if env.get("tags"):
        lines.append("- Tags: %s" % ", ".join(env["tags"]))
    if env.get("content") is not None:
        lines.extend(["", "## Captured content", "", env["content"]])
    lines.extend([
        "",
        "> This record entered project Context only after the explicit human approval gate. The authoritative source remains the named source system/source locator.",
        "",
    ])
    return "\n".join(lines)


def approve_pending(path: Path, record: dict, approved_by: str, reason: str) -> tuple[str, Path, Path]:
    approved_by = approved_by.strip()
    reason = reason.strip()
    if not approved_by:
        raise ContextManagerError("--approved-by is required")
    if not reason:
        raise ContextManagerError("--reason is required")
    pending_dir, approved_dir = context_dirs(record)
    pending = _ensure_pending_path(path, pending_dir)
    data = validate_pending_record(_read_json(pending), record)
    envelope = data["envelope"]
    digest = data["envelope_sha256"]
    key = data["identity_key"]

    existing = find_existing(record, key, digest)
    if existing is not None and existing[0] == "approved":
        approved_json = existing[1]
        approved_md = approved_json.with_suffix(".md")
        if not approved_md.is_file():
            raise ContextManagerError(f"approved JSON exists without its Markdown projection: {approved_json}")
        return "already-approved", approved_json, approved_md

    approved_dir.mkdir(parents=True, exist_ok=True)
    base = pending.stem
    approved_json = approved_dir / (base + ".json")
    approved_md = approved_dir / (base + ".md")
    approved = {
        "record_schema_version": RECORD_SCHEMA_VERSION,
        "state": "APPROVED_PROJECT_CONTEXT",
        "approved_at": utc_now_iso(),
        "approved_by": approved_by,
        "approval_reason": reason,
        "project_id": record["project_id"],
        "identity_key": key,
        "envelope_sha256": digest,
        "pending_record": pending.relative_to(Path(record["path"]).resolve()).as_posix(),
        "envelope": envelope,
    }
    if approved_json.exists() or approved_md.exists():
        raise ContextManagerError("approved target already exists but was not recognized as an idempotent record")

    _write_exclusive_json(approved_json, approved)
    try:
        with approved_md.open("x", encoding="utf-8") as handle:
            handle.write(render_approved_markdown(approved))
    except Exception:
        approved_json.unlink(missing_ok=True)
        approved_md.unlink(missing_ok=True)
        raise
    return "approved", approved_json, approved_md


def load_task_register(root: Path) -> dict:
    path = root / TASK_REGISTER_REL
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContextManagerError(f"cannot read governed task register {path}: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ContextManagerError("TASK_REGISTER.json must use schema_version 1")
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ContextManagerError("TASK_REGISTER.json must contain a non-empty tasks list")
    ids: set[str] = set()
    allowed_status = {"OPEN", "IN_PROGRESS", "BLOCKED", "DONE", "BACKLOG"}
    for task in tasks:
        if not isinstance(task, dict):
            raise ContextManagerError("task register entries must be objects")
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not re.fullmatch(r"TASK-[0-9]{3,}", task_id):
            raise ContextManagerError(f"invalid task_id: {task_id!r}")
        if task_id in ids:
            raise ContextManagerError(f"duplicate task_id: {task_id}")
        ids.add(task_id)
        if task.get("status") not in allowed_status:
            raise ContextManagerError(f"invalid status for {task_id}: {task.get('status')!r}")
        for field in ("title", "priority", "mode", "source", "next_action"):
            if not isinstance(task.get(field), str) or not task[field].strip():
                raise ContextManagerError(f"{task_id} is missing required field {field}")
        for field in ("scope", "closure_criteria", "related_open_items"):
            if not isinstance(task.get(field), list) or not task[field]:
                raise ContextManagerError(f"{task_id} requires non-empty {field}")
    task001 = next((item for item in tasks if item.get("task_id") == "TASK-001"), None)
    if task001 is None:
        raise ContextManagerError("TASK-001 is missing from the governed task register")
    expected = {"CTX-01", "CTX-02", "CTX-03"}
    if not expected.issubset(set(task001.get("related_open_items") or [])):
        raise ContextManagerError("TASK-001 must reference CTX-01, CTX-02, and CTX-03")
    return data


def validate_governance(root: Path) -> None:
    for rel in (CONTRACT_REL, SCHEMA_REL, TASK_REGISTER_REL):
        if not (root / rel).is_file():
            raise ContextManagerError(f"missing governed context artifact: {rel}")
    try:
        schema = json.loads((root / SCHEMA_REL).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContextManagerError(f"cannot parse {SCHEMA_REL}: {exc}") from exc
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise ContextManagerError("context envelope schema must declare JSON Schema draft 2020-12")
    if schema.get("properties", {}).get("schema_version", {}).get("const") != ENVELOPE_SCHEMA_VERSION:
        raise ContextManagerError("context envelope schema_version does not match runtime")
    schema_types = set(schema.get("properties", {}).get("source_type", {}).get("enum") or [])
    if schema_types != SOURCE_TYPES:
        raise ContextManagerError("context envelope source_type enum does not match runtime")
    load_task_register(root)


def command_check(root: Path) -> int:
    validate_governance(root)
    print("SkillFoundry context manager: PASS")
    print(f"Contract: {CONTRACT_REL}")
    print(f"Envelope schema: {SCHEMA_REL}")
    print(f"Task register: {TASK_REGISTER_REL}")
    return 0


def command_validate(path: Path) -> int:
    env = load_envelope_file(path)
    print("Context envelope: PASS")
    print("Project id: %s" % env["project_id"])
    print("Identity key: %s" % identity_key(env))
    print("SHA-256: %s" % envelope_sha256(env))
    return 0


def command_ingest(path: Path, project_root: Path | None) -> int:
    record = resolve_project(project_root)
    env = load_envelope_file(path)
    state, target = ingest_envelope(env, record)
    print("Context intake: %s" % state.upper())
    print("Project id: %s" % record["project_id"])
    print("Record: %s" % target)
    if state == "pending":
        print("Human approval required before this content enters project Context.")
    return 0


def command_approve(path: Path, project_root: Path | None, approved_by: str, reason: str) -> int:
    record = resolve_project(project_root)
    state, json_path, md_path = approve_pending(path, record, approved_by, reason)
    print("Context approval: %s" % state.upper())
    print("Project id: %s" % record["project_id"])
    print("Approved JSON: %s" % json_path)
    print("Approved Markdown: %s" % md_path)
    return 0


def command_status(project_root: Path | None) -> int:
    record = resolve_project(project_root)
    pending_dir, approved_dir = context_dirs(record)
    approved_keys: set[tuple[str | None, str | None]] = set()
    for path in _iter_json(approved_dir):
        item = _read_json(path)
        approved_keys.add(_record_identity(item))
    unresolved = 0
    for path in _iter_json(pending_dir):
        item = _read_json(path)
        if _record_identity(item) not in approved_keys:
            unresolved += 1
    print("SkillFoundry project context status")
    print("Project id: %s" % record["project_id"])
    print("Pending human review: %d" % unresolved)
    print("Approved context records: %d" % len(approved_keys))
    print("Pending directory: %s" % pending_dir)
    print("Approved directory: %s" % approved_dir)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Validate governed context-manager artifacts.")
    check.add_argument("--repo-root", type=Path, default=None)

    validate = sub.add_parser("validate", help="Validate a context-ingestion JSON envelope.")
    validate.add_argument("envelope", type=Path)

    ingest = sub.add_parser("ingest", help="Stage an envelope in project Inbox for human review.")
    ingest.add_argument("envelope", type=Path)
    ingest.add_argument("--project-root", type=Path, default=None)

    approve = sub.add_parser("approve", help="Approve a pending record into project Context.")
    approve.add_argument("pending_record", type=Path)
    approve.add_argument("--project-root", type=Path, default=None)
    approve.add_argument("--approved-by", required=True)
    approve.add_argument("--reason", required=True)

    status = sub.add_parser("status", help="Show pending and approved context intake counts.")
    status.add_argument("--project-root", type=Path, default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "check":
            return command_check((args.repo_root or repo_root_from_script()).expanduser().resolve())
        if args.command == "validate":
            return command_validate(args.envelope)
        if args.command == "ingest":
            return command_ingest(args.envelope, args.project_root)
        if args.command == "approve":
            return command_approve(args.pending_record, args.project_root, args.approved_by, args.reason)
        if args.command == "status":
            return command_status(args.project_root)
    except ContextManagerError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
