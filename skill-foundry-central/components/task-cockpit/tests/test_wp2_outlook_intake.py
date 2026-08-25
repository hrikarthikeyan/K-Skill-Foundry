import tempfile
import unittest
from pathlib import Path

from task_cockpit.outlook import GraphOutlookAdapter, OutlookAdapter
from task_cockpit.service import TaskCockpitService
from task_cockpit.store import JsonStore


class FakeOutlook(OutlookAdapter):
    def get_message(self, message_id):
        return {"id":message_id,"subject":"Customer action","receivedDateTime":"2026-08-24T12:00:00+02:00","webLink":"https://example.invalid/mail/1","from":{"emailAddress":{"name":"Customer"}}}
    def list_flagged_messages(self, limit=20):
        return [self.get_message("m1"), self.get_message("m2")]
    def create_task_block(self, task, block):
        return f"fake-{block['id']}"
    def delete_event(self, event_id):
        return None


class CaptureGraph(GraphOutlookAdapter):
    def __init__(self):
        super().__init__()
        self.paths=[]
    def _request(self, method, path, payload=None):
        self.paths.append((method,path,payload))
        if "/messages/" in path:
            return {"id":"m1","subject":"Subject"}
        return {"value":[{"id":"m1"}]}


class OutlookIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.fake=FakeOutlook()
        self.service=TaskCockpitService(JsonStore(Path(self.temp.name)/"state.json"),outlook_adapter=self.fake)

    def test_explicit_message_import_creates_candidate_not_task(self):
        result=self.service.import_outlook_message("m1")
        self.assertFalse(result["duplicate"])
        state=self.service.state()
        self.assertEqual(1,len(state["candidates"]))
        self.assertEqual(0,len(state["tasks"]))
        self.assertEqual("outlook_email",state["candidates"][0]["source_type"])

    def test_flagged_import_is_review_first_and_idempotent(self):
        first=self.service.import_flagged_outlook()
        second=self.service.import_flagged_outlook()
        self.assertEqual(2,first["created"])
        self.assertEqual(0,first["duplicates"])
        self.assertEqual(0,second["created"])
        self.assertEqual(2,second["duplicates"])
        self.assertEqual(0,len(self.service.state()["tasks"]))

    def test_graph_methods_use_read_only_message_paths(self):
        graph=CaptureGraph()
        graph.get_message("m1")
        graph.list_flagged_messages(10)
        self.assertEqual("GET",graph.paths[0][0])
        self.assertIn("/me/messages/m1",graph.paths[0][1])
        self.assertEqual("GET",graph.paths[1][0])
        self.assertIn("flag%2FflagStatus",graph.paths[1][1])


if __name__ == "__main__":
    unittest.main()
