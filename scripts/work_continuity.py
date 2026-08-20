#!/usr/bin/env python3
"""Universal Work Continuity v1 for SkillFoundry.

Implements Continue, Do handoff, and I'm done per docs/AI_WORK_CONTINUITY.md.
Stdlib only. Composes with session_manager and project_context — does not
replace them.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from work_project_layout import detect_layout, handoffs_directory, project_areas

HANDOFF_SCHEMA_VERSION = 1
PROTOCOL_DOC = "docs/AI_WORK_CONTINUITY.md"

HANDOFF_SECTIONS = [
    "Project",
    "Current objective",
    "Current state",
    "Important work completed",
    "Decisions made",
    "Important sources/files",
    "Open questions",
    "Important constraints",
    "Recommended next actions",
    "Files the next AI should read",
]

PROVENANCE_LABELS = ("USER DECISION", "SOURCE-BACKED FINDING", "AI RECOMMENDATION")


class WorkContinuityError(Exception):
    """Expected, user-facing work-continuity problem."""


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def local_timestamp_slug(moment: datetime | None = None) -> str:
    moment = moment or datetime.now()
    return moment.strftime("%Y-%m-%d_%H%M")


def safe_project_slug(project_id: str) -> str:
    slug = re.sub(r"[^\w\-]+", "-", project_id.strip())
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    return slug or "project"


def handoff_filename(project_id: str, moment: datetime | None = None) -> str:
    return "HANDOFF_%s_%s.md" % (safe_project_slug(project_id), local_timestamp_slug(moment))


def load_project_context_module():
    spec = importlib.util.spec_from_file_location("project_context", _SCRIPTS_DIR / "project_context.py")
    if spec is None or spec.loader is None:
        raise WorkContinuityError("Could not load project_context module.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_session_manager_module():
    spec = importlib.util.spec_from_file_location("session_manager", _SCRIPTS_DIR / "session_manager.py")
    if spec is None or spec.loader is None:
        raise WorkContinuityError("Could not load session_manager module.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def active_project_record() -> dict | None:
    pc = load_project_context_module()
    try:
        state = pc.load_state()
    except pc.ProjectContextError:
        return None
    active = state.get("active_project")
    if not active:
        return None
    path = Path(active["path"])
    if not path.is_dir():
        return None
    return pc.make_project_record(path)


def ensure_project_record() -> dict:
    record = active_project_record()
    if record is None:
        pc = load_project_context_module()
        try:
            pc.cmd_continue()
        except Exception as exc:
            raise WorkContinuityError(
                "No active project. Open a project first, then say Continue."
            ) from exc
        record = active_project_record()
    if record is None:
        raise WorkContinuityError("Could not resolve an active project.")
    return record


SECTION_FIELD_KEYS = {
    "Project": "project",
    "Current objective": "current_objective",
    "Current state": "current_state",
    "Important work completed": "important_work_completed",
    "Decisions made": "decisions_made",
    "Important sources/files": "important_sources",
    "Open questions": "open_questions",
    "Important constraints": "important_constraints",
    "Recommended next actions": "recommended_next_actions",
    "Files the next AI should read": "files_to_read",
}


def render_handoff_markdown(
    *,
    project: str,
    created_by: str,
    handoff_kind: str,
    fields: dict[str, str],
    created_at: str | None = None,
) -> str:
    created_at = created_at or utc_now_iso()
    lines = [
        "---",
        "handoff_schema_version: %s" % HANDOFF_SCHEMA_VERSION,
        "handoff_kind: %s" % handoff_kind,
        "project: %s" % project,
        "created_at: %s" % created_at,
        "created_by: %s" % created_by,
        "---",
        "",
    ]
    for section in HANDOFF_SECTIONS:
        key = SECTION_FIELD_KEYS[section]
        value = (fields.get(key) or fields.get(section) or "(none)").strip() or "(none)"
        lines.append("## %s" % section)
        lines.append("")
        lines.append(value)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def parse_handoff_markdown(text: str) -> dict:
    """Parse portable handoff for validation and consumption."""
    frontmatter: dict[str, str] = {}
    body = text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    frontmatter[key.strip()] = value.strip()
            body = parts[2]

    sections: dict[str, str] = {}
    current = None
    buffer: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(buffer).strip()
            current = line[3:].strip()
            buffer = []
            continue
        if current is not None:
            buffer.append(line)
    if current is not None:
        sections[current] = "\n".join(buffer).strip()

    missing = [name for name in HANDOFF_SECTIONS if name not in sections]
    if missing:
        raise WorkContinuityError("Handoff missing sections: %s" % ", ".join(missing))

    return {"frontmatter": frontmatter, "sections": sections}


def validate_handoff_markdown(text: str) -> list[str]:
    errors: list[str] = []
    try:
        parsed = parse_handoff_markdown(text)
    except WorkContinuityError as exc:
        return [str(exc)]

    fm = parsed["frontmatter"]
    if str(fm.get("handoff_schema_version")) != str(HANDOFF_SCHEMA_VERSION):
        errors.append("Unexpected handoff_schema_version: %s" % fm.get("handoff_schema_version"))
    if fm.get("handoff_kind") not in {"portable", "final"}:
        errors.append("handoff_kind must be portable or final")
    if not fm.get("project"):
        errors.append("project is required in frontmatter")
    return errors


def write_handoff(project_root: Path, project_id: str, content: str, moment: datetime | None = None) -> Path:
    handoffs_dir = handoffs_directory(project_root)
    handoffs_dir.mkdir(parents=True, exist_ok=True)
    path = handoffs_dir / handoff_filename(project_id, moment)
    path.write_text(content, encoding="utf-8")
    return path


def list_handoffs(project_root: Path) -> list[Path]:
    handoffs_dir = handoffs_directory(project_root)
    if not handoffs_dir.is_dir():
        return []
    return sorted(handoffs_dir.glob("HANDOFF_*.md"), key=lambda p: p.stat().st_mtime, reverse=True)


def latest_handoff(project_root: Path) -> Path | None:
    items = list_handoffs(project_root)
    return items[0] if items else None


def session_is_active(repo_root: Path) -> bool:
    sm = load_session_manager_module()
    paths = sm.default_paths(repo_root)
    if not paths.current_session_json.is_file():
        return False
    data = json.loads(paths.current_session_json.read_text(encoding="utf-8"))
    return bool(data.get("active"))


def fields_from_args(args: argparse.Namespace) -> dict[str, str]:
    pairs = [
        ("project", "project"),
        ("objective", "current_objective"),
        ("state", "current_state"),
        ("completed", "important_work_completed"),
        ("decisions", "decisions_made"),
        ("sources", "important_sources"),
        ("questions", "open_questions"),
        ("constraints", "important_constraints"),
        ("next", "recommended_next_actions"),
        ("files_to_read", "files_to_read"),
    ]
    fields: dict[str, str] = {}
    for arg_name, section_key in pairs:
        value = getattr(args, arg_name, None)
        if value:
            fields[section_key] = value
    return fields


def default_fields_from_project(record: dict) -> dict[str, str]:
    project_label = record["id"]
    if record.get("customer") or record.get("initiative"):
        project_label = "%s — %s" % (
            record.get("customer") or record["id"],
            record.get("initiative") or "",
        )
    areas = record.get("areas") or project_areas(Path(record["areas"]["project_root"]))
    context_hint = areas.get("context") or areas.get("project_root")
    files_to_read = []
    if context_hint:
        context_path = Path(context_hint)
        for name in (
            "00-engagement-charter.md",
            "09-actions-and-open-questions.md",
            "01-customer-context.md",
        ):
            candidate = context_path / name
            if candidate.is_file():
                files_to_read.append(str(candidate))
    return {
        "project": project_label,
        "current_objective": "(none)",
        "current_state": "(none)",
        "important_work_completed": "(none)",
        "decisions_made": "(none)",
        "important_sources": areas.get("sources") or "(none)",
        "open_questions": "(none)",
        "important_constraints": "(none)",
        "recommended_next_actions": "(none)",
        "files_to_read": "\n".join(files_to_read) if files_to_read else "(none)",
    }


def cmd_continue(args: argparse.Namespace) -> int:
    pc = load_project_context_module()
    repo_root = find_repo_root()

    try:
        pc.cmd_continue()
    except pc.ProjectContextError as exc:
        print("Note: %s" % exc, file=sys.stderr)

    record = active_project_record()
    if record is None:
        print("No active project found. Say: Set up a new project for [Customer] — [Initiative].")
        return 1

    project_root = Path(record["areas"]["project_root"])
    print("=== Continue ===")
    print("Protocol: %s" % PROTOCOL_DOC)
    print("Project: %s" % record["id"])
    if record.get("customer") or record.get("initiative"):
        print("Customer: %s" % (record.get("customer") or "(unknown)"))
        print("Initiative: %s" % (record.get("initiative") or "(unknown)"))

    handoff_path = latest_handoff(project_root)
    if handoff_path:
        print("\nLatest handoff: %s" % handoff_path)
        parsed = parse_handoff_markdown(handoff_path.read_text(encoding="utf-8"))
        for key in ("Current objective", "Current state", "Recommended next actions"):
            value = parsed["sections"].get(key, "(none)")
            print("\n## %s\n%s" % (key, value))
        files = parsed["sections"].get("Files the next AI should read", "(none)")
        print("\n## Files the next AI should read\n%s" % files)
    else:
        print("\nNo portable handoff in Working/handoffs/ yet.")
        print("Use Do handoff when you need to transfer work to another AI.")

    if session_is_active(repo_root):
        print("\nLocal SkillFoundry session: active")
    else:
        print("\nLocal SkillFoundry session: not active (Continue does not require sign-off)")

    return 0


def cmd_handoff(args: argparse.Namespace) -> int:
    repo_root = find_repo_root()
    was_active = session_is_active(repo_root)

    record = ensure_project_record()
    project_root = Path(record["areas"]["project_root"])
    fields = default_fields_from_project(record)
    fields.update(fields_from_args(args))

    content = render_handoff_markdown(
        project=fields.get("project") or record["id"],
        created_by=args.created_by,
        handoff_kind="portable",
        fields=fields,
    )
    errors = validate_handoff_markdown(content)
    if errors:
        raise WorkContinuityError("; ".join(errors))

    path = write_handoff(project_root, record["id"], content)
    print("Portable handoff created: %s" % path)
    print("Session sign-off: not performed (as required for Do handoff)")

    if was_active and not session_is_active(repo_root):
        raise WorkContinuityError("Session was signed off unexpectedly during handoff.")
    if not was_active:
        print("Note: no active local SkillFoundry session (handoff only).")
    return 0


def cmd_done(args: argparse.Namespace) -> int:
    repo_root = find_repo_root()
    record = ensure_project_record()
    project_root = Path(record["areas"]["project_root"])
    fields = default_fields_from_project(record)
    fields.update(fields_from_args(args))

    content = render_handoff_markdown(
        project=fields.get("project") or record["id"],
        created_by=args.created_by,
        handoff_kind="final",
        fields=fields,
    )
    errors = validate_handoff_markdown(content)
    if errors:
        raise WorkContinuityError("; ".join(errors))

    path = write_handoff(project_root, record["id"], content)
    print("Final portable handoff created: %s" % path)

    sm = load_session_manager_module()
    if session_is_active(repo_root):
        signoff_fields = {
            "summary": "Work continuity final handoff for project %s." % record["id"],
            "completed": fields.get("important_work_completed", ""),
            "decisions": fields.get("decisions_made", ""),
            "tests": args.tests or "",
            "risks": args.risks or "",
            "next": fields.get("recommended_next_actions", ""),
        }
        paths = sm.default_paths(repo_root)
        sm.core_sign_off(repo_root, paths, signoff_fields)
        print("Local SkillFoundry session: signed off via existing mechanism.")
    else:
        print("Note: no active local SkillFoundry session to sign off.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Universal Work Continuity v1 (see docs/AI_WORK_CONTINUITY.md)."
    )
    parser.add_argument(
        "--created-by",
        default="cursor",
        help="Tool creating the handoff (cursor, claude-code, chatgpt, copilot, manual).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("continue", help="Continue the current project from latest reliable state.")

    handoff = sub.add_parser("handoff", help="Create portable handoff without sign-off.")
    done = sub.add_parser("done", help="Create final handoff and sign off local session when active.")

    for cmd_parser in (handoff, done):
        cmd_parser.add_argument("--project", default=None)
        cmd_parser.add_argument("--objective", default=None)
        cmd_parser.add_argument("--state", default=None)
        cmd_parser.add_argument("--completed", default=None)
        cmd_parser.add_argument("--decisions", default=None)
        cmd_parser.add_argument("--sources", default=None)
        cmd_parser.add_argument("--questions", default=None)
        cmd_parser.add_argument("--constraints", default=None)
        cmd_parser.add_argument("--next", default=None)
        cmd_parser.add_argument("--files-to-read", default=None)

    done.add_argument("--tests", default=None)
    done.add_argument("--risks", default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "continue":
            return cmd_continue(args)
        if args.command == "handoff":
            return cmd_handoff(args)
        if args.command == "done":
            return cmd_done(args)
    except WorkContinuityError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())
