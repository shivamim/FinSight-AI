"""Shared-token beta access and bounded, per-process request limits."""
import os
import secrets
import threading
import time
from collections import defaultdict, deque

def access_state():
    token=os.getenv("RESEARCH_ACCESS_TOKEN","").strip()
    cloud=bool(os.getenv("RENDER"))
    return {"required":cloud or bool(token),"configured":bool(token) or not cloud}

def allowed(value):
    token=os.getenv("RESEARCH_ACCESS_TOKEN","").strip()
    if not token:
        return not bool(os.getenv("RENDER"))
    return secrets.compare_digest(token.encode(),(value or "").encode())

class RateWindow:
    def __init__(self):
        self.lock=threading.Lock()
        self.hits=defaultdict(deque)
    def allow(self,group,limit,seconds=60):
        now=time.monotonic()
        with self.lock:
            q=self.hits[group]
            while q and q[0]<=now-seconds:
                q.popleft()
            if len(q)>=limit:
                return False
            q.append(now)
            return True

def bucket(method,path):
    if method=="POST" and path=="/api/forecast":
        return "forecast",4
    if method=="POST" and path=="/api/research/jobs":
        return "research",4
    if method in ("POST","DELETE"):
        return "mutations",15
    return "reads",300
