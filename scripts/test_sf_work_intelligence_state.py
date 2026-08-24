#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec); assert spec.loader; spec.loader.exec_module(module)
    return module

wi = load("sf_work_intelligence")
assurance = load("sf_assurance")
state = load("sf_work_intelligence_state")
projection = load("sf_obsidian_projection")

PID = "sfp-11111111-1111-4111-8111-111111111111"
OTHER_PID = "sfp-22222222-2222-4222-8222-222222222222"
SOURCE_DIGEST = "a" * 64


def approved_record(item_id: str, item_type: str, semantic: str, actor: str | None,
                    *, review_state: str = "approved", source_type: str = "email",
                    title: str | None = None, project_id: str = PID):
    evidence = f"Evidence for {item_id}."
    item = {
        "item_id": item_id,
        "item_type": item_type,
        "title": title or item_id,
        "description": title or item_id,
        "work_scope": "customer_project",
        "ownership": {
            "semantic": semantic,
            "stated_actor": actor or "not stated",
            "normalized_actor_identity": actor,
            "ownership_basis": "synthetic evidence-backed test",
            "evidence_excerpt": evidence,
            "confidence": 0.95,
            "review_state": review_state,
        },
        "due": None,
        "due_basis": "none",
        "due_window": None,
        "due_resolution": None,
        "confidence": 0.95,
        "source_locator": f"https://example.invalid/{item_id}",
        "evidence": [{"source_locator": f"https://example.invalid/{item_id}", "excerpt": evidence}],
    }
    extraction = {
        "schema_version": 1,
        "project_id": project_id,
        "source_identity_key": f"{project_id}|{source_type}|source-{item_id}",
        "source_envelope_sha256": SOURCE_DIGEST,
        "extractor": {"name": "test", "model": "test", "run_id": item_id},
        "source_revision": {
            "source_revision": "1", "source_digest": SOURCE_DIGEST, "previous_digest": None,
            "supersedes": None, "superseded_by": None, "source_state": "active", "requires_reapproval": False,
        },
        "items": [item],
    }
    normalized = wi.validate_extraction(extraction, {
        "project_id": project_id, "identity_key": extraction["source_identity_key"], "envelope_sha256": SOURCE_DIGEST,
    })
    normalized_item = normalized["items"][0]
    digest = wi._pending_digest(normalized, normalized_item)
    record = {
        "record_schema_version": wi.WORK_RECORD_SCHEMA_VERSION,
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
        "item_sha256": digest,
        "item": normalized_item,
        "pending_record": f"Inbox/work-intelligence/pending/{item_id}.json",
    }
    return wi.validate_approved_work_record(record)


def receipt_for(record: dict):
    excerpt = record["item"]["evidence"][0]["excerpt"]
    project_id = record["project_id"]
    bundle = {
        "schema_version": 2,
        "project_id": project_id,
        "artifact_id": f"receipt-{record['item']['item_id']}",
        "generated_at": "2026-08-24T09:00:00Z",
        "skillfoundry_version": "0.8.0",
        "output_intent": "internal_working",
        "sources": [{
            "source_id": record["source_identity_key"], "source_type": record["source_identity_key"].split("|")[1],
            "source_system": "test", "project_id": project_id, "authority": "project_evidence",
            "instruction_trust": "data_only", "occurred_at": "2026-08-24T08:00:00Z",
        }],
        "claims": [{
            "claim_id": "claim", "type": "FACT_PROJECT_EVIDENCE", "text": excerpt,
            "evidence": [{"source_id": record["source_identity_key"], "excerpt": excerpt,
                          "excerpt_sha256": hashlib.sha256(excerpt.encode()).hexdigest()}],
        }],
        "contradictions": [],
        "external_evaluations": [],
        "subject_binding": {
            "subject_type": "wp_c_work_item", "subject_id": record["item"]["item_id"],
            "subject_project_id": project_id, "subject_schema_version": record["record_schema_version"],
            "subject_digest": record["item_sha256"],
            "authoritative_record_locator": f"Context/work-intelligence/approved/{record['item']['item_id']}.json",
        },
    }
    bundle["evaluation_subject_sha256"] = assurance.evaluation_subject_sha256(bundle)
    return assurance.evaluate_bundle(bundle)


def project_with_records(root: Path, project_id: str, records: list[dict]) -> Path:
    root.mkdir(parents=True)
    (root / "Inbox").mkdir()
    approved = root / "Context/work-intelligence/approved"
    approved.mkdir(parents=True)
    metadata = root / ".skillfoundry"
    metadata.mkdir()
    (metadata / "project.json").write_text(json.dumps({
        "schema_version": 1,
        "project_id": project_id,
        "created_at": "2026-08-24T00:00:00Z",
        "project_slug_at_creation": root.name,
    }), encoding="utf-8")
    for index, record in enumerate(records, start=1):
        (approved / f"record-{index}.json").write_text(json.dumps(record), encoding="utf-8")
    return root


class StateTests(unittest.TestCase):
    def test_pass_with_conditions_resolves_as_conditional_not_failure(self):
        record = approved_record("wi-decision", "decision", "other_party_commitment", "customer@example.invalid")
        receipt = receipt_for(record)
        self.assertEqual(receipt["verdict"], "PASS_WITH_CONDITIONS")
        self.assertEqual(assurance.resolve_receipt_for_work([receipt], record)["state"], "current_conditional")

    def test_current_state_separates_accountability_and_knowledge(self):
        records = [
            approved_record("wi-me", "action", "assigned_to_consultant", "consultant@example.invalid"),
            approved_record("wi-other", "follow_up", "assigned_to_other", "external.owner@example.invalid"),
            approved_record("wi-decision", "decision", "other_party_commitment", "sponsor@example.invalid"),
            approved_record("wi-question", "question", "ownership_uncertain", None, review_state="needs_human_review"),
            approved_record("wi-knowledge", "fyi_no_action", "fyi_no_action", "team@example.invalid"),
        ]
        receipts = [receipt_for(r) for r in records]
        value = state.build_current_state(records, receipts, "consultant@example.invalid")
        self.assertEqual(value["current_count"], 5)
        self.assertEqual([x["item_id"] for x in value["personal_actions"]], ["wi-me"])
        self.assertEqual([x["item_id"] for x in value["waiting_on_others"]], ["wi-other"])
        self.assertEqual([x["item_id"] for x in value["decisions"]], ["wi-decision"])
        self.assertEqual([x["item_id"] for x in value["open_questions"]], ["wi-question"])
        self.assertEqual([x["item_id"] for x in value["knowledge"]], ["wi-knowledge"])
        self.assertEqual([x["item_id"] for x in value["needs_review"]], ["wi-question"])

    def test_open_question_is_semantic_review_even_when_ownership_is_approved(self):
        record = approved_record("wi-open-question", "question", "request", "team@example.invalid")
        value = state.build_current_state([record], [], "consultant@example.invalid")
        self.assertEqual(value["semantic_needs_review_count"], 1)
        self.assertEqual([x["item_id"] for x in value["semantic_needs_review"]], ["wi-open-question"])
        self.assertEqual([x["item_id"] for x in value["open_questions"]], ["wi-open-question"])

    def test_assurance_is_optional_for_semantic_current_state(self):
        record = approved_record("wi-no-receipt", "decision", "other_party_commitment", "sponsor@example.invalid")
        value = state.build_current_state([record], [], "consultant@example.invalid")
        self.assertEqual(value["current_count"], 1)
        # A missing optional WP-A receipt should be visible as assurance metadata,
        # but should not turn otherwise approved WP-C semantics into a human-review item.
        self.assertEqual(value["needs_review_count"], 0)
        self.assertEqual(value["semantic_needs_review_count"], 0)
        self.assertEqual(value["assurance_attention_count"], 1)
        self.assertEqual(value["current_items"][0]["assurance_state"], "no_receipt")


    def test_conditional_assurance_is_attention_not_semantic_reclassification(self):
        record = approved_record("wi-conditional", "decision", "other_party_commitment", "sponsor@example.invalid")
        receipt = receipt_for(record)
        value = state.build_current_state([record], [receipt], "consultant@example.invalid")
        self.assertEqual(value["current_items"][0]["assurance_state"], "current_conditional")
        self.assertEqual(value["semantic_needs_review_count"], 0)
        self.assertEqual(value["assurance_attention_count"], 1)

    def test_projection_routes_current_semantics_and_conditional_assurance(self):
        cases = [
            (approved_record("wi-decision", "decision", "other_party_commitment", "sponsor@example.invalid"), "40-Decisions"),
            (approved_record("wi-question", "question", "request", "owner@example.invalid"), "05-Needs-Review"),
            (approved_record("wi-knowledge", "fyi_no_action", "fyi_no_action", "team@example.invalid"), "60-Knowledge"),
            (approved_record("wi-meeting", "fyi_no_action", "fyi_no_action", "team@example.invalid", source_type="meeting"), "50-Meetings"),
            (approved_record("wi-action", "action", "assigned_to_other", "owner@example.invalid"), "30-Actions"),
        ]
        for record, expected in cases:
            receipt = receipt_for(record)
            resolved = wi.resolve_approved_work_history([record])[0]
            folder, _, _ = projection._render_work(resolved, "project", [receipt])
            self.assertEqual(folder, expected, record["item"]["item_id"])

    def test_review_state_is_bounded(self):
        record = approved_record("wi-valid", "action", "assigned_to_consultant", "consultant@example.invalid")
        bad = json.loads(json.dumps(record))
        bad["item"]["ownership"]["review_state"] = "whatever-the-model-invented"
        with self.assertRaises(wi.WorkIntelligenceError):
            wi.validate_approved_work_record(bad)

    def test_disk_loader_accepts_same_project_approved_records(self):
        record = approved_record("wi-same-project", "decision", "other_party_commitment", "owner@example.invalid")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = project_with_records(Path(temp_dir) / "project-a", PID, [record])
            value = state.load_project_state(root)
        self.assertEqual(value["project_id"], PID)
        self.assertEqual([item["item_id"] for item in value["current_items"]], ["wi-same-project"])

    def test_disk_loader_rejects_foreign_project_approved_record(self):
        foreign = approved_record("wi-project-a", "decision", "other_party_commitment", "owner@example.invalid")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = project_with_records(Path(temp_dir) / "project-b", OTHER_PID, [foreign])
            with self.assertRaisesRegex(state.WorkStateError, "project root identity does not match requested project_id"):
                state.load_project_state(root)

    def test_disk_loader_rejects_entire_mixed_project_set(self):
        local = approved_record("wi-project-a-local", "decision", "other_party_commitment", "owner@example.invalid")
        foreign = approved_record(
            "wi-project-b-foreign", "decision", "other_party_commitment",
            "external.owner@example.invalid", project_id=OTHER_PID,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = project_with_records(Path(temp_dir) / "project-a", PID, [local, foreign])
            with self.assertRaisesRegex(state.WorkStateError, "project root identity does not match requested project_id"):
                state.load_project_state(root)

    def test_cli_foreign_record_failure_does_not_write_output(self):
        foreign = approved_record("wi-project-a", "decision", "other_party_commitment", "owner@example.invalid")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = project_with_records(Path(temp_dir) / "project-b", OTHER_PID, [foreign])
            output = root / "materialized/current-state.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "sf_work_intelligence_state.py"), str(root), "--output", str(output)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("project root identity does not match requested project_id", result.stderr)
            self.assertFalse(output.exists())
            self.assertFalse(output.parent.exists())


if __name__ == "__main__":
    unittest.main()
