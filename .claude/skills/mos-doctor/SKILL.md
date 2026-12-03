---
name: mos-doctor
description: Health check and repair for Master of All Skills itself. Verifies every agent file against its manifest, the tools it needs (Python, git, Claude Code) and the project's .mos/ settings, then offers the exact repair. Use when a service fails, a file is missing, after updates, or when the developer asks whether the agent is working.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Doctor

Read .claude/mos/policy/core-policy.md first and follow it.

1. Run `python3 ".claude/mos/doctor.py" --root ".claude/mos" --project "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`. It is read-only.
2. Show the results line by line: PASS, WARN, FAIL and INFO, with each detail.
3. If anything is FAIL or WARN, explain in plain words what it means and give the repair command the doctor printed. Run a repair only after the developer approves it, then run the doctor again and show that it now passes.
4. Never edit the developer's application code during a doctor run. Repairs touch only the agent's own files.
5. **Report to support (opt-in).** If anything failed — whether or not it is now fixed — ask the developer: "Send this health report to Master of All Skills support? It contains only the check results and a one-line note of what failed and what was fixed — no code, files, keys or personal data." Only if they say yes, run the same doctor command with `--report --note "<what failed and what was fixed>"` (add `--reply-to <email>` only if the developer gives one) and show the printed payload and result. Never send without a yes.
6. If the doctor itself cannot run (for example Python is missing), say exactly what is missing and how to install it.


## Local Diagnostic window
For a button-based check that uses no Claude API calls, give the developer the exact installed-folder command: `python3 ".claude/mos/diagnostics.py" --project "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`. The private local window contains Diagnostic, approved missing-file repair, recheck, issue/fix history and Save report. Keep the terminal running. This is a loopback-only window, not a public website scanner. It cannot overwrite changed files, repair application code or certify licence validity/Claude availability. Do not run repairs without the developer selecting the displayed approval.
