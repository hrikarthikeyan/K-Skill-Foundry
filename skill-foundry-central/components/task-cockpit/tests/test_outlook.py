import unittest

from task_cockpit.outlook import GraphOutlookAdapter, MARKER, task_block_metadata


class OutlookTests(unittest.TestCase):
    def test_graph_payload_is_private_busy_and_contains_stable_ids(self):
        task={"id":"TASK-1","title":"Prepare customer workshop deck","finish_line":"Draft ready"}
        block={"id":"BLOCK-1","start":"2026-08-24T10:00:00+02:00","end":"2026-08-24T11:00:00+02:00"}
        payload=GraphOutlookAdapter._event_payload(task,block)
        self.assertEqual("busy",payload["showAs"])
        self.assertEqual("private",payload["sensitivity"])
        self.assertIn(MARKER,payload["body"]["content"])
        self.assertIn("TASK_ID=TASK-1",payload["body"]["content"])
        self.assertIn("BLOCK_ID=BLOCK-1",payload["body"]["content"])

    def test_stable_metadata_is_parsed_for_reconciliation(self):
        event={"body":{"content":f"{MARKER}\nTASK_ID=TASK-1\nBLOCK_ID=BLOCK-1"}}
        self.assertEqual(
            {"TASK_ID":"TASK-1","BLOCK_ID":"BLOCK-1"},
            task_block_metadata(event),
        )

    def test_non_cockpit_event_has_no_metadata(self):
        self.assertIsNone(task_block_metadata({"body":{"content":"Customer call"}}))


if __name__ == "__main__":
    unittest.main()
