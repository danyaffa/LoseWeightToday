"""Inspect the host app: run its checks in the agent workflow and read the exact
deployment status of the current commit. Read-only; writes mos-out/inspect.json."""
from __future__ import annotations
import os
import sys

from checks import run_checks
from common import Blocked, host_repo, load_config, run, write_result
from github import GitHub, classify


def main():
    try:
        config = load_config()
        repo = host_repo()
        sha = run(["git", "rev-parse", "HEAD"], capture=True).strip()
        checks = run_checks(config)
        prefix = config.get("deployment", {}).get("status_context_prefix", "Vercel")
        try:
            statuses = GitHub(repo, os.environ.get("GITHUB_TOKEN", "")).commit_status(sha, prefix)
            deployment = {"state": classify(statuses), "statuses": statuses}
        except Blocked as error:
            deployment = {"state": "NOT_VERIFIED", "reason": str(error)}
        problems = [r["check"] + ": " + r.get("reason", "") for r in checks["results"] if r["result"] == "FAIL"]
        if deployment["state"] == "RED":
            problems.append("Deployment for this exact commit is RED")
        write_result("inspect", {"task": "inspect", "repository": repo, "commit": sha,
                                 "checks": checks, "deployment": deployment, "problems": problems})
        return 0
    except Blocked as error:
        write_result("inspect", {"task": "inspect", "status": "BLOCKED", "reason": str(error)})
        return 1


if __name__ == "__main__":
    sys.exit(main())
