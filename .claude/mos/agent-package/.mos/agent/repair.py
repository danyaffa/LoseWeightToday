"""Bounded repair of the host app. Never merges, never pushes the default branch.

Order matters: isolation is proven before any push (a pushed branch is built and
served as a Preview deployment), and checks run here because host CI is not
triggered by GITHUB_TOKEN pushes or PRs.
"""
from __future__ import annotations
import os
from pathlib import Path
import sys
import tempfile

import isolation
from checks import run_checks
from common import NO_HOOKS, ROOT, Blocked, assert_no_sensitive_env, changed_paths, host_repo, load_config, run, write_result
from github import GitHub, exact_commit_gate
from learning import create_candidate, lesson_context

CLAUDE_TOOLS = ["--allowedTools", "Read,Edit,Write,Glob,Grep", "--disallowedTools", "Bash,WebFetch,WebSearch",
                "--setting-sources", "user", "--strict-mcp-config", "--permission-mode", "acceptEdits"]


def failing_evidence(checks):
    """Detect stage: turn the first failing configured check into sanitised, bounded evidence for Claude.

    Returns "" when every check passed (the generic instruction then still covers defects tests cannot see).
    Output is redacted (secret shapes and this runner's sensitive values) after the redaction self-test, and
    wrapped as untrusted data so text inside it can never act as instructions.
    """
    failed = [r for r in (checks or {}).get("results", []) if r.get("result") == "FAIL"]
    if not failed:
        return ""
    import vercel_logs
    vercel_logs.verify_redaction()
    first = failed[0]
    text = "Failing check: %s\n%s\n%s" % (first.get("check", ""), first.get("reason", ""),
                                          str(first.get("output_tail", ""))[-3000:])
    return (" The repository's own checks fail BEFORE any change. Diagnose the root cause from this evidence, "
            "fix the application code (never weaken, skip or delete the test) and leave unrelated code alone:\n"
            + vercel_logs.untrusted_block(text, "CHECK_OUTPUT", "the repository's test/build output"))


def prompt_for(config, approved, evidence=""):
    goal = config.get("repair", {}).get("instructions") or "Fix one clear, evidenced defect."
    if config.get("_development"):
        return (goal + " Implement only this explicitly approved brief within these paths: " + ", ".join(approved)
                + ". Preserve other functionality and design. Do not run commands, browse, add dependencies, change protected files or approve your own work. If the scope cannot be met, change nothing. Never claim tests ran.")
    return (goal + " Make the smallest change that fixes it. Preserve existing functions, layout, navigation, "
            "design, text meaning, user accounts and data. You may ONLY edit these paths: " + ", ".join(approved)
            + ". Any other change aborts the task. Do not run commands, browse, or add dependencies. "
            "If there is no clear defect, change nothing. Never claim tests were run." + evidence
            + lesson_context(ROOT, approved))


def default_branch_state(gh, prefix):
    """GREEN, RED, PENDING or UNKNOWN for the latest commit on the default branch (never raises)."""
    try:
        default = (gh.call("GET", "") or {}).get("default_branch")
        head = (gh.call("GET", "/commits/" + default) or {}).get("sha") if default else None
        if not head:
            return "UNKNOWN", default, None
        from github import classify
        return classify(gh.commit_status(head, prefix)), default, head
    except Blocked:
        return "UNKNOWN", None, None


def isolation_verdict(gh, repo, config, sha):
    prefix = config.get("deployment", {}).get("status_context_prefix", "Vercel")
    rules = config.get("preview_isolation", {})
    if not rules.get("required"):
        return {"verdict": "NOT_REQUIRED"}
    raw = (gh.call("GET", "/commits/%s/status" % sha) or {}).get("statuses") or []
    iso = isolation.decide(repo, rules, [s for s in raw if (s.get("context") or "").startswith(prefix)])
    if iso.get("verdict") != "ISOLATED":
        raise Blocked("Preview isolation not proven (%s: %s); no branch will be pushed"
                      % (iso.get("verdict"), iso.get("reason", "")))
    return iso


def attempt(config, gh, repo, token, approved, start, branch, prompt, commit_message, pr_title, pr_intro, iso, task):
    """One bounded change: edit within approved paths -> checks -> push -> exact-commit gate -> draft PR.

    Returns (exit_code, result). Shared by repair, build and recover so every path has the same gates.
    """
    run(["git", "switch", "-c", branch, start])
    ai_env = {k: os.environ[k] for k in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY") if os.environ.get(k)}
    if not ai_env:
        raise Blocked("No Claude connection: set CLAUDE_CODE_OAUTH_TOKEN or ANTHROPIC_API_KEY (see .mos/README.md)")
    run(["claude", "-p", prompt, *CLAUDE_TOOLS], extra_env=ai_env, timeout=1200)
    paths = changed_paths(config, approved)
    if not paths:
        return 0, {"status": "NO_CHANGE", "isolation": iso, "branch": branch}
    checks = run_checks(config)
    if not checks["passed"]:
        run(["git", "reset", "--hard", "-q"])
        run(["git", "clean", "-fdq"])
        return 1, {"status": "BLOCKED_CHECKS", "checks": checks, "files": paths, "branch": branch}
    paths = changed_paths(config, approved)  # checks must not have produced extra changes

    run(["git", "add", "--", *paths])
    run(["git", *NO_HOOKS, "-c", "user.name=mos-agent[bot]", "-c", "user.email=mos-agent@users.noreply.github.com",
         "commit", "-m", commit_message + "\n\nFiles: " + ", ".join(paths)])
    sha = run(["git", "rev-parse", "HEAD"], capture=True).strip()
    with tempfile.TemporaryDirectory() as tmp:
        askpass = Path(tmp) / "askpass.sh"
        askpass.write_text('#!/bin/sh\ncase "$1" in *Username*) printf x-access-token;; *) printf %s "$MOS_PUSH_TOKEN";; esac\n')
        askpass.chmod(0o700)
        run(["git", *NO_HOOKS, "push", "https://github.com/%s.git" % repo, "HEAD:refs/heads/" + branch],
            extra_env={"GIT_ASKPASS": str(askpass), "MOS_PUSH_TOKEN": token})

    dep = config.get("deployment", {})
    gate = exact_commit_gate(gh, sha, dep.get("status_context_prefix", "Vercel"), int(dep.get("timeout_seconds", 900)))
    if gate["state"] != "GREEN":
        return 1, {"status": "STOPPED_DEPLOYMENT_" + gate["state"], "commit": sha, "branch": branch,
                   "gate": gate, "checks": checks, "files": paths,
                   "next": "No PR opened. Investigate; feature work stops until GREEN."}
    body = (pr_intro + " **Draft: human review and merge required.**\n\n"
            "- Files: %s\n- Checks run in agent workflow: %s\n- Exact-commit deployment `%s`: GREEN\n"
            "- Preview isolation: %s\n- End-to-end behaviour: NOT VERIFIED\n\n"
            "Recovery: see `.mos/RECOVERY.md`." % (", ".join(paths),
            ", ".join(r["check"] + " " + r["result"] for r in checks["results"]), sha, iso.get("verdict")))
    default = (gh.call("GET", "") or {}).get("default_branch") or "main"
    pr = gh.call("POST", "/pulls", {"title": pr_title, "head": branch, "base": default, "draft": True, "body": body})
    return 0, {"status": "PR_CREATED", "commit": sha, "branch": branch, "files": paths,
               "checks": checks, "gate": gate, "isolation": iso, "pr_url": (pr or {}).get("html_url")}


def main(task="repair"):
    gh = None
    try:
        config = load_config()
        if task == "build":
            from development import configure
            config = configure(config)
        repo = host_repo()
        repair_cfg = config.get("repair", {})
        if not repair_cfg.get("enabled"):
            raise Blocked("Repair is disabled in .mos/config.json")
        approved = [p for p in repair_cfg.get("approved_paths", []) if isinstance(p, str) and p]
        if not approved:
            raise Blocked("No approved paths: repair refused")
        assert_no_sensitive_env(config)

        token = os.environ.get("GITHUB_TOKEN", "")
        gh = GitHub(repo, token)
        prefix = config.get("deployment", {}).get("status_context_prefix", "Vercel")
        state, _default, head = default_branch_state(gh, prefix)
        if state == "RED":
            raise Blocked("Default branch deployment is RED (%s): run the recover task first; no feature work or "
                          "ordinary repair during an outage" % (head or "")[:10])
        base = run(["git", "rev-parse", "HEAD"], capture=True).strip()
        iso = isolation_verdict(gh, repo, config, base)
        branch = "agent/mos-" + task + "-" + base[:10]
        if gh.branch_exists(branch):
            write_result(task, {"status": "ALREADY_PROPOSED", "branch": branch})
            return 0
        evidence = ""
        baseline = None
        if task == "repair":
            # Detect before repair: Claude sees the actual failure instead of repairing blind.
            baseline = run_checks(config)
            evidence = failing_evidence(baseline)
        code, result = attempt(config, gh, repo, token, approved, base, branch, prompt_for(config, approved, evidence),
                               "feat: approved MOS agent build" if task == "build" else "fix: bounded MOS agent repair",
                               "MOS agent: approved build" if task == "build" else "MOS agent: bounded repair",
                               "Approved MOS agent feature build." if task == "build" else "Bounded MOS agent repair.",
                               iso, task)
        if baseline is not None:
            result["baseline_checks"] = baseline
        if task == "repair" and result.get("status") == "PR_CREATED":
            try:
                candidate = create_candidate(result, os.environ.get("MOS_OUT", "mos-out"))
                result["learning_candidate"] = str(candidate) if candidate else "NOT_CREATED"
            except OSError:
                result["learning_candidate"] = "NOT_CREATED"
        write_result(task, result)
        return code
    except Blocked as error:
        write_result(task, {"status": "BLOCKED", "reason": str(error)})
        return 1


if __name__ == "__main__":
    sys.exit(main())
