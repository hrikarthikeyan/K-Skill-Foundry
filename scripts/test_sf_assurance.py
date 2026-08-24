import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("sf_assurance", ROOT / "sf_assurance.py")
mod = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(mod)

PID = "sfp-12345678-1234-1234-1234-1234567890ab"
OTHER_PID = "sfp-aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


def bind_bundle(bundle, *, evaluation_time="2026-08-23T09:01:00+02:00"):
    bundle["evaluation_subject_sha256"] = mod.evaluation_subject_sha256(bundle)
    if bundle["output_intent"] == "customer_final":
        bundle["external_evaluations"] = [
            {
                "evaluator_id": "independent-eval",
                "evaluator_version": "1.0.0",
                "dimension": dimension,
                "threshold_rule_version": "customer-final-v1",
                "evaluated_input_sha256": bundle["evaluation_subject_sha256"],
                "evaluated_at": evaluation_time,
                "result": "PASS",
                "score": 0.95,
            }
            for dimension in sorted(mod.DEFAULT_FINAL_EVALUATIONS)
        ]
    return bundle


def base_bundle(intent="internal_working"):
    excerpt = "Customer approved Option B."
    bundle = {
        "schema_version": 2,
        "project_id": PID,
        "artifact_id": "artifact-001",
        "generated_at": "2026-08-23T09:00:00+02:00",
        "skillfoundry_version": "0.7.5",
        "output_intent": intent,
        "sources": [{
            "source_id": "meeting-001", "source_type": "meeting", "source_system": "Microsoft Teams",
            "project_id": PID, "authority": "project_evidence", "instruction_trust": "data_only",
            "occurred_at": "2026-08-22T10:00:00+02:00",
        }],
        "claims": [{
            "claim_id": "c1", "type": "FACT_PROJECT_EVIDENCE", "text": "Customer approved Option B.",
            "evidence": [{"source_id": "meeting-001", "excerpt": excerpt, "excerpt_sha256": hashlib.sha256(excerpt.encode()).hexdigest()}],
        }],
        "contradictions": [], "external_evaluations": [],
    }
    return bind_bundle(bundle)


def work_record(project_id=PID, *, item_id="wi-1", item_digest="a" * 64,
                source_state="active", requires_reapproval=False):
    return {
        "record_schema_version": 2,
        "project_id": project_id,
        "item_sha256": item_digest,
        "source_revision": {
            "source_revision": "1", "source_state": source_state,
            "requires_reapproval": requires_reapproval,
        },
        "item": {"item_id": item_id},
    }


def work_bundle(record, *, project_id=PID):
    bundle = base_bundle("customer_final")
    bundle["project_id"] = project_id
    bundle["sources"][0]["project_id"] = project_id
    bundle["subject_binding"] = {
        "subject_type": "wp_c_work_item",
        "subject_id": record["item"]["item_id"],
        "subject_project_id": record["project_id"],
        "subject_schema_version": record["record_schema_version"],
        "subject_digest": record["item_sha256"],
        "authoritative_record_locator": "Context/work-intelligence/approved/work.json",
    }
    return bind_bundle(bundle)


class AssuranceTests(unittest.TestCase):
    # Original WP-A behaviour, adapted only for the hardened contract.
    def test_supported_internal_fact_is_structurally_valid(self):
        result = mod.evaluate_bundle(base_bundle())
        self.assertEqual(result["verdict"], "PASS_WITH_CONDITIONS")
        self.assertIn("NOT_EVALUATED", " ".join(result["warnings"]))

    def test_customer_final_requires_semantic_evaluators(self):
        bundle = base_bundle("customer_final")
        bundle["external_evaluations"] = []
        result = mod.evaluate_bundle(bundle)
        self.assertEqual(result["verdict"], "BLOCK")

    def test_customer_final_passes_with_required_evaluators(self):
        self.assertEqual(mod.evaluate_bundle(base_bundle("customer_final"))["verdict"], "PASS")

    def test_fact_without_evidence_blocks(self):
        bundle = base_bundle(); bundle["claims"][0]["evidence"] = []; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_wrong_authority_blocks_fact(self):
        bundle = base_bundle(); bundle["sources"][0]["authority"] = "supporting_reference"; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_cross_project_source_blocks(self):
        bundle = base_bundle(); bundle["sources"][0]["project_id"] = OTHER_PID; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_external_data_must_be_data_only(self):
        bundle = base_bundle(); bundle["sources"][0]["instruction_trust"] = "instructions_allowed"; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_bad_excerpt_digest_blocks(self):
        bundle = base_bundle(); bundle["claims"][0]["evidence"][0]["excerpt_sha256"] = "0" * 64; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_inference_requires_basis(self):
        bundle = base_bundle(); bundle["claims"] = [{"claim_id": "i1", "type": "INFERENCE", "text": "Option B is preferred.", "evidence": [], "basis_claim_ids": []}]; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_assumption_may_have_no_evidence(self):
        bundle = base_bundle(); bundle["claims"] = [{"claim_id": "a1", "type": "ASSUMPTION", "text": "Assume pilot starts in Q4.", "evidence": []}]; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "PASS_WITH_CONDITIONS")

    def test_material_contradiction_blocks_final(self):
        bundle = base_bundle("customer_final"); bundle["contradictions"] = [{"id": "k1", "severity": "material", "status": "unresolved"}]; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_material_contradiction_warns_working(self):
        bundle = base_bundle(); bundle["contradictions"] = [{"id": "k1", "severity": "material", "status": "unresolved"}]; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "PASS_WITH_CONDITIONS")

    def test_unknown_evidence_source_blocks(self):
        bundle = base_bundle(); bundle["claims"][0]["evidence"][0]["source_id"] = "missing"; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_duplicate_claim_id_blocks(self):
        bundle = base_bundle(); bundle["claims"].append(dict(bundle["claims"][0])); bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_package_check(self):
        mod.check_package(ROOT)

    # New hardening regressions for the five integration findings.
    def test_malformed_project_id_fails_closed_using_authoritative_validator(self):
        bundle = base_bundle(); bundle["project_id"] = "sfp-not-a-uuid"; bind_bundle(bundle)
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_substituted_project_id_fails_closed(self):
        bundle = base_bundle(); bundle["project_id"] = OTHER_PID; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_project_evidence_missing_project_id_blocks(self):
        bundle = base_bundle(); del bundle["sources"][0]["project_id"]; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "BLOCK")

    def test_unbound_authoritative_reference_is_allowed(self):
        bundle = base_bundle(); source = bundle["sources"][0]
        source.update({"source_type": "document", "authority": "authoritative_reference"}); del source["project_id"]
        bundle["claims"][0]["type"] = "FACT_AUTHORITATIVE_REFERENCE"; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "PASS_WITH_CONDITIONS")

    def test_evaluator_record_requires_structured_provenance(self):
        bundle = base_bundle("customer_final"); bundle["external_evaluations"][0] = {"dimension": "groundedness", "evaluator": "free-text", "result": "PASS"}
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_tampered_claim_set_invalidates_evaluator_digest(self):
        bundle = base_bundle("customer_final"); bundle["claims"][0]["text"] = "Tampered after evaluation."
        bundle["evaluation_subject_sha256"] = mod.evaluation_subject_sha256(bundle)
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_stale_evaluation_predating_artifact_fails_closed(self):
        bundle = base_bundle("customer_final")
        for item in bundle["external_evaluations"]: item["evaluated_at"] = "2026-08-23T08:59:00+02:00"
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_undeclared_bundle_field_is_rejected(self):
        bundle = base_bundle(); bundle["surprise"] = True
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_undeclared_nested_field_is_rejected(self):
        bundle = base_bundle(); bundle["sources"][0]["unexpected"] = True; bind_bundle(bundle)
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_malformed_nested_evaluation_is_rejected(self):
        bundle = base_bundle("customer_final"); bundle["external_evaluations"][0]["score"] = "high"
        with self.assertRaises(mod.AssuranceError): mod.evaluate_bundle(bundle)

    def test_extensions_namespace_is_explicitly_allowed(self):
        bundle = base_bundle(); bundle["extensions"] = {"candidate": {"note": "allowed namespace"}}; bind_bundle(bundle)
        self.assertEqual(mod.evaluate_bundle(bundle)["verdict"], "PASS_WITH_CONDITIONS")

    def test_project_receipt_is_project_local_and_immutable_by_digest(self):
        receipt = mod.evaluate_bundle(base_bundle("customer_final"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"; (root / ".skillfoundry").mkdir(parents=True); (root / "Context").mkdir()
            (root / ".skillfoundry" / "project.json").write_text(json.dumps({"schema_version": 1, "project_id": PID, "created_at": "2026-08-01T00:00:00+00:00", "project_slug_at_creation": "project"}), encoding="utf-8")
            json_path, md_path = mod.write_project_receipt(receipt, root)
            self.assertTrue(json_path.is_file() and md_path.is_file())
            self.assertTrue(json_path.is_relative_to((root / "Context").resolve()))
            self.assertIn(receipt["evaluation_subject_sha256"], str(json_path))

    def test_receipt_cannot_be_written_to_substituted_project(self):
        receipt = mod.evaluate_bundle(base_bundle("customer_final"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "other"; (root / ".skillfoundry").mkdir(parents=True); (root / "Context").mkdir()
            (root / ".skillfoundry" / "project.json").write_text(json.dumps({"schema_version": 1, "project_id": OTHER_PID, "created_at": "2026-08-01T00:00:00+00:00", "project_slug_at_creation": "other"}), encoding="utf-8")
            with self.assertRaises(mod.AssuranceError): mod.write_project_receipt(receipt, root)

    def test_receipt_cannot_follow_context_symlink_outside_project(self):
        receipt = mod.evaluate_bundle(base_bundle("customer_final"))
        with tempfile.TemporaryDirectory() as temp:
            root, outside = Path(temp) / "project", Path(temp) / "outside"
            (root / ".skillfoundry").mkdir(parents=True); outside.mkdir()
            (root / "Context").symlink_to(outside, target_is_directory=True)
            (root / ".skillfoundry" / "project.json").write_text(json.dumps({"schema_version": 1, "project_id": PID, "created_at": "2026-08-01T00:00:00+00:00", "project_slug_at_creation": "project"}), encoding="utf-8")
            with self.assertRaises(mod.AssuranceError): mod.write_project_receipt(receipt, root)

    # Cross-package v0.1.2 binding: WP-C owns the work record; WP-A resolves only
    # the recorded project/id/digest relationship and never reconstructs work logic.
    def test_work_item_binding_is_current_for_exact_authoritative_digest(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        self.assertEqual(receipt["verdict"], "PASS")
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work)["state"], "current_pass")

    def test_correct_work_id_with_wrong_digest_fails_closed(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        changed = work_record(item_digest="b" * 64)
        self.assertEqual(mod.resolve_receipt_for_work([receipt], changed)["state"], "digest_mismatch")

    def test_wrong_work_item_id_does_not_find_a_receipt(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work_record(item_id="wi-2"))["state"], "no_receipt")

    def test_same_work_item_id_in_another_project_does_not_find_a_receipt(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        other = work_record(project_id=OTHER_PID)
        self.assertEqual(mod.resolve_receipt_for_work([receipt], other)["state"], "no_receipt")

    def test_new_revision_or_reapproval_makes_old_receipt_not_current(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work_record(item_digest="b" * 64))["state"], "digest_mismatch")
        stale = work_record(requires_reapproval=True)
        self.assertEqual(mod.resolve_receipt_for_work([receipt], stale)["state"], "superseded_or_stale")

    def test_retracted_work_cannot_have_current_pass_assurance(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work_record(source_state="retracted"))["state"], "superseded_or_stale")

    def test_tampered_receipt_binding_is_rejected(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        receipt["subject_binding"]["subject_digest"] = "b" * 64
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work)["state"], "invalid_binding")

    def test_receipt_without_work_binding_cannot_assure_work(self):
        receipt = mod.evaluate_bundle(base_bundle("customer_final"))
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work_record())["state"], "no_receipt")

    def test_evaluator_for_another_evaluated_input_fails_closed(self):
        work = work_record()
        receipt = mod.evaluate_bundle(work_bundle(work))
        receipt["evaluator_records"][0]["evaluated_input_sha256"] = "0" * 64
        self.assertEqual(mod.resolve_receipt_for_work([receipt], work)["state"], "evaluation_binding_mismatch")

    def test_subject_binding_strict_schema_rejects_unknown_and_malformed_fields(self):
        work = work_record()
        bundle = work_bundle(work)
        bundle["subject_binding"]["unexpected"] = True
        bind_bundle(bundle)
        with self.assertRaises(mod.AssuranceError):
            mod.evaluate_bundle(bundle)
        bundle = work_bundle(work)
        bundle["subject_binding"]["subject_schema_version"] = "two"
        bind_bundle(bundle)
        with self.assertRaises(mod.AssuranceError):
            mod.evaluate_bundle(bundle)


if __name__ == "__main__":
    unittest.main()
