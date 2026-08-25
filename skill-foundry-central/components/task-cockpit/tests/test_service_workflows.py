import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from task_cockpit.service import TaskCockpitService
from task_cockpit.outlook import MARKER, OutlookAdapter
from task_cockpit.store import JsonStore

TZ=ZoneInfo("Europe/Berlin")


class FakeOutlookAdapter(OutlookAdapter):
    def __init__(self):
        self.events={}
        self.updated=[]

    def create_task_block(self, task, block):
        event_id=f"event-{block['id']}"
        self.events[event_id]=self.event(task,block,event_id)
        return event_id

    def update_task_block(self,event_id,task,block):
        self.updated.append((event_id,block["start"],block["end"]))
        self.events[event_id]=self.event(task,block,event_id)

    def delete_event(self,event_id):
        self.events.pop(event_id,None)

    def list_events(self,start,end):
        return list(self.events.values())

    def get_event(self,event_id):
        return self.events.get(event_id)

    @staticmethod
    def event(task,block,event_id):
        return {"id":event_id,"subject":task["title"],"start":{"dateTime":block["start"]},"end":{"dateTime":block["end"]},"showAs":"busy","isCancelled":False,"responseStatus":{"response":"accepted"},"body":{"content":f"{MARKER}\nTASK_ID={task['id']}\nBLOCK_ID={block['id']}"}}


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.store=JsonStore(Path(self.temp.name)/"state.json")
        self.outlook=FakeOutlookAdapter()
        self.service=TaskCockpitService(self.store,outlook_adapter=self.outlook)
        self.task=self.service.add_task({"id":"T1","title":"Prepare workshop deck","priority":"high","estimate_minutes":60,"finish_line":"Draft ready"})

    def test_release_block_never_deletes_task(self):
        b=self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        self.service.release_block("B1")
        state=self.service.state()
        self.assertEqual("T1",state["tasks"][0]["id"])
        self.assertEqual("released",state["blocks"][0]["status"])
        self.assertEqual(60,state["tasks"][0]["remaining_minutes"])

    def test_partial_completion_reduces_remaining_without_extending_next_block(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        other=self.service.add_task({"id":"T2","title":"Next task","estimate_minutes":50})
        self.service.create_block({"id":"B2","task_id":"T2","start":"2026-08-24T11:00:00+02:00","end":"2026-08-24T11:50:00+02:00"})
        self.service.complete_block("B1","partial",actual_minutes=30)
        state=self.service.state()
        t1=next(t for t in state["tasks"] if t["id"]=="T1")
        b2=next(b for b in state["blocks"] if b["id"]=="B2")
        self.assertEqual(30,t1["remaining_minutes"])
        self.assertEqual("2026-08-24T11:00:00+02:00",b2["start"])

    def test_new_confirmed_call_creates_conflict(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        self.service.add_external_event({"id":"E1","subject":"New call","start":"2026-08-24T10:30:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        conflicts=self.service.state()["derived"]["conflicts"]
        self.assertEqual(1,len(conflicts)); self.assertEqual("T1",conflicts[0]["task_id"])

    def test_completion_keeps_local_master_authoritative(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        result=self.service.complete_block("B1","done")
        self.assertEqual("done",result["task"]["status"])
        self.assertEqual(0,result["task"]["remaining_minutes"])

    def test_move_updates_local_block_and_outlook_event(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        result=self.service.update_block("B1",{"start":"2026-08-24T13:00:00+02:00","end":"2026-08-24T14:00:00+02:00"})
        self.assertEqual("2026-08-24T13:00:00+02:00",result["start"])
        self.assertEqual("event-B1",self.outlook.updated[0][0])

    def test_outlook_move_is_reconciled_without_duplicate(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        remote=self.outlook.events["event-B1"]
        remote["start"]={"dateTime":"2026-08-24T14:00:00+02:00"}
        remote["end"]={"dateTime":"2026-08-24T15:00:00+02:00"}
        state=self.store.load();state["settings"]["outlook_mode"]="graph";self.store.save(state)
        result=self.service.refresh_graph_calendar("2026-08-24T00:00:00+02:00","2026-08-25T00:00:00+02:00")
        refreshed=self.service.state()
        self.assertEqual(1,result["moved_blocks"])
        self.assertEqual("2026-08-24T14:00:00+02:00",refreshed["blocks"][0]["start"])
        self.assertEqual([],refreshed["external_events"])

    def test_outlook_delete_releases_block_but_retains_task(self):
        self.service.create_block({"id":"B1","task_id":"T1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"})
        self.outlook.events.clear()
        state=self.store.load();state["settings"]["outlook_mode"]="graph";self.store.save(state)
        result=self.service.refresh_graph_calendar("2026-08-24T00:00:00+02:00","2026-08-25T00:00:00+02:00")
        refreshed=self.service.state()
        self.assertEqual(1,result["released_blocks"])
        self.assertEqual("released",refreshed["blocks"][0]["status"])
        self.assertEqual("T1",refreshed["tasks"][0]["id"])
        self.assertEqual(60,refreshed["tasks"][0]["remaining_minutes"])


if __name__ == "__main__":
    unittest.main()
