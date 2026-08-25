import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from task_cockpit.models import Block, ExternalEvent, Task
from task_cockpit.scheduler import find_conflicts, propose_reflow

TZ = ZoneInfo("Europe/Berlin")


def task(task_id, title, minutes, priority="normal", due="2026-08-24"):
    return Task(id=task_id,title=title,remaining_minutes=minutes,estimate_minutes=minutes,priority=priority,due_date=due)


def block(block_id, task_id, start, end, locked=False):
    return Block(id=block_id,task_id=task_id,start=start,end=end,locked=locked)


class SchedulerTests(unittest.TestCase):
    def test_confirmed_meeting_conflicts_but_tentative_does_not(self):
        blocks=[block("B1","T1","2026-08-24T10:00:00+02:00","2026-08-24T11:00:00+02:00")]
        confirmed=ExternalEvent(id="E1",subject="Call",start="2026-08-24T10:30:00+02:00",end="2026-08-24T11:00:00+02:00")
        tentative=ExternalEvent(id="E2",subject="Invite",start="2026-08-24T10:15:00+02:00",end="2026-08-24T10:30:00+02:00",tentative=True)
        result=find_conflicts(blocks,[confirmed,tentative])
        self.assertEqual(1,len(result))
        self.assertEqual(30,result[0]["overlap_minutes"])

    def test_reflow_respects_meetings_and_existing_blocks(self):
        tasks=[task("T1","High task",60,"high"),task("T2","Normal task",50)]
        blocks=[block("B0","T2","2026-08-24T09:00:00+02:00","2026-08-24T09:50:00+02:00")]
        events=[ExternalEvent(id="E1",subject="Meeting",start="2026-08-24T10:00:00+02:00",end="2026-08-24T11:00:00+02:00")]
        result=propose_reflow(tasks,blocks,events,timezone="Europe/Berlin",work_start="08:00",work_end="18:00",start_from=datetime(2026,8,24,8,30,tzinfo=TZ),days=1)
        t1=[x for x in result["proposals"] if x["task_id"]=="T1"]
        self.assertTrue(t1)
        for p in result["proposals"]:
            self.assertFalse(p["start"] < "2026-08-24T11:00:00+02:00" and p["end"] > "2026-08-24T10:00:00+02:00")

    def test_impossible_workload_is_reported_not_hidden(self):
        tasks=[task("T1","Large",600,"critical")]
        result=propose_reflow(tasks,[],[],timezone="Europe/Berlin",work_start="08:00",work_end="10:00",start_from=datetime(2026,8,24,8,0,tzinfo=TZ),days=1)
        self.assertFalse(result["fit"])
        self.assertGreater(result["unscheduled"][0]["minutes"],0)

    def test_specific_task_titles_survive_into_proposals(self):
        tasks=[task("T1","Prepare customer workshop deck",50,"high")]
        result=propose_reflow(tasks,[],[],timezone="Europe/Berlin",work_start="08:00",work_end="18:00",start_from=datetime(2026,8,24,8,0,tzinfo=TZ),days=1)
        self.assertEqual("Prepare customer workshop deck",result["proposals"][0]["task_title"])


if __name__ == "__main__":
    unittest.main()
