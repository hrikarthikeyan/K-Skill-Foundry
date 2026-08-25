import json
import tempfile
import unittest
from pathlib import Path

from project_fixture import approved_reference, create_project
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore

PROJECT_ID="sfp-00000000-0000-4000-8000-000000000001"


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = create_project(self.root / "customer-pilot", PROJECT_ID, "wi-1", "wi-8")
        self.store = JsonStore(self.root / "state.json")
        self.service = TaskCockpitService(self.store)

    def test_pending_candidate_is_not_task(self):
        result = self.service.add_candidate({"id":"C1","title":"Send revised deck","source_type":"teams","source_id":"m1"})
        state = self.service.state()
        self.assertFalse(result["duplicate"])
        self.assertEqual(1, len(state["candidates"]))
        self.assertEqual(0, len(state["tasks"]))

    def test_accept_task_candidate_creates_one_task_with_provenance(self):
        self.service.add_candidate({
            "id":"C1","title":"","source_type":"teams","source_id":"m1","work_item_id":"wi-1",
            "source_ref":approved_reference("wi-1"),"provenance_ref":"source:teams:m1",
            "project_root":str(self.project),"project_id":PROJECT_ID,"suggested_effort_minutes":30,
        })
        first = self.service.accept_candidate("C1", {"project_root": str(self.project)})
        second = self.service.accept_candidate("C1")
        state = self.service.state()
        self.assertEqual(1, len(state["tasks"]))
        self.assertFalse(first["idempotent"])
        self.assertTrue(second["idempotent"])
        task = state["tasks"][0]
        self.assertEqual(PROJECT_ID, task["project_id"])
        self.assertEqual("wi-1", task["work_item_id"])
        self.assertEqual("wi-1", task["display_title"])
        self.assertEqual("source:teams:m1", task["provenance_ref"])
        self.assertEqual(30, task["remaining_minutes"])

    def test_ignore_does_not_create_task(self):
        self.service.add_candidate({"id":"C1","title":"FYI","candidate_type":"fyi"})
        self.service.ignore_candidate("C1")
        state = self.service.state()
        self.assertEqual("ignored", state["candidates"][0]["review_status"])
        self.assertEqual([], state["tasks"])

    def test_non_action_candidate_accepts_without_task(self):
        self.service.add_candidate({"id":"C1","title":"Decision needed","candidate_type":"decision"})
        result = self.service.accept_candidate("C1")
        self.assertIsNone(result["task"])
        self.assertEqual("accepted", result["candidate"]["review_status"])
        self.assertEqual([], self.service.state()["tasks"])

    def test_reclassify_waiting_creates_waiting_task(self):
        self.service.add_candidate({"id":"C1","title":"Wait for customer response","candidate_type":"task"})
        self.service.reclassify_candidate("C1", "waiting")
        result = self.service.accept_candidate("C1")
        self.assertEqual("waiting", result["task"]["status"])

    def test_associate_project_reads_immutable_project_id(self):
        self.service.add_candidate({"id":"C1","title":"Prepare workshop","source_ref":"https://example.invalid/message/8"})
        candidate = self.service.associate_candidate_project("C1", self.project, work_item_id="wi-8", source_ref=approved_reference("wi-8"))
        self.assertEqual(PROJECT_ID, candidate["project_id"])
        self.assertEqual("customer-pilot", candidate["project"])
        self.assertEqual("wi-8", candidate["work_item_id"])
        self.assertEqual("", candidate["title"])

    def test_ambiguous_project_stays_unassigned(self):
        self.service.add_candidate({"id":"C1","title":"Unclear project","source_type":"outlook_email","source_id":"m1"})
        candidate = self.service.state()["candidates"][0]
        self.assertEqual("", candidate["project_id"])
        self.assertEqual("", candidate["project"])


if __name__ == "__main__":
    unittest.main()
