#!/usr/bin/env python3
"""Deterministic current-state materializer for approved Work Intelligence.

This is a consumer of WP-C/WP-A authoritative records. It does not perform
semantic extraction, project routing, approval, prioritization, or M365 writes.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import sf_assurance as assurance
import sf_work_intelligence as work
from project_identity import read_project_identity, ProjectIdentityError

ACTIONABLE_TYPES = {"action", "commitment", "follow_up"}
OTHER_WORK_TYPES = {"risk", "issue"}
PERSONAL_OWNERSHIP = {"assigned_to_consultant", "consultant_commitment"}
OTHER_OWNERSHIP = {"assigned_to_other", "other_party_commitment"}
REVIEW_STATES = {"pending_human_review", "needs_human_review"}
ASSURANCE_ATTENTION_STATES = {
    "current_conditional", "assurance_failure", "no_receipt", "digest_mismatch",
    "superseded_or_stale", "invalid_binding", "evaluation_binding_mismatch",
    "invalid_work_record", "invalid_receipt",
}


class WorkStateError(RuntimeError):
    pass


def _load(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkStateError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise WorkStateError(f"JSON root must be an object: {path}")
    return value


def _identity(value: str | None) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip().casefold()


def _source_type(record: dict[str, Any]) -> str | None:
    key = record.get("source_identity_key")
    if not isinstance(key, str):
        return None
    parts = key.split("|", 2)
    return parts[1] if len(parts) == 3 else None


def _assurance_state(receipts: list[dict[str, Any]], record: dict[str, Any], lifecycle: str) -> str:
    state = assurance.resolve_receipt_for_work(receipts, record)["state"]
    if lifecycle != "current":
        if state == "current_pass":
            return "historically_assured"
        if state == "current_conditional":
            return "historically_conditional"
    return state


def _summary(entry: dict[str, Any], receipts: list[dict[str, Any]]) -> dict[str, Any]:
    record = entry["record"]
    item = record["item"]
    owner = item["ownership"]
    return {
        "item_id": item["item_id"],
        "item_digest": record["item_sha256"],
        "lifecycle": entry["lifecycle"],
        "lifecycle_reason": entry["reason"],
        "item_type": item["item_type"],
        "title": item["title"],
        "description": item["description"],
        "work_scope": item["work_scope"],
        "owner_semantic": owner.get("semantic"),
        "stated_actor": owner.get("stated_actor"),
        "normalized_actor_identity": owner.get("normalized_actor_identity"),
        "ownership_basis": owner.get("ownership_basis"),
        "review_state": owner.get("review_state"),
        "due": item.get("due"),
        "due_basis": item.get("due_basis"),
        "due_window": item.get("due_window"),
        "confidence": item.get("confidence"),
        "source_type": _source_type(record),
        "source_locator": item.get("source_locator"),
        "assurance_state": _assurance_state(receipts, record, entry["lifecycle"]),
    }


def build_current_state(records: list[dict[str, Any]], receipts: list[dict[str, Any]] | None = None,
                        consultant_identity: str | None = None, *,
                        project_root: Path | None = None) -> dict[str, Any]:
    """Materialize current logical engagement state without semantic guessing."""
    receipts = receipts or []
    try:
        resolved = work.resolve_approved_work_history(records, project_root)
    except work.WorkIntelligenceError as exc:
        raise WorkStateError(str(exc)) from exc
    summaries = [_summary(entry, receipts) for entry in resolved]
    current = [x for x in summaries if x["lifecycle"] == "current"]
    historical = [x for x in summaries if x["lifecycle"] == "historical"]
    lifecycle_review = [x for x in summaries if x["lifecycle"] == "needs_review"]

    who = _identity(consultant_identity)
    personal_actions: list[dict[str, Any]] = []
    other_owned: list[dict[str, Any]] = []
    waiting_on_others: list[dict[str, Any]] = []
    semantic_review: list[dict[str, Any]] = list(lifecycle_review)
    assurance_attention: list[dict[str, Any]] = []

    for item in current:
        owner = item["owner_semantic"]
        actor = _identity(item.get("normalized_actor_identity"))
        # An open question is, by definition, unresolved engagement state even when
        # its ownership is sufficiently clear. Keep ownership review and open-question
        # review distinct in WP-C, but surface both in the consultant review queue.
        if item["review_state"] in REVIEW_STATES or item["item_type"] == "question":
            semantic_review.append(item)
        if item["assurance_state"] in ASSURANCE_ATTENTION_STATES:
            assurance_attention.append(item)
        if item["item_type"] in ACTIONABLE_TYPES:
            if who is not None and owner in PERSONAL_OWNERSHIP and actor == who:
                personal_actions.append(item)
            elif owner in OTHER_OWNERSHIP:
                other_owned.append(item)
                if item["item_type"] == "follow_up":
                    waiting_on_others.append(item)

    by_type: dict[str, int] = {}
    for item in current:
        by_type[item["item_type"]] = by_type.get(item["item_type"], 0) + 1

    return {
        "schema_version": 1,
        "current_count": len(current),
        "historical_count": len(historical),
        "needs_review_count": len({(x["item_id"], x["item_digest"]) for x in semantic_review}),
        "semantic_needs_review_count": len({(x["item_id"], x["item_digest"]) for x in semantic_review}),
        "assurance_attention_count": len({(x["item_id"], x["item_digest"]) for x in assurance_attention}),
        "current_by_type": dict(sorted(by_type.items())),
        "personal_actions": personal_actions,
        "other_owned_work": other_owned,
        "waiting_on_others": waiting_on_others,
        "decisions": [x for x in current if x["item_type"] == "decision"],
        "open_questions": [x for x in current if x["item_type"] == "question"],
        "risks_issues": [x for x in current if x["item_type"] in OTHER_WORK_TYPES],
        "knowledge": [x for x in current if x["item_type"] == "fyi_no_action"],
        # `needs_review` is kept as a compatibility alias for semantic review only.
        # Assurance is an independent optional layer and must not rewrite WP-C semantics.
        "needs_review": list({(x["item_id"], x["item_digest"]): x for x in semantic_review}.values()),
        "semantic_needs_review": list({(x["item_id"], x["item_digest"]): x for x in semantic_review}.values()),
        "assurance_attention": list({(x["item_id"], x["item_digest"]): x for x in assurance_attention}.values()),
        "current_items": current,
        "historical_items": historical,
    }


def load_project_state(project_root: Path, consultant_identity: str | None = None) -> dict[str, Any]:
    root = project_root.expanduser().resolve()
    try:
        identity = read_project_identity(root)
    except ProjectIdentityError as exc:
        raise WorkStateError(str(exc)) from exc
    if identity is None:
        raise WorkStateError("project identity missing")
    try:
        _, work_dir = work.work_dirs(root, identity["project_id"])
    except work.WorkIntelligenceError as exc:
        raise WorkStateError(str(exc)) from exc
    receipt_dir = root / "Context/assurance-receipts"
    records = [_load(p) for p in sorted(work_dir.glob("*.json")) if p.is_file()]
    receipts = [_load(p) for p in sorted(receipt_dir.glob("**/receipt-*.json")) if p.is_file()]
    state = build_current_state(records, receipts, consultant_identity, project_root=root)
    state["project_id"] = identity["project_id"]
    state["project_root"] = str(root)
    return state


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--consultant-identity")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    state = load_project_state(args.project_root, args.consultant_identity)
    payload = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except WorkStateError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
