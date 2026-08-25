import json
import tempfile
import unittest
from pathlib import Path

from project_fixture import approved_reference, create_project
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore


class SignalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = create_project(self.root / "customer-pilot", "sfp-00000000-0000-4000-8000-000000000001", "wi-7")
        self.store = JsonStore(self.root / "state.json")
        self.service = TaskCockpitService(self.store)
        self.signals = self.root / "Signals"
        self.signals.mkdir()

    def write_signal(self, name, **overrides):
        data = {
            "schema_version": 1,
            "source_type": "teams_message",
            "source_id": "msg-1",
            "source_ref": "https://example.invalid/teams/msg-1",
            "captured_at": "2026-08-24T12:00:00+02:00",
            "title": "Prepare workshop agenda",
            "summary": "Explicit owner-selected action signal",
            "candidate_type": "task",
        }
        data.update(overrides)
        (self.signals / name).write_text(json.dumps(data), encoding="utf-8")

    def test_signal_creates_candidate_not_task_and_moves_processed(self):
        self.write_signal("one.json")
        result = self.service.ingest_signals(self.signals)
        state = self.service.state()
        self.assertEqual(1, len(result["created"]))
        self.assertEqual(1, len(state["candidates"]))
        self.assertEqual([], state["tasks"])
        self.assertTrue((self.signals / "Processed" / "one.json").is_file())

    def test_duplicate_signal_is_idempotent(self):
        self.write_signal("one.json")
        self.service.ingest_signals(self.signals)
        self.write_signal("two.json")
        result = self.service.ingest_signals(self.signals)
        self.assertEqual([], result["created"])
        self.assertEqual(["personal:teams_message:msg-1"], result["duplicates"])
        self.assertEqual(1, len(self.service.state()["candidates"]))

    def test_malformed_signal_is_rejected_without_candidate(self):
        (self.signals / "bad.json").write_text("{not json", encoding="utf-8")
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["rejected"]))
        self.assertEqual([], self.service.state()["candidates"])
        rejected = list((self.signals / "Rejected").glob("bad.json"))
        reasons = list((self.signals / "Rejected").glob("bad.json.reason.txt"))
        self.assertEqual(1, len(rejected))
        self.assertEqual(1, len(reasons))

    def test_oversized_signal_is_rejected(self):
        payload = "x" * (70 * 1024)
        (self.signals / "large.json").write_text(payload, encoding="utf-8")
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["rejected"]))

    def test_meeting_action_signal_uses_same_review_contract(self):
        self.write_signal("meeting.json", source_type="meeting_action", source_id="meeting-42", title="Send workshop follow-up")
        result = self.service.ingest_signals(self.signals)
        candidate = result["created"][0]
        self.assertEqual("meeting_action", candidate["source_type"])
        self.assertEqual("pending", candidate["review_status"])
        self.assertEqual([], self.service.state()["tasks"])

    def test_project_signal_accepts_reference_only_shape(self):
        self.write_signal(
            "project.json", project_id="sfp-00000000-0000-4000-8000-000000000001",
            project_root=str(self.project), work_item_id="wi-7", source_ref=approved_reference("wi-7"), title="", summary="",
        )
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["created"]))
        self.assertEqual("wi-7", result["created"][0]["work_item_id"])

    def test_project_signal_rejects_semantic_content(self):
        self.write_signal(
            "project-content.json", project_id="sfp-00000000-0000-4000-8000-000000000001",
            project_root=str(self.project), work_item_id="wi-7", source_ref=approved_reference("wi-7"),
        )
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["rejected"]))
        self.assertEqual([], self.service.state()["candidates"])

    def test_signal_symlink_is_rejected(self):
        outside = self.root / "outside.json"
        outside.write_text(json.dumps({
            "schema_version": 1,
            "source_type": "teams_message",
            "source_id": "symlink-1",
            "title": "Should not be followed",
        }), encoding="utf-8")
        link = self.signals / "linked.json"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable")
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["rejected"]))
        self.assertEqual([], self.service.state()["candidates"])
        self.assertTrue((self.signals / "Rejected" / "linked.json").is_symlink())

    def test_persistence_failure_does_not_lose_or_quarantine_valid_signal(self):
        self.write_signal("retry.json", source_id="retry-1")
        original_save = self.store.save

        def fail_save(_state):
            raise OSError("simulated persistence failure")

        self.store.save = fail_save
        with self.assertRaises(OSError):
            self.service.ingest_signals(self.signals)
        self.assertTrue((self.signals / "retry.json").is_file())
        self.assertFalse((self.signals / "Processed" / "retry.json").exists())
        self.assertFalse((self.signals / "Rejected" / "retry.json").exists())

        self.store.save = original_save
        result = self.service.ingest_signals(self.signals)
        self.assertEqual(1, len(result["created"]))
        self.assertTrue((self.signals / "Processed" / "retry.json").is_file())


if __name__ == "__main__":
    unittest.main()
