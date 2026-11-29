import os
import unittest
from unittest.mock import patch
from src.backend.services.access import access_state, allowed, RateWindow, bucket
from src.backend.services.job_manager import JobManager, QueueFull
import threading

class BetaTests(unittest.TestCase):
    def test_cloud_fails_closed(self):
        with patch.dict(os.environ,{"RENDER":"true","RESEARCH_ACCESS_TOKEN":""}):
            self.assertFalse(access_state()["configured"])
            self.assertFalse(allowed(None))
    def test_local_optional(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertTrue(allowed(None))
            self.assertFalse(access_state()["required"])
    def test_configured_token(self):
        with patch.dict(os.environ,{"RENDER":"true","RESEARCH_ACCESS_TOKEN":"test-secret"}):
            self.assertFalse(allowed("wrong"))
            self.assertFalse(allowed(None))
            self.assertTrue(allowed("test-secret"))
    def test_rate_limit(self):
        w=RateWindow()
        self.assertTrue(w.allow("forecast",1))
        self.assertFalse(w.allow("forecast",1))
        self.assertTrue(w.allow("reads",1))
        self.assertEqual(bucket("POST","/api/forecast"),("forecast",4))
    def test_queue_limit(self):
        q=JobManager(max_workers=1,max_active=1)
        event=threading.Event()
        try:
            q.submit(lambda job:event.wait(5))
            with self.assertRaises(QueueFull):
                q.submit(lambda job:None)
        finally:
            event.set()
            q._executor.shutdown(wait=True)

if __name__=="__main__":unittest.main()
