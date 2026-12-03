"""Minimal GitHub REST client for the host repository, and the exact-commit deployment gate.

The gate reads the commit statuses that the hosting provider's GitHub app posts
(e.g. context "Vercel") for one exact SHA. An older green commit never counts.
"""
from __future__ import annotations
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from common import Blocked, REPO

API = "https://api.github.com"


class GitHub:
    def __init__(self, repo, token, opener=None):
        if not REPO.fullmatch(repo or "") or not token:
            raise Blocked("GitHub repository or token missing")
        self.repo, self.token, self.opener = repo, token, opener or urlopen

    def call(self, method, path, payload=None):
        if not path.startswith("/") or ".." in path:
            raise Blocked("Invalid GitHub API path")
        req = Request(API + "/repos/" + self.repo + path, method=method,
                      data=json.dumps(payload).encode() if payload is not None else None,
                      headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                               "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json",
                               "User-Agent": "mos-agent"})
        try:
            with self.opener(req, timeout=20) as response:
                raw = response.read(2_000_001)
                return json.loads(raw) if raw else {}
        except HTTPError as error:
            if error.code == 404:
                return None
            raise Blocked("GitHub API %s %s -> HTTP %d" % (method, path.split("?")[0], error.code))
        except (URLError, TimeoutError, OSError, ValueError):
            raise Blocked("GitHub API unavailable")

    def branch_exists(self, branch):
        return self.call("GET", "/branches/" + quote(branch, safe="")) is not None

    def commit_status(self, sha, prefix):
        data = self.call("GET", "/commits/%s/status" % sha) or {}
        matched = [s for s in data.get("statuses") or [] if (s.get("context") or "").startswith(prefix)]
        return [{"context": s.get("context"), "state": s.get("state")} for s in matched]


def classify(statuses):
    if not statuses:
        return "PENDING"
    states = {s["state"] for s in statuses}
    if states & {"failure", "error"}:
        return "RED"
    if states == {"success"}:
        return "GREEN"
    return "PENDING"


def exact_commit_gate(gh, sha, prefix="Vercel", timeout=900, interval=15, clock=time.monotonic, sleep=time.sleep):
    if len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
        raise Blocked("Exact 40-character commit SHA required")
    end = clock() + timeout
    while True:
        statuses = gh.commit_status(sha, prefix)
        state = classify(statuses)
        if state != "PENDING":
            return {"state": state, "sha": sha, "statuses": statuses}
        if clock() >= end:
            return {"state": "TIMEOUT", "sha": sha, "statuses": statuses}
        sleep(interval)
