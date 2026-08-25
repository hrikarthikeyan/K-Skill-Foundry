import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import ROOT as APP_ROOT, default_data_path
from project_fixture import approved_reference, create_project
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import CURRENT_SCHEMA_VERSION, JsonStore


PROJECT_ID = "sfp-00000000-0000-4000-8000-000000000001"


class LandscapeBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "state.json"
        self.project = create_project(Path(self.temp.name) / "customer-pilot", PROJECT_ID, "wi-7")
        self.store = JsonStore(self.path)
        self.service = TaskCockpitService(self.store)

    def test_default_state_uses_sibling_work_area(self):
        with patch.dict(os.environ, {
            "SKILLFOUNDRY_TASK_COCKPIT_DATA": "",
            "SKILLFOUNDRY_WORK_ROOT": "",
        }):
            self.assertEqual(APP_ROOT.parents[3] / "Work" / "_TaskCockpit" / "state.json", default_data_path())

    def test_project_task_persists_reference_and_execution_fields_only(self):
        task = self.service.add_task({
            "id": "T1", "project_id": PROJECT_ID, "project_root": str(self.project),
            "work_item_id": "wi-7", "source_ref": approved_reference("wi-7"),
            "estimate_minutes": 30,
        })
        self.assertEqual("", task["title"])
        self.assertEqual("wi-7", self.service.state()["tasks"][0]["display_title"])
        persisted = self.store.load()["tasks"][0]
        self.assertEqual("", persisted["title"])
        self.assertEqual("", persisted["finish_line"])
        self.assertEqual("none", persisted["evidence"]["kind"])

    def test_project_task_rejects_semantic_content(self):
        base = {
            "id": "T1", "project_id": PROJECT_ID, "work_item_id": "wi-7",
            "source_ref": approved_reference("wi-7"), "project_root": str(self.project),
        }
        for extra in (
            {"title": "Customer action"},
            {"finish_line": "Customer outcome"},
            {"evidence": {"kind": "file", "value": "customer.docx"}},
        ):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.service.add_task({**base, **extra})

    def test_project_candidate_rejects_semantic_content(self):
        with self.assertRaises(ValueError):
            self.service.add_candidate({
                "id": "C1", "title": "Customer action", "project_id": PROJECT_ID,
                "work_item_id": "wi-7", "source_ref": approved_reference("wi-7"), "project_root": str(self.project),
            })

    def test_project_label_without_immutable_id_fails_closed(self):
        with self.assertRaises(ValueError):
            self.service.add_task({"id": "T1", "title": "Ambiguous", "project": "Customer A"})

    def test_reference_only_project_fixture_loads(self):
        self.path.write_text(json.dumps({
            "schema_version": CURRENT_SCHEMA_VERSION,
            "tasks": [{
                "id": "T1", "project_id": PROJECT_ID, "project": "customer-pilot",
                "work_item_id": "wi-7", "source_ref": approved_reference("wi-7"),
                "remaining_minutes": 30, "status": "todo",
            }],
            "blocks": [], "external_events": [], "candidates": [],
            "processed_signals": [], "notification_state": {}, "settings": {},
        }), encoding="utf-8")
        loaded = JsonStore(self.path).load()["tasks"][0]
        self.assertEqual("wi-7", loaded["work_item_id"])
        self.assertEqual(self.project.resolve(), Path(loaded["project_root_ref"]))

    def test_legacy_project_semantic_state_is_preserved_and_blocked(self):
        payload = json.dumps({
            "schema_version": 2,
            "tasks": [{"id": "T1", "project_id": PROJECT_ID, "title": "Customer action"}],
            "blocks": [], "external_events": [], "candidates": [], "settings": {},
        }, sort_keys=True).encode("utf-8")
        self.path.write_bytes(payload)
        before = hashlib.sha256(self.path.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "governed migration"):
            JsonStore(self.path).load()
        self.assertEqual(before, hashlib.sha256(self.path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
