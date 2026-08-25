import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from task_cockpit.outlook import OutlookAdapter
from task_cockpit.progress import check_progress

TZ=ZoneInfo("Europe/Berlin")

class SentOutlook(OutlookAdapter):
    def find_sent_email(self, subject_query, since):
        return {"id":"mail1","subject":"Workshop confirmation"}

class SentMailProgressTests(unittest.TestCase):
    def test_sent_mail_is_strong_completion_evidence(self):
        now=datetime.now(TZ)
        settings={"progress_watcher_enabled":True,"progress_warning_minutes":10}
        task={"status":"todo","finish_line":"Email sent","evidence":{"kind":"sent_email","value":"Workshop confirmation"}}
        block={"start":(now-timedelta(minutes=10)).isoformat(),"end":(now+timedelta(minutes=20)).isoformat()}
        result=check_progress(task,block,settings,SentOutlook(),"owner@example.com","owner@example.com",now)
        self.assertEqual("complete",result["state"])

if __name__ == "__main__":
    unittest.main()
