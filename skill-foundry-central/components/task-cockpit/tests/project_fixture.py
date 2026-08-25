from __future__ import annotations

import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sf_work_intelligence as work_intelligence


SOURCE_DIGEST = "a" * 64


def approved_reference(work_item_id: str) -> str:
    return f"Context/work-intelligence/approved/{work_item_id}.json"


def create_project(root: Path, project_id: str, *work_item_ids: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "Inbox").mkdir(exist_ok=True)
    approved = root / "Context" / "work-intelligence" / "approved"
    approved.mkdir(parents=True)
    metadata = root / ".skillfoundry"
    metadata.mkdir()
    (metadata / "project.json").write_text(json.dumps({
        "schema_version": 1,
        "project_id": project_id,
        "created_at": "2026-08-24T00:00:00Z",
        "project_slug_at_creation": root.name,
    }), encoding="utf-8")
    for work_item_id in work_item_ids:
        (approved / f"{work_item_id}.json").write_text(
            json.dumps(_approved_record(project_id, work_item_id)), encoding="utf-8"
        )
    return root


def _approved_record(project_id: str, work_item_id: str) -> dict:
    evidence = f"Evidence for {work_item_id}."
    item = {
        "item_id": work_item_id,
        "item_type": "action",
        "title": work_item_id,
        "description": work_item_id,
        "work_scope": "customer_project",
        "ownership": {
            "semantic": "assigned_to_consultant",
            "stated_actor": "consultant@example.invalid",
            "normalized_actor_identity": "consultant@example.invalid",
            "ownership_basis": "test evidence",
            "evidence_excerpt": evidence,
            "confidence": 0.95,
            "review_state": "approved",
        },
        "due": None,
        "due_basis": "none",
        "due_window": None,
        "due_resolution": None,
        "confidence": 0.95,
        "source_locator": f"https://example.invalid/{work_item_id}",
        "evidence": [{"source_locator": f"https://example.invalid/{work_item_id}", "excerpt": evidence}],
    }
    extraction = {
        "schema_version": 1,
        "project_id": project_id,
        "source_identity_key": f"{project_id}|email|source-{work_item_id}",
        "source_envelope_sha256": SOURCE_DIGEST,
        "extractor": {"name": "test", "model": "test", "run_id": work_item_id},
        "source_revision": {
            "source_revision": "1", "source_digest": SOURCE_DIGEST, "previous_digest": None,
            "supersedes": None, "superseded_by": None, "source_state": "active", "requires_reapproval": False,
        },
        "items": [item],
    }
    normalized = work_intelligence.validate_extraction(extraction, {
        "project_id": project_id,
        "identity_key": extraction["source_identity_key"],
        "envelope_sha256": SOURCE_DIGEST,
    })
    normalized_item = normalized["items"][0]
    return work_intelligence.validate_approved_work_record({
        "record_schema_version": work_intelligence.WORK_RECORD_SCHEMA_VERSION,
        "state": "APPROVED_WORK_ITEM",
        "staged_at": "2026-08-24T08:00:00Z",
        "approved_at": "2026-08-24T08:01:00Z",
        "approved_by": "human",
        "approval_reason": "test",
        "project_id": project_id,
        "source_identity_key": normalized["source_identity_key"],
        "source_envelope_sha256": SOURCE_DIGEST,
        "source_revision": normalized["source_revision"],
        "extraction": normalized["extractor"],
        "item_sha256": work_intelligence._pending_digest(normalized, normalized_item),
        "item": normalized_item,
        "pending_record": f"Inbox/work-intelligence/pending/{work_item_id}.json",
    })
