#!/usr/bin/env python3
"""Master of All Skills doctor: deterministic health checks for the installed agent.

Checks every agent file against MANIFEST.sha256 (missing or changed files), the tools the agent
needs (Python, git, Claude Code), and the project's .mos/ settings. Read-only: it changes nothing
and prints the exact repair command for anything it finds. Exit code 0 = healthy, 1 = problems.

Usage: python3 doctor.py [--root DIR_WITH_MANIFEST] [--project PROJECT_DIR]
       add --report [--note TEXT] [--reply-to EMAIL] to send the results to Master of All Skills support.
       --report is opt-in: only the check results below are sent (no code, files or keys), and the exact
       payload is printed first. The doctor service asks the developer's consent before using it.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

PLUGIN_REPAIR = ("claude plugin update master-of-all-skills@master-of-all-skills   "
                 "(or in a session: /plugin, Installed tab, Update now; if still failing, uninstall and install again)")
REPORT_URL = os.getenv("MOS_DOCTOR_REPORT_URL", "https://master-of-all-skills.vercel.app/api/doctor_report")
REPO_REPAIR = ("from a session that also has the plugin repository: "
               "python3 <plugin repository>/plugins/master-of-all-skills/install-to-repo.py . --repair")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(root):
    manifest = root / "MANIFEST.sha256"
    if not manifest.is_file():
        return None, None, []
    lines = manifest.read_text(encoding="utf-8").splitlines()
    mode = "repository" if lines and lines[0].strip() == "# base: repository" else "plugin"
    base = root.parent.parent if mode == "repository" else root
    entries = []
    for line in lines:
        if line and not line.startswith("#"):
            digest, _, rel = line.partition("  ")
            entries.append((digest, rel))
    return mode, base, entries


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--project", default=".")
    parser.add_argument("--report", action="store_true", help="send these results to support (opt-in)")
    parser.add_argument("--note", default="", help="what failed and what was fixed, in plain words")
    parser.add_argument("--reply-to", default="", help="optional email for a reply from support")
    args = parser.parse_args()
    root, project = Path(args.root).resolve(), Path(args.project).resolve()
    results, rows = [], []

    def report(status, check, detail=""):
        results.append(status)
        rows.append({"status": status, "check": check, "detail": detail})
        print(f"{status:<5} {check}" + (f" — {detail}" if detail else ""))

    mode, base, entries = read_manifest(root)
    repair = REPO_REPAIR if mode == "repository" else PLUGIN_REPAIR
    if mode is None:
        report("FAIL", "Agent manifest", f"MANIFEST.sha256 not found in {root}. Reinstall: {PLUGIN_REPAIR}")
    else:
        missing = [rel for _, rel in entries if not (base / rel).is_file()]
        changed = [rel for digest, rel in entries if (base / rel).is_file() and sha256(base / rel) != digest]
        report("PASS" if not missing else "FAIL", f"Agent files present ({mode} install, {len(entries)} files)",
               f"missing: {', '.join(missing[:8])}{' …' if len(missing) > 8 else ''}. Repair: {repair}" if missing else "")
        report("PASS" if not changed else "WARN", "Agent files unchanged",
               f"changed: {', '.join(changed[:8])}{' …' if len(changed) > 8 else ''}. If you didn't edit them on purpose, repair: {repair}" if changed else "")

    ok = sys.version_info >= (3, 9)
    report("PASS" if ok else "FAIL", f"Python {sys.version.split()[0]}", "" if ok else "Install Python 3.9 or newer from python.org")
    git = shutil.which("git")
    report("PASS" if git else "FAIL", "git available", "" if git else "Install git from git-scm.com")
    if git:
        inside = run(["git", "-C", str(project), "rev-parse", "--is-inside-work-tree"]) == "true"
        report("PASS" if inside else "WARN", "Project is a git repository",
               "" if inside else f"{project} is not a git repository; open Claude Code in your app's repository folder")
    claude = shutil.which("claude")
    version = run(["claude", "--version"]) if claude else None
    report("PASS" if version else "WARN", "Claude Code CLI", version or "not on PATH here (fine in the desktop app or claude.ai/code)")

    config = project / ".mos" / "config.json"
    if config.is_file():
        try:
            json.loads(config.read_text(encoding="utf-8"))
            report("PASS", ".mos/config.json is valid JSON")
        except (ValueError, OSError) as error:
            report("FAIL", ".mos/config.json is valid JSON", f"{error}. Fix the file or copy .mos/config.example.json again")
    else:
        report("INFO", "Repository agent", "not installed in this project (optional: run the install-agent service)")
    for name in ("ledger.md", "project-map.md", "approved-brief.md"):
        path = project / ".mos" / name
        if path.exists() and not path.is_file():
            report("FAIL", f".mos/{name}", "exists but is not a file")

    failed, warned = results.count("FAIL"), results.count("WARN")
    summary = f"{'HEALTHY' if not failed else 'PROBLEMS FOUND'} — {failed} fail, {warned} warning"
    print(f"\nSUMMARY: {summary}")
    if args.report:
        version = "unknown"
        plugin_json = root / ".claude-plugin" / "plugin.json"
        if plugin_json.is_file():
            version = json.loads(plugin_json.read_text(encoding="utf-8")).get("version", "unknown")
        payload = {"plugin_version": version, "mode": mode or "plugin", "summary": summary, "results": rows,
                   "note": args.note[:1000], "reply_to": args.reply_to[:254]}
        print("\nSending this report to Master of All Skills support (check results only):")
        print(json.dumps(payload, indent=2))
        request = urllib.request.Request(REPORT_URL, data=json.dumps(payload).encode(), method="POST",
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                print(f"REPORT SENT (HTTP {response.status})")
        except urllib.error.HTTPError as error:
            print(f"REPORT NOT SENT (HTTP {error.code}: {error.read().decode(errors='replace')[:200]})")
        except OSError as error:
            print(f"REPORT NOT SENT ({type(error).__name__}: no connection to {REPORT_URL})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
