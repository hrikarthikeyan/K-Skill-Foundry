import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path

from project_fixture import approved_reference, create_project
from task_cockpit.outlook import MARKER, OutlookAdapter
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore


PROJECT_ID = "sfp-00000000-0000-4000-8000-000000000091"


class RecoverableOutlook(OutlookAdapter):
    def __init__(self):
        self.events = {}

    def create_task_block(self, task, block):
        event_id = f"event-{block['id']}"
        self.events[event_id] = {
            "id": event_id,
            "subject": task["title"],
            "start": {"dateTime": block["start"]},
            "end": {"dateTime": block["end"]},
            "showAs": "busy",
            "isCancelled": False,
            "responseStatus": {"response": "accepted"},
            "body": {"content": f"{MARKER}\nTASK_ID={task['id']}\nBLOCK_ID={block['id']}"},
        }
        return event_id

    def list_events(self, start, end):
        return list(self.events.values())

    def get_event(self, event_id):
        return self.events.get(event_id)


class WP3RemediationCycle2Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = create_project(self.root / "project-a", PROJECT_ID, "wi-91")
        self.store = JsonStore(self.root / "state.json")
        self.service = TaskCockpitService(self.store)

    def project_payload(self, record_id="T-PROJECT"):
        return {
            "id": record_id,
            "title": "",
            "project_id": PROJECT_ID,
            "project_root": str(self.project),
            "work_item_id": "wi-91",
            "source_ref": approved_reference("wi-91"),
            "estimate_minutes": 30,
        }

    def test_rr01_duplicate_project_identity_fails_before_state_mutation(self):
        duplicate = self.root / "project-copy"
        shutil.copytree(self.project, duplicate)
        with self.assertRaisesRegex(ValueError, "duplicate immutable project identity"):
            self.service.add_task(self.project_payload())
        self.assertEqual([], json.loads(self.store.path.read_text(encoding="utf-8"))["tasks"])

    def test_rr02_forged_schema_v3_project_reference_is_rejected(self):
        forged_path = self.root / "forged.json"
        forged_path.write_text(json.dumps({
            "schema_version": 3,
            "tasks": [{
                "id": "T-FORGED", "title": "", "project": "arbitrary",
                "project_id": PROJECT_ID, "work_item_id": "not-approved",
                "source_ref": "Context/work-intelligence/approved/missing.json",
            }],
            "blocks": [], "external_events": [], "candidates": [],
            "processed_signals": [], "notification_state": {}, "settings": {},
        }), encoding="utf-8")
        with self.assertRaises(ValueError):
            JsonStore(forged_path).load()

    def test_rr03_stale_project_authority_blocks_update_and_scheduling(self):
        self.service.add_task(self.project_payload())
        (self.project / ".skillfoundry/project.json").unlink()
        with self.assertRaises(ValueError):
            self.service.update_task("T-PROJECT", {"status": "doing"})
        with self.assertRaises(ValueError):
            self.service.create_block({
                "id": "B-STALE", "task_id": "T-PROJECT",
                "start": "2026-08-25T10:00:00+02:00",
                "end": "2026-08-25T10:30:00+02:00",
            }, publish=False)
        raw = json.loads(self.store.path.read_text(encoding="utf-8"))
        self.assertEqual("todo", raw["tasks"][0]["status"])
        self.assertEqual([], raw["blocks"])

    def test_rr04_project_candidate_accepts_without_browser_filesystem_override(self):
        self.service.add_candidate({
            **self.project_payload("C-UI"),
            "source_type": "teams", "source_id": "ui-1", "summary": "",
        })
        result = self.service.accept_candidate("C-UI")
        self.assertEqual("accepted", result["candidate"]["review_status"])
        self.assertEqual(PROJECT_ID, result["task"]["project_id"])
        self.service.add_candidate({
            **self.project_payload("C-OVERRIDE"),
            "source_type": "teams", "source_id": "ui-2", "summary": "",
        })
        with self.assertRaisesRegex(ValueError, "project_root override"):
            self.service.accept_candidate(
                "C-OVERRIDE", {"project_root": str(self.root / "different-project")}
            )

    def test_rr05_transaction_serializes_complete_read_modify_write(self):
        original_load = self.store.load
        first_loaded = threading.Event()
        release_first = threading.Event()
        second_entered = threading.Event()
        count_lock = threading.Lock()
        call_count = 0

        def controlled_load():
            nonlocal call_count
            state = original_load()
            with count_lock:
                call_count += 1
                current = call_count
            if current == 1:
                first_loaded.set()
                release_first.wait(timeout=3)
            else:
                second_entered.set()
            return state

        self.store.load = controlled_load
        errors = []
        threads = [
            threading.Thread(
                target=lambda task_id=task_id: self._capture_add(task_id, errors),
            )
            for task_id in ("T-A", "T-B")
        ]
        threads[0].start()
        self.assertTrue(first_loaded.wait(timeout=1))
        threads[1].start()
        try:
            self.assertFalse(second_entered.wait(timeout=0.15))
        finally:
            release_first.set()
        for thread in threads:
            thread.join(timeout=3)
        self.store.load = original_load
        self.assertEqual([], errors)
        self.assertEqual(["T-A", "T-B"], sorted(item["id"] for item in original_load()["tasks"]))

    def _capture_add(self, task_id, errors):
        try:
            self.service.add_task({"id": task_id, "title": task_id, "estimate_minutes": 10})
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {exc}")

    def test_rr06_remote_create_is_recoverable_when_final_save_fails(self):
        outlook = RecoverableOutlook()
        service = TaskCockpitService(self.store, outlook_adapter=outlook)
        service.add_task({"id": "T1", "title": "Owner task", "estimate_minutes": 30})
        original_save = self.store.save
        save_count = 0

        def fail_second_save(state):
            nonlocal save_count
            save_count += 1
            if save_count == 2:
                raise OSError("simulated final persistence failure")
            return original_save(state)

        self.store.save = fail_second_save
        with self.assertRaises(OSError):
            service.create_block({
                "id": "B1", "task_id": "T1",
                "start": "2026-08-25T10:00:00+02:00",
                "end": "2026-08-25T10:30:00+02:00",
            })
        self.store.save = original_save
        persisted = self.store.load()
        self.assertEqual(1, len(persisted["blocks"]))
        self.assertEqual("", persisted["blocks"][0]["outlook_event_id"])
        self.assertEqual(1, len(outlook.events))
        persisted["settings"]["outlook_mode"] = "graph"
        self.store.save(persisted)
        refreshed = service.refresh_graph_calendar(
            "2026-08-25T00:00:00+02:00", "2026-08-26T00:00:00+02:00"
        )
        self.assertEqual(1, refreshed["recovered_blocks"])
        self.assertEqual("event-B1", self.store.load()["blocks"][0]["outlook_event_id"])

    def test_rr07_association_preserves_original_source_locator(self):
        source_url = "https://teams.example.invalid/message/opaque"
        self.service.add_candidate({
            "id": "C-PROV", "title": "Owner action", "summary": "Customer context",
            "source_type": "teams", "source_id": "opaque", "source_ref": source_url,
        })
        candidate = self.service.associate_candidate_project(
            "C-PROV", self.project, "wi-91", approved_reference("wi-91")
        )
        self.assertEqual(source_url, candidate["provenance_ref"])
        self.assertEqual(approved_reference("wi-91"), candidate["source_ref"])

    def test_rr08_duplicate_block_and_external_event_ids_are_rejected(self):
        self.service.add_task({"id": "T1", "title": "Owner task", "estimate_minutes": 60})
        block = {
            "id": "B-DUP", "task_id": "T1",
            "start": "2026-08-25T10:00:00+02:00",
            "end": "2026-08-25T10:30:00+02:00",
        }
        self.service.create_block(block, publish=False)
        with self.assertRaisesRegex(ValueError, "block id already exists"):
            self.service.create_block({**block, "start": "2026-08-25T11:00:00+02:00", "end": "2026-08-25T11:30:00+02:00"}, publish=False)
        event = {
            "id": "E-DUP", "subject": "Call",
            "start": "2026-08-25T12:00:00+02:00",
            "end": "2026-08-25T12:30:00+02:00",
        }
        self.service.add_external_event(event)
        with self.assertRaisesRegex(ValueError, "external event id already exists"):
            self.service.add_external_event(event)

    def test_existing_valid_state_resolves_after_project_folder_move(self):
        self.service.add_task(self.project_payload())
        moved = self.root / "project-moved"
        self.project.rename(moved)
        updated = self.service.update_task("T-PROJECT", {"status": "doing"})
        self.assertEqual("doing", updated["status"])
        self.assertEqual(moved.resolve(), Path(updated["project_root_ref"]))


if __name__ == "__main__":
    unittest.main()
