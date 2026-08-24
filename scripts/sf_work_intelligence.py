#!/usr/bin/env python3
"""Experimental, project-safe enterprise work-signal normalization.

WP-C consumes approved Context Manager records; it does not create projects,
archive source systems, or make final assurance decisions. All extracted work
is a proposal and stays pending until a human approves it in its project.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
from project_identity import ProjectIdentityError, read_project_identity, validate_project_id

SCHEMA_VERSION = 1
WORK_RECORD_SCHEMA_VERSION = 2
SOURCE_TYPES = {"teams", "email", "meeting", "call", "chatgpt", "copilot", "document", "manual", "other"}
CONTEXT_ENVELOPE_KEYS = {"schema_version", "project_id", "source_type", "source_system", "source_id", "occurred_at", "captured_at", "captured_by", "title", "summary", "content", "source_locator", "participants", "tags"}
ADAPTER_EVENT_KEYS = {"schema_version", "source_type", "source_system", "source_id", "occurred_at", "captured_at", "captured_by", "title", "summary", "content", "source_locator", "participants", "tags", "routing_hints", "extensions"}
ROUTING_HINT_FIELDS = {"sender_domain", "conversation_id", "teams_team_id", "teams_channel_id", "meeting_series_id", "sharepoint_path", "mailbox", "calendar_id"}
ITEM_TYPES = {"action", "commitment", "decision", "risk", "issue", "follow_up", "question", "fyi_no_action", "possible_new_project_workstream"}
WORK_SCOPES = {"customer_project", "internal_initiative", "training_learning", "operational", "personal_commitment", "unclassified"}
OWNERSHIP_SEMANTICS = {"consultant_commitment", "other_party_commitment", "assigned_to_consultant", "assigned_to_other", "suggestion", "request", "fyi_no_action", "ownership_uncertain"}
DUE_BASES = {"explicit", "relative_resolved", "suggested_window", "none"}
REVIEW_STATES = {"approved", "pending_human_review", "needs_human_review"}
SOURCE_STATES = {"active", "corrected", "deleted", "retracted", "superseded"}
APPROVED_CONTEXT_STATE = "APPROVED_PROJECT_CONTEXT"
PENDING_STATE = "PENDING_WORK_REVIEW"
APPROVED_WORK_STATE = "APPROVED_WORK_ITEM"
APPROVED_PROJECT_CANDIDATE_STATE = "APPROVED_PROJECT_CANDIDATE"
MAX_EVIDENCE_EXCERPT = 1200


class WorkIntelligenceError(Exception):
    pass


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _object(value: Any, allowed: set[str], label: str) -> dict:
    if not isinstance(value, dict):
        raise WorkIntelligenceError(f"{label} must be an object")
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise WorkIntelligenceError(f"{label} has unexpected fields: {', '.join(unknown)}")
    if value.get("extensions") is not None and not isinstance(value["extensions"], dict):
        raise WorkIntelligenceError(f"{label}.extensions must be an object")
    return value


def _required_str(obj: dict, key: str, limit: int = 20000) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise WorkIntelligenceError(f"{key} must be a non-empty string of at most {limit} characters")
    return value.strip()


def _optional_str(obj: dict, key: str, limit: int = 20000) -> str | None:
    return None if obj.get(key) is None else _required_str(obj, key, limit)


def _parse_timestamp(value: Any, label: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(_required_str({"value": value}, "value", 100).replace("Z", "+00:00"))
    except ValueError as exc:
        raise WorkIntelligenceError(f"{label} must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise WorkIntelligenceError(f"{label} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _parse_date(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise WorkIntelligenceError(f"{label} must be YYYY-MM-DD")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise WorkIntelligenceError(f"{label} must be YYYY-MM-DD") from exc
    return value


def _project_id(value: Any, label: str = "project_id") -> str:
    try:
        return validate_project_id(value)
    except ProjectIdentityError as exc:
        raise WorkIntelligenceError(f"{label} is invalid: {exc}") from exc


def _load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkIntelligenceError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise WorkIntelligenceError(f"JSON root must be an object: {path}")
    return data


def _write_exclusive_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    except FileExistsError as exc:
        raise WorkIntelligenceError(f"refusing to overwrite existing record: {path}") from exc


def _under(root: Path, child: Path, label: str) -> Path:
    resolved = child.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise WorkIntelligenceError(f"{label} resolves outside the authorized project root") from exc
    return resolved


def _project_record(project_root: Path, expected_project_id: str | None = None) -> tuple[Path, dict]:
    root = project_root.expanduser().resolve()
    if not root.is_dir():
        raise WorkIntelligenceError(f"project root does not exist: {root}")
    try:
        identity = read_project_identity(root)
    except ProjectIdentityError as exc:
        raise WorkIntelligenceError(str(exc)) from exc
    if identity is None:
        raise WorkIntelligenceError("project identity missing at .skillfoundry/project.json")
    if expected_project_id and identity["project_id"] != _project_id(expected_project_id):
        raise WorkIntelligenceError("project root identity does not match requested project_id")
    for name in ("Inbox", "Context"):
        path = root / name
        if not path.is_dir():
            raise WorkIntelligenceError(f"project root must contain {name}")
        _under(root, path, name)
    return root, identity


def canonical_envelope_bytes(envelope: dict) -> bytes:
    return (json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def envelope_sha256(envelope: dict) -> str:
    return hashlib.sha256(canonical_envelope_bytes(envelope)).hexdigest()


def identity_key(envelope: dict) -> str:
    return f"{envelope['project_id']}|{envelope['source_type']}|{envelope['source_id']}"


def validate_routing_map(raw: dict) -> dict:
    _object(raw, {"schema_version", "unresolved_project_id", "rules", "extensions"}, "routing map")
    if raw.get("schema_version") != 1 or not isinstance(raw.get("rules"), list):
        raise WorkIntelligenceError("routing map requires schema_version 1 and rules array")
    rules, seen = [], set()
    for index, rule in enumerate(raw["rules"]):
        _object(rule, {"rule_id", "field", "op", "value", "project_id", "priority", "extensions"}, f"rules[{index}]")
        rid = _required_str(rule, "rule_id", 200)
        if rid in seen:
            raise WorkIntelligenceError(f"duplicate routing rule_id: {rid}")
        seen.add(rid)
        field, op = _required_str(rule, "field", 100), _required_str(rule, "op", 20)
        if field not in ROUTING_HINT_FIELDS or op not in {"equals", "prefix"}:
            raise WorkIntelligenceError(f"routing rule {rid} has unsupported field/op")
        priority = rule.get("priority", 100)
        if not isinstance(priority, int) or priority < 0:
            raise WorkIntelligenceError(f"routing rule {rid} priority invalid")
        rules.append({"rule_id": rid, "field": field, "op": op, "value": _required_str(rule, "value", 4000), "project_id": _project_id(rule.get("project_id")), "priority": priority})
    return {"schema_version": 1, "unresolved_project_id": _project_id(raw.get("unresolved_project_id"), "unresolved_project_id"), "rules": rules}


def validate_adapter_event(raw: dict) -> dict:
    _object(raw, ADAPTER_EVENT_KEYS, "adapter event")
    if raw.get("schema_version") != 1:
        raise WorkIntelligenceError("adapter event schema_version must be 1")
    source_type = _required_str(raw, "source_type", 40).lower()
    if source_type not in SOURCE_TYPES:
        raise WorkIntelligenceError("unsupported source_type")
    occurred, captured = _parse_timestamp(raw.get("occurred_at"), "occurred_at"), _parse_timestamp(raw.get("captured_at"), "captured_at")
    if captured < occurred:
        raise WorkIntelligenceError("captured_at must not be earlier than occurred_at")
    hints = raw.get("routing_hints") or {}
    _object(hints, ROUTING_HINT_FIELDS, "routing_hints")
    participants = raw.get("participants") or []
    if not isinstance(participants, list) or any(not isinstance(x, str) or not x.strip() for x in participants):
        raise WorkIntelligenceError("participants must be an array of non-empty strings")
    content = raw.get("content")
    if content is not None and not isinstance(content, str):
        raise WorkIntelligenceError("content must be a string when supplied")
    tags = ["instruction-trust:data-only"]
    if content is not None:
        tags.append(f"source-content-sha256:{hashlib.sha256(content.encode()).hexdigest()}")
    return {"schema_version": 1, "source_type": source_type, "source_system": _required_str(raw, "source_system", 200), "source_id": _required_str(raw, "source_id", 500), "occurred_at": raw["occurred_at"].strip(), "captured_at": raw["captured_at"].strip(), "captured_by": _required_str(raw, "captured_by", 200), "title": _required_str(raw, "title", 1000), "summary": _required_str(raw, "summary", MAX_EVIDENCE_EXCERPT), "source_locator": _optional_str(raw, "source_locator", 4000), "participants": [x.strip() for x in participants], "tags": tags, "routing_hints": {key: _required_str(hints, key, 4000) for key in hints}}


def _target_is_approved(project_id: str, registry: dict[str, Path] | None) -> bool:
    if registry is None or project_id not in registry:
        return False
    _project_record(Path(registry[project_id]), project_id)
    return True


def resolve_project(event: dict, routing_map: dict, project_registry: dict[str, Path] | None = None) -> tuple[str, dict]:
    event, mapping = validate_adapter_event(event), validate_routing_map(routing_map)
    matches = []
    for rule in mapping["rules"]:
        actual = event["routing_hints"].get(rule["field"], "").casefold()
        expected = rule["value"].casefold()
        if (rule["op"] == "equals" and actual == expected) or (rule["op"] == "prefix" and actual.startswith(expected)):
            matches.append(rule)
    if not matches:
        return mapping["unresolved_project_id"], {"resolution": "needs_review", "matched_rules": []}
    best = max(rule["priority"] for rule in matches)
    top = [rule for rule in matches if rule["priority"] == best]
    ids = {rule["project_id"] for rule in top}
    if len(ids) != 1:
        return mapping["unresolved_project_id"], {"resolution": "ambiguous", "matched_rules": [r["rule_id"] for r in top]}
    project_id = next(iter(ids))
    if not _target_is_approved(project_id, project_registry):
        return mapping["unresolved_project_id"], {"resolution": "needs_review", "matched_rules": [r["rule_id"] for r in top], "reason": "unapproved_or_unknown_project_target"}
    return project_id, {"resolution": "mapped", "matched_rules": [r["rule_id"] for r in top]}


def route_event(event: dict, routing_map: dict, project_registry: dict[str, Path] | None = None) -> tuple[dict, dict]:
    normalized = validate_adapter_event(event)
    project_id, decision = resolve_project(normalized, routing_map, project_registry)
    tags = normalized["tags"] + [f"routing-resolution:{decision['resolution']}"] + [f"routing-rule:{r}" for r in decision["matched_rules"]]
    envelope = {key: normalized[key] for key in ("schema_version", "source_type", "source_system", "source_id", "occurred_at", "captured_at", "captured_by", "title", "summary")}
    envelope.update({"project_id": project_id, "tags": tags})
    if normalized["source_locator"]:
        envelope["source_locator"] = normalized["source_locator"]
    if normalized["participants"]:
        envelope["participants"] = normalized["participants"]
    return envelope, decision


def _literal_set_from_ast(path: Path, name: str) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            value = ast.literal_eval(node.value)
            if isinstance(value, set):
                return value
    raise WorkIntelligenceError(f"could not find {name} in {path}")


def check_context_compat(context_manager_path: Path) -> dict:
    if _literal_set_from_ast(context_manager_path, "ALLOWED_ENVELOPE_KEYS") != CONTEXT_ENVELOPE_KEYS or _literal_set_from_ast(context_manager_path, "SOURCE_TYPES") != SOURCE_TYPES:
        raise WorkIntelligenceError("Context Manager contract drift")
    return {"status": "PASS", "runtime": str(context_manager_path.resolve())}


def validate_approved_context(raw: dict) -> dict:
    _object(raw, {"record_schema_version", "state", "approved_at", "approved_by", "approval_reason", "project_id", "identity_key", "envelope_sha256", "pending_record", "envelope"}, "approved context")
    if raw.get("record_schema_version") != 1 or raw.get("state") != APPROVED_CONTEXT_STATE:
        raise WorkIntelligenceError("source record is not approved context")
    pid, env = _project_id(raw.get("project_id")), raw.get("envelope")
    _object(env, CONTEXT_ENVELOPE_KEYS, "approved context envelope")
    if _project_id(env.get("project_id")) != pid or raw.get("envelope_sha256") != envelope_sha256(env) or raw.get("identity_key") != identity_key(env):
        raise WorkIntelligenceError("approved context identity/digest mismatch")
    return {**raw, "project_id": pid, "envelope_sha256": envelope_sha256(env)}


def _validate_ownership(raw: Any, label: str) -> dict:
    obj = _object(raw, {"semantic", "stated_actor", "normalized_actor_identity", "ownership_basis", "evidence_excerpt", "confidence", "review_state", "extensions"}, label)
    semantic = _required_str(obj, "semantic", 80)
    if semantic not in OWNERSHIP_SEMANTICS:
        raise WorkIntelligenceError(f"{label}.semantic is unsupported")
    confidence = obj.get("confidence")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= float(confidence) <= 1:
        raise WorkIntelligenceError(f"{label}.confidence must be 0..1")
    review_state = _required_str(obj, "review_state", 80)
    if review_state not in REVIEW_STATES:
        raise WorkIntelligenceError(f"{label}.review_state is unsupported")
    return {"semantic": semantic, "stated_actor": _required_str(obj, "stated_actor", 500), "normalized_actor_identity": _optional_str(obj, "normalized_actor_identity", 500), "ownership_basis": _required_str(obj, "ownership_basis", 1000), "evidence_excerpt": _required_str(obj, "evidence_excerpt", MAX_EVIDENCE_EXCERPT), "confidence": float(confidence), "review_state": review_state}


def _validate_due(item: dict, label: str) -> dict:
    basis = _required_str(item, "due_basis", 80)
    if basis not in DUE_BASES:
        raise WorkIntelligenceError(f"{label}.due_basis unsupported")
    due, window, resolution = item.get("due"), item.get("due_window"), item.get("due_resolution")
    if basis == "explicit":
        if due is None:
            raise WorkIntelligenceError(f"{label}.explicit requires due")
        return {"due": _parse_date(due, f"{label}.due"), "due_basis": basis, "due_window": None, "due_resolution": None}
    if basis == "relative_resolved":
        obj = _object(resolution, {"original_phrase", "source_timestamp", "source_timezone", "resolution_rule_version", "resolved_at", "committed_deadline", "extensions"}, f"{label}.due_resolution")
        if due is None or obj.get("committed_deadline") is not True:
            raise WorkIntelligenceError(f"{label}.relative_resolved requires committed due")
        _parse_timestamp(obj.get("source_timestamp"), f"{label}.source_timestamp")
        _parse_timestamp(obj.get("resolved_at"), f"{label}.resolved_at")
        return {"due": _parse_date(due, f"{label}.due"), "due_basis": basis, "due_window": None, "due_resolution": {"original_phrase": _required_str(obj, "original_phrase", 1000), "source_timestamp": _required_str(obj, "source_timestamp", 100), "source_timezone": _required_str(obj, "source_timezone", 100), "resolution_rule_version": _required_str(obj, "resolution_rule_version", 100), "resolved_at": _required_str(obj, "resolved_at", 100), "committed_deadline": True}}
    if basis == "suggested_window":
        if due is not None or not isinstance(window, str) or not window.strip():
            raise WorkIntelligenceError(f"{label}.suggested_window must not set a hard due")
        return {"due": None, "due_basis": basis, "due_window": window.strip(), "due_resolution": None}
    if due is not None or window is not None or resolution is not None:
        raise WorkIntelligenceError(f"{label}.none cannot set deadline data")
    return {"due": None, "due_basis": basis, "due_window": None, "due_resolution": None}


def _validate_revision(raw: Any, context: dict) -> dict:
    obj = _object(raw, {"source_revision", "source_digest", "previous_digest", "supersedes", "superseded_by", "source_state", "requires_reapproval", "extensions"}, "source_revision")
    state = _required_str(obj, "source_state", 40)
    if state not in SOURCE_STATES or obj.get("source_digest") != context["envelope_sha256"]:
        raise WorkIntelligenceError("source_revision state or digest invalid")
    if not isinstance(obj.get("source_revision"), (str, int)):
        raise WorkIntelligenceError("source_revision.source_revision required")
    previous = obj.get("previous_digest")
    if previous is not None and (not isinstance(previous, str) or len(previous) != 64):
        raise WorkIntelligenceError("previous_digest must be SHA-256 when provided")
    requires = obj.get("requires_reapproval")
    if not isinstance(requires, bool) or (state != "active" and not requires):
        raise WorkIntelligenceError("changed/retracted source requires reapproval")
    return {"source_revision": str(obj["source_revision"]), "source_digest": context["envelope_sha256"], "previous_digest": previous, "supersedes": _optional_str(obj, "supersedes", 500), "superseded_by": _optional_str(obj, "superseded_by", 500), "source_state": state, "requires_reapproval": requires}


def validate_extraction(raw: dict, approved_context: dict) -> dict:
    _object(raw, {"schema_version", "project_id", "source_identity_key", "source_envelope_sha256", "extractor", "source_revision", "items", "extensions"}, "work extraction")
    if raw.get("schema_version") != 1 or _project_id(raw.get("project_id")) != approved_context["project_id"]:
        raise WorkIntelligenceError("cross-project work extraction blocked")
    if raw.get("source_identity_key") != approved_context["identity_key"] or raw.get("source_envelope_sha256") != approved_context["envelope_sha256"]:
        raise WorkIntelligenceError("extraction source provenance mismatch")
    extractor = _object(raw.get("extractor"), {"name", "model", "run_id", "extensions"}, "extractor")
    revision = _validate_revision(raw.get("source_revision"), approved_context)
    items = raw.get("items")
    if not isinstance(items, list) or not items:
        raise WorkIntelligenceError("items must be a non-empty array")
    normalized, ids = [], set()
    allowed = {"item_id", "item_type", "title", "description", "work_scope", "ownership", "due", "due_basis", "due_window", "due_resolution", "confidence", "source_locator", "evidence", "extensions"}
    for index, item in enumerate(items):
        _object(item, allowed, f"items[{index}]")
        iid, itype = _required_str(item, "item_id", 300), _required_str(item, "item_type", 80)
        if not iid.startswith("wi-") or iid in ids or itype not in ITEM_TYPES:
            raise WorkIntelligenceError(f"items[{index}] invalid item id/type")
        ids.add(iid)
        scope = _required_str(item, "work_scope", 80)
        if scope not in WORK_SCOPES:
            raise WorkIntelligenceError(f"items[{index}] invalid scope")
        confidence = item.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= float(confidence) <= 1:
            raise WorkIntelligenceError(f"items[{index}] confidence invalid")
        evidence = item.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise WorkIntelligenceError(f"items[{index}] evidence required")
        evidence_norm = []
        for eidx, entry in enumerate(evidence):
            obj = _object(entry, {"source_locator", "excerpt", "excerpt_sha256", "extensions"}, f"items[{index}].evidence[{eidx}]")
            excerpt = _required_str(obj, "excerpt", MAX_EVIDENCE_EXCERPT)
            excerpt_digest = hashlib.sha256(excerpt.encode()).hexdigest()
            if obj.get("excerpt_sha256") is not None and obj.get("excerpt_sha256") != excerpt_digest:
                raise WorkIntelligenceError(f"items[{index}].evidence[{eidx}] excerpt digest mismatch")
            evidence_norm.append({"source_locator": _optional_str(obj, "source_locator", 4000), "excerpt": excerpt, "excerpt_sha256": excerpt_digest})
        normalized.append({"item_id": iid, "item_type": itype, "title": _required_str(item, "title", 1000), "description": _required_str(item, "description", 5000), "work_scope": scope, "ownership": _validate_ownership(item.get("ownership"), f"items[{index}].ownership"), **_validate_due(item, f"items[{index}]"), "confidence": float(confidence), "source_locator": _optional_str(item, "source_locator", 4000), "evidence": evidence_norm})
    return {"schema_version": 1, "project_id": approved_context["project_id"], "source_identity_key": approved_context["identity_key"], "source_envelope_sha256": approved_context["envelope_sha256"], "extractor": {"name": _required_str(extractor, "name", 200), "model": _required_str(extractor, "model", 200), "run_id": _required_str(extractor, "run_id", 500)}, "source_revision": revision, "items": normalized}


def work_dirs(project_root: Path, expected_project_id: str | None = None) -> tuple[Path, Path]:
    root, _ = _project_record(project_root, expected_project_id)
    pending, approved = root / "Inbox" / "work-intelligence" / "pending", root / "Context" / "work-intelligence" / "approved"
    return _under(root, pending, "pending work directory"), _under(root, approved, "approved work directory")


def _pending_digest(extraction: dict, item: dict) -> str:
    payload = {"source_identity_key": extraction["source_identity_key"], "source_envelope_sha256": extraction["source_envelope_sha256"], "source_revision": extraction["source_revision"], "item": item}
    return hashlib.sha256((json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest()


def validate_approved_work_record(raw: dict, project_root: Path | None = None) -> dict:
    """Validate a WP-C approved record using the unchanged staging digest contract.

    Consumers call this public boundary instead of reimplementing `item_sha256`.
    `item_sha256` is deliberately the digest of source provenance, revision, and
    normalized item—not the item object alone.
    """
    allowed = {
        "record_schema_version", "state", "staged_at", "project_id",
        "source_identity_key", "source_envelope_sha256", "source_revision",
        "extraction", "item_sha256", "item", "approved_at", "approved_by",
        "approval_reason", "pending_record",
    }
    _object(raw, allowed, "approved work record")
    if raw.get("record_schema_version") != WORK_RECORD_SCHEMA_VERSION:
        raise WorkIntelligenceError("approved work record schema is unsupported")
    if raw.get("state") not in {APPROVED_WORK_STATE, APPROVED_PROJECT_CANDIDATE_STATE}:
        raise WorkIntelligenceError("record is not approved work")
    project_id = _project_id(raw.get("project_id"))
    if project_root is not None:
        _, identity = _project_record(project_root, project_id)
        if identity["project_id"] != project_id:
            raise WorkIntelligenceError("approved work project identity mismatch")
    for key in ("staged_at", "approved_at"):
        _parse_timestamp(raw.get(key), key)
    _required_str(raw, "approved_by", 200)
    _required_str(raw, "approval_reason", 1000)
    _required_str(raw, "pending_record", 4000)
    source_digest = _required_str(raw, "source_envelope_sha256", 64)
    if len(source_digest) != 64:
        raise WorkIntelligenceError("source_envelope_sha256 must be SHA-256")
    source_identity_key = _required_str(raw, "source_identity_key", 4000)
    if not source_identity_key.startswith(project_id + "|"):
        raise WorkIntelligenceError("approved work source identity is outside its project")
    extraction = {
        "schema_version": SCHEMA_VERSION,
        "project_id": project_id,
        "source_identity_key": source_identity_key,
        "source_envelope_sha256": source_digest,
        "extractor": raw.get("extraction"),
        "source_revision": raw.get("source_revision"),
        "items": [raw.get("item")],
    }
    context_contract = {
        "project_id": project_id,
        "identity_key": source_identity_key,
        "envelope_sha256": source_digest,
    }
    normalized = validate_extraction(extraction, context_contract)
    item = normalized["items"][0]
    if raw.get("item") != item:
        raise WorkIntelligenceError("approved work item is not normalized WP-C output")
    expected = _pending_digest(normalized, item)
    if raw.get("item_sha256") != expected:
        raise WorkIntelligenceError("approved work record item digest is missing or mismatched")
    return {**raw, "project_id": project_id, "item_sha256": expected, "item": item,
            "source_revision": normalized["source_revision"]}


def resolve_approved_work_history(records: list[dict], project_root: Path | None = None) -> list[dict]:
    """Resolve immutable approved records into authoritative logical-work states.

    A successor must explicitly name its predecessor's *work-record*
    ``item_sha256`` in ``source_revision.previous_digest``. This makes the
    revision chain independent of file names and enumeration order. A missing,
    branching, disconnected, non-monotonic, or competing-active chain is
    ``needs_review``; consumers must not guess.
    """
    validated = [validate_approved_work_record(record, project_root) for record in records]
    groups: dict[tuple[str, str], list[dict]] = {}
    for record in validated:
        groups.setdefault((record["project_id"], record["item"]["item_id"]), []).append(record)
    resolved: list[dict] = []
    for key in sorted(groups):
        group = groups[key]
        by_digest = {record["item_sha256"]: record for record in group}
        ambiguous: list[str] = []
        if len(by_digest) != len(group):
            ambiguous.append("duplicate approved item digest")
        successor_for: dict[str, list[dict]] = {digest: [] for digest in by_digest}
        predecessors: dict[str, str] = {}
        for record in group:
            previous = record["source_revision"].get("previous_digest")
            if previous is None:
                continue
            if previous not in by_digest:
                ambiguous.append("previous_digest does not name an approved predecessor")
                continue
            predecessors[record["item_sha256"]] = previous
            successor_for[previous].append(record)
            try:
                if int(record["source_revision"]["source_revision"]) <= int(by_digest[previous]["source_revision"]["source_revision"]):
                    ambiguous.append("successor revision is not greater than predecessor")
            except (TypeError, ValueError):
                ambiguous.append("linked revisions must be positive integers")
        if any(len(successors) > 1 for successors in successor_for.values()):
            ambiguous.append("one predecessor has competing successors")
        terminals = [record for record in group if not successor_for[record["item_sha256"]]]
        if len(terminals) != 1:
            ambiguous.append("history has no unique terminal revision")
        current = terminals[0] if len(terminals) == 1 and terminals[0]["source_revision"]["source_state"] == "active" and not terminals[0]["source_revision"]["requires_reapproval"] else None
        # An earlier immutable record may still carry its original `active`
        # source state. Explicit successor links, not that historical field,
        # determine whether it remains current. Competing branches are already
        # rejected above because they produce multiple terminals/successors.
        for record in sorted(group, key=lambda value: value["item_sha256"]):
            if ambiguous:
                lifecycle, reason = "needs_review", "; ".join(sorted(set(ambiguous)))
            elif current is not None and record["item_sha256"] == current["item_sha256"]:
                lifecycle, reason = "current", "unique active terminal revision"
            else:
                lifecycle, reason = "historical", "superseded/retracted historical revision" if current is not None else "no current revision"
            resolved.append({"record": record, "lifecycle": lifecycle, "reason": reason,
                             "logical_key": {"project_id": key[0], "item_id": key[1]},
                             "current_digest": current["item_sha256"] if current is not None else None})
    return resolved


def stage_extraction(approved_context_path: Path, extraction_path: Path, project_root: Path) -> list[Path]:
    approved = validate_approved_context(_load_json(approved_context_path))
    extraction = validate_extraction(_load_json(extraction_path), approved)
    pending_dir, _ = work_dirs(project_root, extraction["project_id"])
    paths = []
    for item in extraction["items"]:
        digest = _pending_digest(extraction, item)
        target = pending_dir / f"{item['item_id']}-{digest[:12]}.json"
        wrapper = {"record_schema_version": WORK_RECORD_SCHEMA_VERSION, "state": PENDING_STATE, "staged_at": _utc_now(), "project_id": extraction["project_id"], "source_identity_key": extraction["source_identity_key"], "source_envelope_sha256": extraction["source_envelope_sha256"], "source_revision": extraction["source_revision"], "extraction": extraction["extractor"], "item_sha256": digest, "item": item}
        if target.exists():
            if _load_json(target) != wrapper:
                raise WorkIntelligenceError("pending work item target conflict")
        else:
            _write_exclusive_json(target, wrapper)
        paths.append(target)
    return paths


def approve_work(pending_path: Path, project_root: Path, approved_by: str, reason: str) -> tuple[Path, Path]:
    root, identity = _project_record(project_root)
    pending_dir, approved_dir = work_dirs(root, identity["project_id"])
    pending = _under(root, pending_path, "approval input")
    if not pending.is_file() or pending.parent != pending_dir:
        raise WorkIntelligenceError("approval input must be a pending work record")
    raw = _load_json(pending)
    if raw.get("state") != PENDING_STATE or _project_id(raw.get("project_id")) != identity["project_id"]:
        raise WorkIntelligenceError("cross-project work approval blocked")
    # Validate the staged record before promoting it to an approved project record.
    staged_extraction = {
        "schema_version": SCHEMA_VERSION, "project_id": raw["project_id"],
        "source_identity_key": raw.get("source_identity_key"),
        "source_envelope_sha256": raw.get("source_envelope_sha256"),
        "extractor": raw.get("extraction"), "source_revision": raw.get("source_revision"),
        "items": [raw.get("item")],
    }
    normalized = validate_extraction(staged_extraction, {
        "project_id": identity["project_id"], "identity_key": raw.get("source_identity_key"),
        "envelope_sha256": raw.get("source_envelope_sha256"),
    })
    if raw.get("item_sha256") != _pending_digest(normalized, normalized["items"][0]):
        raise WorkIntelligenceError("pending work record item digest is missing or mismatched")
    state = APPROVED_PROJECT_CANDIDATE_STATE if raw["item"]["item_type"] == "possible_new_project_workstream" else APPROVED_WORK_STATE
    approved = {**raw, "state": state, "approved_at": _utc_now(), "approved_by": _required_str({"value": approved_by}, "value", 200), "approval_reason": _required_str({"value": reason}, "value", 1000), "pending_record": pending.relative_to(root).as_posix()}
    json_path, md_path = approved_dir / pending.name, approved_dir / (pending.stem + ".md")
    _write_exclusive_json(json_path, approved)
    try:
        md_path.parent.mkdir(parents=True, exist_ok=True)
        with md_path.open("x", encoding="utf-8") as handle:
            handle.write("# Approved work item\n\n" + json.dumps({"project_id": approved["project_id"], "item_id": approved["item"]["item_id"], "state": state}, indent=2) + "\n")
    except Exception:
        json_path.unlink(missing_ok=True)
        raise
    return json_path, md_path


def check_package(root: Path) -> None:
    if not (root / "sf_work_intelligence.py").is_file():
        raise WorkIntelligenceError("canonical work-intelligence runtime is missing")


def main() -> int:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    compat = sub.add_parser("check-context-compat"); compat.add_argument("context_manager", type=Path)
    args = parser.parse_args()
    if args.command == "check-context-compat":
        print(json.dumps(check_context_compat(args.context_manager), indent=2)); return 0
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except WorkIntelligenceError as exc:
        print(f"ERROR: {exc}", file=sys.stderr); raise SystemExit(2)
