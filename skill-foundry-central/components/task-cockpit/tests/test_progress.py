import os
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from task_cockpit.outlook import LocalOutlookAdapter
from task_cockpit.progress import check_progress, owner_progress_enabled

TZ=ZoneInfo("Europe/Berlin")


class ProgressTests(unittest.TestCase):
    OWNER="owner@example.com"

    def settings(self):
        return {"progress_watcher_enabled":True,"progress_warning_minutes":10}

    def test_owner_gate(self):
        self.assertTrue(owner_progress_enabled(self.settings(),self.OWNER,self.OWNER))
        self.assertFalse(owner_progress_enabled(self.settings(),self.OWNER,"someone.else@example.com"))
        self.assertFalse(owner_progress_enabled(self.settings(),"", ""))

    def test_file_evidence_on_track(self):
        now=datetime.now(TZ)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"draft.pptx"; path.write_bytes(b"demo")
            task={"status":"todo","finish_line":"Draft ready","evidence":{"kind":"file","value":str(path)}}
            block={"start":(now-timedelta(minutes=20)).isoformat(),"end":(now+timedelta(minutes=30)).isoformat()}
            result=check_progress(task,block,self.settings(),LocalOutlookAdapter(),self.OWNER,self.OWNER,now)
            self.assertEqual("on_track",result["state"])

    def test_no_evidence_after_forty_percent_needs_attention(self):
        now=datetime.now(TZ)
        task={"status":"todo","finish_line":"Draft ready","evidence":{"kind":"file","value":"/definitely/not/here.pptx"}}
        block={"start":(now-timedelta(minutes=25)).isoformat(),"end":(now+timedelta(minutes=25)).isoformat()}
        result=check_progress(task,block,self.settings(),LocalOutlookAdapter(),self.OWNER,self.OWNER,now)
        self.assertEqual("needs_attention",result["state"])

    def test_ten_minutes_left_is_at_risk(self):
        now=datetime.now(TZ)
        task={"status":"todo","finish_line":"Draft ready","evidence":{"kind":"none","value":""}}
        block={"start":(now-timedelta(minutes=40)).isoformat(),"end":(now+timedelta(minutes=9)).isoformat()}
        result=check_progress(task,block,self.settings(),LocalOutlookAdapter(),self.OWNER,self.OWNER,now)
        self.assertEqual("at_risk",result["state"])


if __name__ == "__main__":
    unittest.main()
