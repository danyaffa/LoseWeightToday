"""Audit trail: turn task results into the run summary and one tracking issue.

Reads only the JSON written by the tasks; all text is escaped before display.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import sys

from common import Blocked, host_repo
from github import GitHub

TITLE = "MOS agent: status and proposals"
RED_MARK, GREEN_MARK = "<!-- mos-recovery:red -->", "<!-- mos-recovery:green -->"
ALERTS = {
    "RED_DETECTED": "\U0001F534 **ALERT: production deployment is RED** on commit `%s`.",
    "FIX_PROPOSED": "\U0001F7E0 **Fix proposed** for RED commit `%s`: draft PR below. Production stays RED until it is merged.",
    "STOPPED_AFTER_2_ATTEMPTS": "\u26D4 **Recovery stopped after 2 attempts** for RED commit `%s`. A person must take over.",
    "RECOVERED_GREEN": "\U0001F7E2 **Recovered: production deployment is GREEN again** on commit `%s`.",
}


def esc(v, limit=200):
    return str(v).replace("|", "\\|").replace("\n", " ").replace("@", "@\u200b").replace("<", "&lt;")[:limit]


def render(results, run_url):
    lines = ["## MOS agent run", "", "Run: " + run_url, ""]
    for name, r in sorted(results.items()):
        lines.append("### " + esc(name))
        if r.get("alert") in ALERTS:
            lines.append(ALERTS[r["alert"]] % esc(r.get("commit", ""), 40))
        if r.get("diagnosis"):
            d = r["diagnosis"]
            lines.append("- Cause: **%s** (%s). Evidence (redacted): `%s`" % (esc(d.get("cause")),
                         "code fix possible" if d.get("fixable_by_code") else "needs the owner", esc(d.get("evidence", ""), 240)))
        if r.get("next"):
            lines.append("- Next: " + esc(r["next"], 300))
        if r.get("attempts"):
            lines.append("- Recovery attempts used: %d of 2" % len(r["attempts"]))
            for a in r["attempts"]:
                if isinstance(a, dict):
                    lines.append("  - Attempt %s: %s, branch `%s` %s" % (esc(a.get("attempt")), esc(a.get("status")),
                                 esc(a.get("branch", ""), 80), esc(a.get("pr_url", ""), 120)))
        if r.get("status") and r.get("status") not in ("PR_CREATED",):
            lines.append("- Status: **%s** %s" % (esc(r["status"]), esc(r.get("reason", ""))))
        if "checks" in r:
            for c in r["checks"].get("results", []):
                lines.append("- Check `%s`: %s %s" % (esc(c["check"], 80), c["result"], esc(c.get("reason", ""))))
        if "deployment" in r:
            lines.append("- Deployment (exact commit `%s`): %s" % (esc(r.get("commit", ""), 40), esc(r["deployment"].get("state"))))
        for p in r.get("problems", []):
            lines.append("- Problem: " + esc(p))
        if r.get("pr_url"):
            lines.append("- Draft PR: " + esc(r["pr_url"]) + " (commit `%s`)" % esc(r.get("commit", ""), 40))
        if r.get("proposals") is not None:
            lines.append("- Proposals (approval required, nothing applied): %d" % len(r["proposals"]))
            lines.append("")
            lines.append("| Type | Package | Detail | Risk |")
            lines.append("|---|---|---|---|")
            for p in r["proposals"][:60]:
                detail = p.get("severity") or ("%s -> %s" % (p.get("current", ""), p.get("latest", "")))
                lines.append("| %s | %s | %s | %s |" % (esc(p["type"], 30), esc(p.get("package", ""), 60),
                                                       esc(detail, 60), esc(p.get("risk", ""), 4)))
        lines.append("")
    lines.append("Emergency stop: set repository variable `MOS_ENABLED` to `no`. Recovery: `.mos/RECOVERY.md`.")
    return "\n".join(lines) + "\n"


def recovery_marker(results):
    """'red' while production is RED, 'green' when a recover run found it GREEN, else None."""
    rec = results.get("recover")
    if not isinstance(rec, dict):
        return None
    if rec.get("status") == "NOT_RED":
        return "green" if rec.get("deployment_state") == "GREEN" else "quiet"
    return "red" if rec.get("alert") else None


def last_marker(gh, number):
    """Latest recovery marker written by the bot (comments by others are ignored, so they cannot fake it)."""
    comments = gh.call("GET", "/issues/comments?sort=created&direction=desc&per_page=100") or []
    for c in comments:
        if not str(c.get("issue_url") or "").endswith("/issues/%d" % number):
            continue
        if (c.get("user") or {}).get("login") != "github-actions[bot]":
            continue
        body = c.get("body") or ""
        if GREEN_MARK in body:
            return "green"
        if RED_MARK in body:
            return "red"
    return None


def main():
    out = Path(os.environ.get("MOS_OUT", "mos-out"))
    results = {}
    for f in sorted(out.glob("**/*.json")):
        try:
            results[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    run_url = "%s/%s/actions/runs/%s" % (os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
                                         os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_RUN_ID", ""))
    recovering = recovery_marker(results)
    text = render(results, run_url)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text)
    try:
        gh = GitHub(host_repo(), os.environ.get("GITHUB_TOKEN", ""))
        issues = gh.call("GET", "/issues?state=open&creator=github-actions%5Bbot%5D&per_page=50") or []
        mine = [i for i in issues if i.get("title") == TITLE and not i.get("pull_request")]
        if recovering == "green":
            # Production is GREEN. Announce recovery only if the last recovery marker on the issue was RED.
            if not mine or last_marker(gh, mine[0]["number"]) != "red":
                return 0
            rec = results["recover"]
            rec["alert"] = "RECOVERED_GREEN"
            text = render(results, run_url) + GREEN_MARK + "\n"
        elif recovering == "quiet" and len(results) == 1:
            return 0
        elif recovering == "red":
            text += RED_MARK + "\n"
        if mine:
            gh.call("POST", "/issues/%d/comments" % mine[0]["number"], {"body": text})
        else:
            gh.call("POST", "/issues", {"title": TITLE, "body": text})
    except Blocked as error:
        print("Tracking issue not updated: " + str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
