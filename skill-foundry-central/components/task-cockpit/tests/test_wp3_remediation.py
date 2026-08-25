import json
import tempfile
import unittest
from pathlib import Path

from project_fixture import approved_reference, create_project
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import CURRENT_SCHEMA_VERSION, JsonStore


PROJECT_A = "sfp-00000000-0000-4000-8000-000000000001"
PROJECT_B = "sfp-00000000-0000-4000-8000-000000000002"


class WP3RemediationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project_a = create_project(self.root / "project-a", PROJECT_A, "wi-a")
        self.project_b = create_project(self.root / "project-b", PROJECT_B, "wi-b")
        self.store = JsonStore(self.root / "state.json")
        self.service = TaskCockpitService(self.store)

    def project_payload(self, *, project_root=None, project_id=PROJECT_A, work_item_id="wi-a", source_id="same"):
        return {
            "id": f"C-{source_id}-{work_item_id}", "title": "", "summary": "",
            "source_type": "teams", "source_id": source_id,
            "project_root": str(project_root or self.project_a), "project_id": project_id,
            "work_item_id": work_item_id, "source_ref": approved_reference(work_item_id),
        }

    def test_project_binding_rejects_forged_identity_and_unresolved_references(self):
        forged = self.project_payload(project_id=PROJECT_B)
        with self.assertRaisesRegex(ValueError, "canonical project root identity"):
            self.service.add_task({**forged, "id": "T-forged", "estimate_minutes": 30})
        for source_ref in ("Context/work-intelligence/approved/missing.json", "../project-b/Context/work-intelligence/approved/WI-B.json", "/tmp/record.json"):
            with self.subTest(source_ref=source_ref), self.assertRaises(ValueError):
                self.service.add_task({**self.project_payload(), "id": f"T-{len(source_ref)}", "source_ref": source_ref})
        foreign = self.project_a / "Context/work-intelligence/approved/foreign.json"
        foreign.write_bytes((self.project_b / approved_reference("wi-b")).read_bytes())
        with self.assertRaises(ValueError):
            self.service.add_task({
                **self.project_payload(work_item_id="wi-b"), "id": "T-foreign",
                "source_ref": foreign.relative_to(self.project_a).as_posix(),
            })
        invalid = self.project_a / "Context/work-intelligence/approved/invalid.json"
        invalid.write_text(json.dumps({"state": "PENDING"}), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.service.add_task({**self.project_payload(), "id": "T-invalid", "source_ref": invalid.relative_to(self.project_a).as_posix()})
        self.assertEqual([], self.service.state()["tasks"])

    def test_missing_and_malformed_project_identities_fail_before_mutation(self):
        missing = self.root / "missing-identity"
        missing.mkdir()
        malformed = self.root / "malformed-identity"
        (malformed / ".skillfoundry").mkdir(parents=True)
        (malformed / ".skillfoundry/project.json").write_text("{invalid", encoding="utf-8")
        for root in (missing, malformed):
            with self.subTest(root=root.name), self.assertRaises(ValueError):
                self.service.add_task({**self.project_payload(project_root=root), "id": f"T-{root.name}"})
        self.assertEqual([], self.service.state()["tasks"])

    def test_project_binding_rejects_symlink_escape(self):
        escaped = self.project_a / "Context/work-intelligence/approved/escape.json"
        try:
            escaped.symlink_to(self.project_b / approved_reference("wi-b"))
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable")
        with self.assertRaises(ValueError):
            self.service.add_task({**self.project_payload(), "id": "T-symlink", "source_ref": escaped.relative_to(self.project_a).as_posix()})
        self.assertEqual([], self.service.state()["tasks"])

    def test_project_candidate_association_is_atomic_until_reference_is_valid(self):
        self.service.add_candidate({
            "id": "C-personal", "title": "Prepare workshop", "summary": "Owner signal",
            "source_type": "teams", "source_id": "message-1", "source_ref": "https://example.invalid/message-1",
            "provenance_ref": "source:teams:message-1",
        })
        with self.assertRaises(ValueError):
            self.service.associate_candidate_project("C-personal", self.project_a, "wi-a", "Context/work-intelligence/approved/missing.json")
        retained = self.service.state()["candidates"][0]
        self.assertEqual("Prepare workshop", retained["title"])
        self.assertEqual("Owner signal", retained["summary"])
        self.assertEqual("https://example.invalid/message-1", retained["source_ref"])
        bound = self.service.associate_candidate_project("C-personal", self.project_a, "wi-a", approved_reference("wi-a"))
        self.assertEqual("", bound["title"])
        self.assertEqual("", bound["summary"])
        self.assertEqual("source:teams:message-1", bound["provenance_ref"])

    def test_project_deduplication_isolated_by_canonical_project(self):
        first = self.service.add_candidate(self.project_payload(source_id="shared"))
        second = self.service.add_candidate(self.project_payload(
            project_root=self.project_b, project_id=PROJECT_B, work_item_id="wi-b", source_id="shared"
        ))
        replay = self.service.add_candidate(self.project_payload(source_id="shared"))
        self.assertFalse(first["duplicate"])
        self.assertFalse(second["duplicate"])
        self.assertTrue(replay["duplicate"])
        self.assertEqual(2, len(self.service.state()["candidates"]))

    def test_project_task_binding_is_immutable_after_creation(self):
        task = self.service.add_task({**self.project_payload(), "id": "T1", "estimate_minutes": 30})
        with self.assertRaises(ValueError):
            self.service.update_task(task["id"], {"source_ref": "Context/work-intelligence/approved/other.json"})
        updated = self.service.update_task(task["id"], {"status": "doing"})
        self.assertEqual("doing", updated["status"])

    def test_project_candidate_acceptance_revalidates_canonical_binding(self):
        self.service.add_candidate(self.project_payload(source_id="accept"))
        result = self.service.accept_candidate("C-accept-wi-a")
        self.assertEqual(PROJECT_A, result["task"]["project_id"])
        self.assertEqual("accepted", result["candidate"]["review_status"])
        self.assertEqual(self.project_a.resolve(), Path(result["task"]["project_root_ref"]))

    def test_project_candidate_acceptance_save_failure_preserves_recoverable_candidate(self):
        self.service.add_candidate(self.project_payload(source_id="retry"))
        original_save = self.store.save

        def fail_save(_state):
            raise OSError("simulated atomic state save failure")

        self.store.save = fail_save
        with self.assertRaises(OSError):
            self.service.accept_candidate("C-retry-wi-a", {"project_root": str(self.project_a)})
        self.store.save = original_save
        recovered = self.service.state()
        self.assertEqual([], recovered["tasks"])
        self.assertEqual("pending", recovered["candidates"][0]["review_status"])
        retry = self.service.accept_candidate("C-retry-wi-a", {"project_root": str(self.project_a)})
        self.assertEqual("accepted", retry["candidate"]["review_status"])

    def test_project_signals_bind_and_deduplicate_per_project(self):
        signals = self.root / "Signals"
        signals.mkdir()
        def write(name, root, project_id, work_item_id):
            (signals / name).write_text(json.dumps({
                "schema_version": 1, "source_type": "teams", "source_id": "shared-signal",
                "captured_at": "2026-08-24T12:00:00+00:00", "title": "", "summary": "",
                "project_root": str(root), "project_id": project_id, "work_item_id": work_item_id,
                "source_ref": approved_reference(work_item_id),
            }), encoding="utf-8")
        write("a.json", self.project_a, PROJECT_A, "wi-a")
        write("b.json", self.project_b, PROJECT_B, "wi-b")
        result = self.service.ingest_signals(signals)
        self.assertEqual(2, len(result["created"]))
        self.assertEqual(2, len(self.service.state()["candidates"]))
        write("forged.json", self.project_a, PROJECT_B, "wi-a")
        rejected = self.service.ingest_signals(signals)
        self.assertEqual(1, len(rejected["rejected"]))

    def test_legacy_default_evidence_is_not_semantic_content(self):
        state = {
            "schema_version": 2,
            "tasks": [{
                "id": "T-legacy", "project": "project-a", "project_id": PROJECT_A,
                "work_item_id": "wi-a", "source_ref": approved_reference("wi-a"),
                "evidence": {"kind": "none", "value": "", "note": ""},
            }],
            "blocks": [], "external_events": [], "candidates": [], "settings": {},
        }
        self.store.path.write_text(json.dumps(state), encoding="utf-8")
        self.assertEqual(CURRENT_SCHEMA_VERSION, self.store.load()["schema_version"])

    def test_legacy_semantic_evidence_remains_fail_closed_and_recoverable(self):
        state = {
            "schema_version": 2,
            "tasks": [{
                "id": "T-legacy", "project": "project-a", "project_id": PROJECT_A,
                "work_item_id": "wi-a", "source_ref": approved_reference("wi-a"),
                "evidence": {"kind": "file", "value": "customer.docx", "note": ""},
            }],
            "blocks": [], "external_events": [], "candidates": [], "settings": {},
        }
        original = json.dumps(state, sort_keys=True).encode("utf-8")
        self.store.path.write_bytes(original)
        with self.assertRaisesRegex(ValueError, "governed migration"):
            self.store.load()
        self.assertEqual(original, self.store.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
