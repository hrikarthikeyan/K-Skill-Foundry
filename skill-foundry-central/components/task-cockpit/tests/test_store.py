import json
import tempfile
import unittest
from pathlib import Path

from task_cockpit.store import JsonStore


class StoreTests(unittest.TestCase):
    def test_atomic_store_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state.json"
            store = JsonStore(path)
            state = store.load()
            state["settings"]["work_start"] = "07:30"
            store.save(state)
            self.assertEqual("07:30", JsonStore(path).load()["settings"]["work_start"])
            self.assertTrue(path.read_text(encoding="utf-8").endswith("\n"))

    def test_rejects_block_with_unknown_task(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state.json"
            store = JsonStore(path)
            state = store.load()
            state["blocks"].append({"id":"B","task_id":"missing","start":"2026-08-24T09:00:00+02:00","end":"2026-08-24T10:00:00+02:00","status":"planned","outlook_event_id":"","locked":False,"note":""})
            with self.assertRaises(ValueError):
                store.save(state)


if __name__ == "__main__":
    unittest.main()
