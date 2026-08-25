import tempfile
import unittest
from datetime import date
from pathlib import Path

from task_cockpit.models import Block, ExternalEvent
from task_cockpit.scheduler import day_capacity
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore


class CapacityAndEodTests(unittest.TestCase):
    def test_capacity_excludes_confirmed_meeting_but_not_tentative(self):
        events = [
            ExternalEvent(id="E1",subject="Confirmed",start="2026-08-24T10:00:00+02:00",end="2026-08-24T11:00:00+02:00"),
            ExternalEvent(id="E2",subject="Tentative",start="2026-08-24T12:00:00+02:00",end="2026-08-24T13:00:00+02:00",tentative=True),
        ]
        result = day_capacity(date(2026,8,24),timezone="Europe/Berlin",work_start="08:00",work_end="18:00",blocks=[],events=events)
        self.assertEqual(600, result["work_window_minutes"])
        self.assertEqual(60, result["confirmed_meeting_minutes"])
        self.assertEqual(540, result["work_capacity_minutes"])

    def test_capacity_reports_unallocated_time_after_task_block(self):
        blocks = [Block(id="B1",task_id="T1",start="2026-08-24T08:00:00+02:00",end="2026-08-24T09:00:00+02:00")]
        result = day_capacity(date(2026,8,24),timezone="Europe/Berlin",work_start="08:00",work_end="10:00",blocks=blocks,events=[])
        self.assertEqual(120, result["work_capacity_minutes"])
        self.assertEqual(60, result["planned_task_minutes"])
        self.assertEqual(60, result["unallocated_minutes"])

    def test_end_of_day_preserves_unfinished_task(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        service = TaskCockpitService(JsonStore(Path(temp.name)/"state.json"))
        service.add_task({"id":"T1","title":"Finish deck","estimate_minutes":90,"remaining_minutes":45,"due_date":"2026-08-25"})
        before = service.state()["tasks"][0].copy()
        result = service.end_of_day("2026-08-24")
        after = service.state()["tasks"][0]
        self.assertEqual(before["id"], after["id"])
        self.assertEqual(45, after["remaining_minutes"])
        self.assertEqual(45, result["remaining_minutes"])
        self.assertTrue(result["next_plan"]["proposals"])


if __name__ == "__main__":
    unittest.main()
