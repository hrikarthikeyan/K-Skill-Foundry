"""Generated-record proof for Context Manager → WP-C → WP-A → WP-B."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


wpc = load("wpc_real_chain", ROOT / "sf_work_intelligence.py")
cm = load("sf_context_manager_real_chain", REPO / "scripts/sf_context_manager.py")
wpa = load("wpa_real_chain", REPO / "scripts/sf_assurance.py")
wpb = load("wpb_real_chain", REPO / "scripts/sf_obsidian_projection.py")
PID = "sfp-11111111-1111-4111-8111-111111111111"


def create_project(root: Path) -> Path:
    for name in ("Inbox", "Context", ".skillfoundry"):
        (root / name).mkdir(parents=True, exist_ok=True)
    (root / ".skillfoundry/project.json").write_text(json.dumps({
        "schema_version": 1, "project_id": PID,
        "created_at": "2026-08-23T00:00:00Z", "project_slug_at_creation": root.name,
    }), encoding="utf-8")
    return root


def create_approved_work(root: Path) -> tuple[dict, Path]:
    record = cm.resolve_project(root)
    envelope = cm.validate_envelope({
        "schema_version": 1, "project_id": PID, "source_type": "email",
        "source_system": "Microsoft Outlook", "source_id": "actual-chain-001",
        "occurred_at": "2026-08-23T08:00:00Z", "captured_at": "2026-08-23T08:01:00Z",
        "captured_by": "synthetic-test", "title": "Send the revised deck",
        "summary": "Please send the revised deck after review.",
        "content": "Please send the revised deck after review.",
        "source_locator": "https://example.invalid/actual-chain-001",
    })
    _, pending = cm.ingest_envelope(envelope, record)
    _, context_path, _ = cm.approve_pending(pending, record, "human", "synthetic approval")
    context = json.loads(context_path.read_text(encoding="utf-8"))
    extraction = {
        "schema_version": 1, "project_id": PID,
        "source_identity_key": context["identity_key"],
        "source_envelope_sha256": context["envelope_sha256"],
        "extractor": {"name": "synthetic", "model": "none", "run_id": "chain-001"},
        "source_revision": {
            "source_revision": "1", "source_digest": context["envelope_sha256"],
            "previous_digest": None, "supersedes": None, "superseded_by": None,
            "source_state": "active", "requires_reapproval": False,
        },
        "items": [{
            "item_id": "wi-actual-chain-001", "item_type": "action",
            "title": "Send the revised deck", "description": "Send the revised deck after review.",
            "work_scope": "customer_project", "ownership": {
                "semantic": "assigned_to_consultant", "stated_actor": "customer",
                "normalized_actor_identity": "consultant", "ownership_basis": "direct request",
                "evidence_excerpt": "Please send the revised deck after review.",
                "confidence": 0.95, "review_state": "approved",
            },
            "due": None, "due_basis": "none", "due_window": None, "due_resolution": None,
            "confidence": 0.95, "source_locator": "https://example.invalid/actual-chain-001",
            "evidence": [{"source_locator": "https://example.invalid/actual-chain-001", "excerpt": "Please send the revised deck after review."}],
        }],
    }
    extraction_path = root / "extraction.json"
    extraction_path.write_text(json.dumps(extraction), encoding="utf-8")
    pending_work = wpc.stage_extraction(context_path, extraction_path, root)[0]
    approved_path, _ = wpc.approve_work(pending_work, root, "human", "synthetic approval")
    return json.loads(approved_path.read_text(encoding="utf-8")), approved_path


def receipt_for(work: dict) -> dict:
    excerpt = work["item"]["evidence"][0]["excerpt"]
    bundle = {
        "schema_version": 2, "project_id": work["project_id"], "artifact_id": "actual-chain-receipt",
        "generated_at": "2026-08-23T09:00:00Z", "skillfoundry_version": "0.7.5",
        "output_intent": "customer_final", "sources": [{
            "source_id": work["source_identity_key"], "source_type": "email", "source_system": "Microsoft Outlook",
            "project_id": work["project_id"], "authority": "project_evidence", "instruction_trust": "data_only",
            "occurred_at": "2026-08-23T08:00:00Z",
        }], "claims": [{
            "claim_id": "work", "type": "FACT_PROJECT_EVIDENCE", "text": excerpt,
            "evidence": [{"source_id": work["source_identity_key"], "excerpt": excerpt,
                          "excerpt_sha256": hashlib.sha256(excerpt.encode()).hexdigest()}],
        }], "contradictions": [], "required_evaluations": sorted(wpa.DEFAULT_FINAL_EVALUATIONS),
        "subject_binding": {
            "subject_type": "wp_c_work_item", "subject_id": work["item"]["item_id"],
            "subject_project_id": work["project_id"], "subject_schema_version": work["record_schema_version"],
            "subject_digest": work["item_sha256"],
            "authoritative_record_locator": "Context/work-intelligence/approved/generated.json",
        }, "external_evaluations": [],
    }
    bundle["evaluation_subject_sha256"] = wpa.evaluation_subject_sha256(bundle)
    bundle["external_evaluations"] = [{
        "evaluator_id": "independent", "evaluator_version": "1", "dimension": dimension,
        "threshold_rule_version": "v1", "evaluated_input_sha256": bundle["evaluation_subject_sha256"],
        "evaluated_at": "2026-08-23T09:01:00Z", "result": "PASS", "score": 1.0,
    } for dimension in sorted(wpa.DEFAULT_FINAL_EVALUATIONS)]
    return wpa.evaluate_bundle(bundle)


def stage_revision(root: Path, prior: dict, *, revision: str, source_state: str, requires_reapproval: bool, title: str | None = None) -> dict:
    revised = json.loads(json.dumps(prior["item"]))
    if title is not None:
        revised["title"] = title
        revised["description"] = title
    extraction = {
        "schema_version": 1, "project_id": prior["project_id"],
        "source_identity_key": prior["source_identity_key"], "source_envelope_sha256": prior["source_envelope_sha256"],
        "extractor": prior["extraction"], "source_revision": {
            "source_revision": revision, "source_digest": prior["source_envelope_sha256"],
            "previous_digest": prior["item_sha256"], "supersedes": None, "superseded_by": None,
            "source_state": source_state, "requires_reapproval": requires_reapproval,
        }, "items": [revised],
    }
    path = root / ("revision-" + revision + "-" + source_state + ".json")
    path.write_text(json.dumps(extraction), encoding="utf-8")
    context = next((root / "Context/context-intake/approved").glob("*.json"))
    pending = wpc.stage_extraction(context, path, root)[0]
    approved, _ = wpc.approve_work(pending, root, "human", "revision approval")
    return json.loads(approved.read_text(encoding="utf-8"))


class RealContextChainTests(unittest.TestCase):
    def test_actual_context_manager_to_wp_c_wp_a_wp_b_chain_and_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            root = create_project(Path(temp) / "project")
            work, approved_path = create_approved_work(root)
            self.assertEqual(wpc.validate_approved_work_record(work, root)["item_sha256"], work["item_sha256"])
            receipt = receipt_for(work)
            self.assertEqual(wpa.resolve_receipt_for_work([receipt], work)["state"], "current_pass")
            wpa.write_project_receipt(receipt, root)
            vault = Path(temp) / "vault"
            wpb.project(root, vault)
            self.assertIn("current_pass", next(vault.rglob("*wi-actual-chain-001.md")).read_text())

            tampered = json.loads(approved_path.read_text(encoding="utf-8"))
            tampered["item"]["description"] = "tampered after approval"
            approved_path.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(wpc.WorkIntelligenceError):
                wpc.validate_approved_work_record(tampered, root)
            with self.assertRaises(wpb.ProjectionError):
                wpb.project(root, Path(temp) / "tampered-vault")
            approved_path.write_text(json.dumps(work), encoding="utf-8")

            # A successor is generated through WP-C itself, not by calculating a
            # substitute digest in this test. The old receipt must not follow it.
            successor_item = dict(work["item"])
            successor_item["description"] = "Send the revised deck after final review."
            successor_extraction = {
                "schema_version": 1, "project_id": work["project_id"],
                "source_identity_key": work["source_identity_key"],
                "source_envelope_sha256": work["source_envelope_sha256"],
                "extractor": work["extraction"], "source_revision": work["source_revision"],
                "items": [successor_item],
            }
            successor_path = root / "successor-extraction.json"
            successor_path.write_text(json.dumps(successor_extraction), encoding="utf-8")
            pending_successor = wpc.stage_extraction(
                next((root / "Context/context-intake/approved").glob("*.json")), successor_path, root
            )[0]
            successor_approved, _ = wpc.approve_work(pending_successor, root, "human", "successor approval")
            successor = json.loads(successor_approved.read_text(encoding="utf-8"))
            self.assertEqual(wpa.resolve_receipt_for_work([receipt], successor)["state"], "digest_mismatch")

    def test_authoritative_history_prevents_revision_collision_and_stale_current_assurance(self):
        with tempfile.TemporaryDirectory() as temp:
            root = create_project(Path(temp) / "project")
            revision_one, _ = create_approved_work(root)
            receipt = receipt_for(revision_one)
            wpa.write_project_receipt(receipt, root)
            revision_two = stage_revision(root, revision_one, revision="2", source_state="superseded", requires_reapproval=True)
            forward = wpc.resolve_approved_work_history([revision_one, revision_two], root)
            reverse = wpc.resolve_approved_work_history([revision_two, revision_one], root)
            self.assertEqual([(x["record"]["item_sha256"], x["lifecycle"]) for x in forward], [(x["record"]["item_sha256"], x["lifecycle"]) for x in reverse])
            self.assertTrue(all(entry["lifecycle"] == "historical" for entry in forward))
            vault = Path(temp) / "vault"
            result = wpb.project(root, vault)
            self.assertFalse(result["conflicts"])
            notes = list(vault.rglob("*wi-actual-chain-001*.md"))
            rendered = "\n".join(path.read_text(encoding="utf-8") for path in notes)
            self.assertNotIn('sf_status: "open_current"\nsf_assurance_state: "current_pass"', rendered)
            self.assertIn("historically_assured", rendered)
            self.assertEqual(len(notes), 2)

    def test_active_successor_is_current_and_competing_active_history_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = create_project(Path(temp) / "project")
            revision_one, _ = create_approved_work(root)
            receipt = receipt_for(revision_one)
            wpa.write_project_receipt(receipt, root)
            revision_two = stage_revision(root, revision_one, revision="2", source_state="active", requires_reapproval=False, title="Updated action")
            history = wpc.resolve_approved_work_history([revision_one, revision_two], root)
            current = [entry for entry in history if entry["lifecycle"] == "current"]
            self.assertEqual([entry["record"]["item_sha256"] for entry in current], [revision_two["item_sha256"]])
            vault = Path(temp) / "vault"
            wpb.project(root, vault)
            current_note = next(vault.rglob("*wi-actual-chain-001.md"))
            self.assertIn("digest_mismatch", current_note.read_text(encoding="utf-8"))

            competing = stage_revision(root, revision_one, revision="3", source_state="active", requires_reapproval=False, title="Competing action")
            result = wpc.resolve_approved_work_history([revision_one, revision_two, competing], root)
            self.assertTrue(all(entry["lifecycle"] == "needs_review" for entry in result))


if __name__ == "__main__":
    unittest.main()
