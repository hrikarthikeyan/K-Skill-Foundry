import json
import tempfile
import unittest
from pathlib import Path

from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore


class MigrationAndNotificationTests(unittest.TestCase):
    OWNER="owner@example.com"
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_v1_state_loads_as_v3_and_first_save_creates_backup(self):
        path = self.root / "state.json"
        v1 = {
            "schema_version":1,
            "tasks":[],"blocks":[],"external_events":[],
            "settings":{"work_start":"08:00","work_end":"18:00","owner_email":"owner@example.com","current_user_email":"owner@example.com","progress_watcher_enabled":True,"outlook_mode":"local"}
        }
        path.write_text(json.dumps(v1), encoding="utf-8")
        store = JsonStore(path)
        state = store.load()
        self.assertEqual(3, state["schema_version"])
        self.assertIn("candidates", state)
        store.save(state)
        self.assertIsNotNone(store.last_backup_path)
        self.assertTrue(store.last_backup_path.is_file())
        original = json.loads(store.last_backup_path.read_text(encoding="utf-8"))
        self.assertEqual(1, original["schema_version"])

    def test_progress_notification_is_throttled_persistently(self):
        store=JsonStore(self.root / "state.json")
        state=store.load(); state["settings"]["progress_watcher_enabled"]=True; store.save(state)
        service = TaskCockpitService(store,owner_identity=self.OWNER,current_identity=self.OWNER)
        service.add_task({"id":"T1","title":"Prepare deck","estimate_minutes":60,"evidence":{"kind":"file","value":"missing.pptx"}})
        service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        first = service.progress_notification("B1", "2026-08-24T10:30:00+02:00")
        second = service.progress_notification("B1", "2026-08-24T10:35:00+02:00")
        third = service.progress_notification("B1", "2026-08-24T11:05:00+02:00")
        self.assertTrue(first["notify"])
        self.assertFalse(second["notify"])
        self.assertEqual("cooldown", second["reason"])
        self.assertTrue(third["notify"])

    def test_non_owner_progress_never_notifies(self):
        store = JsonStore(self.root / "state.json")
        state = store.load(); state["settings"]["progress_watcher_enabled"] = True; store.save(state)
        service = TaskCockpitService(store,owner_identity=self.OWNER,current_identity="other@example.com")
        service.add_task({"id":"T1","title":"Prepare deck","estimate_minutes":60,"evidence":{"kind":"file","value":"missing.pptx"}})
        service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        result = service.progress_notification("B1", "2026-08-24T10:55:00+02:00")
        self.assertFalse(result["notify"])
        self.assertEqual("disabled", result["progress"]["state"])


if __name__ == "__main__":
    unittest.main()
