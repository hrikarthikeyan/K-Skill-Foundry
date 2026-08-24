"""Candidate-boundary proof: WP-C supplies provenance; WP-A supplies assurance."""
from __future__ import annotations

import hashlib
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
WPC_SPEC = importlib.util.spec_from_file_location("wpc", ROOT / "sf_work_intelligence.py")
wpc = importlib.util.module_from_spec(WPC_SPEC); assert WPC_SPEC.loader; WPC_SPEC.loader.exec_module(wpc)
WPA_SPEC = importlib.util.spec_from_file_location("wpa", REPO / "scripts/sf_assurance.py")
wpa = importlib.util.module_from_spec(WPA_SPEC); assert WPA_SPEC.loader; WPA_SPEC.loader.exec_module(wpa)

PID = "sfp-11111111-1111-4111-8111-111111111111"
OTHER = "sfp-22222222-2222-4222-8222-222222222222"


def approved_context():
    envelope = {"schema_version": 1, "project_id": PID, "source_type": "email", "source_system": "Microsoft Outlook", "source_id": "mail-1", "occurred_at": "2026-08-23T08:00:00+02:00", "captured_at": "2026-08-23T08:01:00+02:00", "captured_by": "adapter", "title": "Decision", "summary": "Customer confirmed Option B.", "tags": ["instruction-trust:data-only", "source-content-sha256:" + "a" * 64]}
    return {"record_schema_version": 1, "state": "APPROVED_PROJECT_CONTEXT", "approved_at": "2026-08-23T08:10:00Z", "approved_by": "human", "approval_reason": "reviewed", "project_id": PID, "identity_key": wpc.identity_key(envelope), "envelope_sha256": wpc.envelope_sha256(envelope), "pending_record": "Inbox/context-intake/pending/mail-1.json", "envelope": envelope}


def bundle(context, text="Customer confirmed Option B."):
    excerpt_digest = hashlib.sha256(text.encode()).hexdigest()
    result = {"schema_version": 2, "project_id": context["project_id"], "artifact_id": "work-claim", "generated_at": "2026-08-23T10:00:00+02:00", "skillfoundry_version": "0.7.5", "output_intent": "internal_working", "sources": [{"source_id": context["identity_key"], "source_type": "email", "source_system": "Microsoft Outlook", "project_id": context["project_id"], "authority": "project_evidence", "instruction_trust": "data_only", "occurred_at": "2026-08-23T08:00:00+02:00"}], "claims": [{"claim_id": "decision", "type": "FACT_PROJECT_EVIDENCE", "text": text, "evidence": [{"source_id": context["identity_key"], "excerpt": text, "excerpt_sha256": excerpt_digest}]}], "contradictions": [], "external_evaluations": []}
    result["evaluation_subject_sha256"] = wpa.evaluation_subject_sha256(result)
    return result


class WPAIntegrationTests(unittest.TestCase):
    def test_project_identity_and_evidence_digest_survive_into_wp_a(self):
        context = wpc.validate_approved_context(approved_context())
        receipt = wpa.evaluate_bundle(bundle(context))
        self.assertEqual(receipt["verdict"], "PASS_WITH_CONDITIONS")
        self.assertEqual(receipt["project_id"], context["project_id"])

    def test_unsupported_assertion_and_cross_project_claim_block_assurance(self):
        context = wpc.validate_approved_context(approved_context())
        unsupported = bundle(context); unsupported["claims"][0]["evidence"] = []; unsupported["evaluation_subject_sha256"] = wpa.evaluation_subject_sha256(unsupported)
        self.assertEqual(wpa.evaluate_bundle(unsupported)["verdict"], "BLOCK")
        mismatched = bundle(context); mismatched["sources"][0]["project_id"] = OTHER; mismatched["evaluation_subject_sha256"] = wpa.evaluation_subject_sha256(mismatched)
        self.assertEqual(wpa.evaluate_bundle(mismatched)["verdict"], "BLOCK")

    def test_corrected_source_changes_assurance_subject_and_requires_new_receipt(self):
        context = wpc.validate_approved_context(approved_context())
        original = bundle(context, "We decided Option A.")
        corrected = bundle(context, "Correction: we decided Option B.")
        self.assertNotEqual(wpa.evaluation_subject_sha256(original), wpa.evaluation_subject_sha256(corrected))
        extraction = {"schema_version": 1, "project_id": PID, "source_identity_key": context["identity_key"], "source_envelope_sha256": context["envelope_sha256"], "extractor": {"name": "extractor", "model": "model", "run_id": "2"}, "source_revision": {"source_revision": "2", "source_digest": context["envelope_sha256"], "previous_digest": "b" * 64, "supersedes": "decision-a", "superseded_by": None, "source_state": "corrected", "requires_reapproval": True}, "items": [{"item_id": "wi-2", "item_type": "decision", "title": "Option B", "description": "Corrected decision.", "work_scope": "customer_project", "ownership": {"semantic": "ownership_uncertain", "stated_actor": "customer", "normalized_actor_identity": "customer", "ownership_basis": "correction", "evidence_excerpt": "Correction: we decided Option B.", "confidence": 1.0, "review_state": "needs_human_review"}, "due": None, "due_basis": "none", "due_window": None, "due_resolution": None, "confidence": 1.0, "source_locator": None, "evidence": [{"source_locator": None, "excerpt": "Correction: we decided Option B."}]}]}
        self.assertTrue(wpc.validate_extraction(extraction, context)["source_revision"]["requires_reapproval"])


if __name__ == "__main__":
    unittest.main()
