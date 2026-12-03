---
name: mos-status
description: Mission Control: a short, factual view of work in progress — tasks and lanes by stage, tests, deployment of the current commit, pending approvals, risks and the developer's next decision.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Status

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only.
1. Read `.mos/approved-brief.md`, `.mos/ledger.md`, `.mos/project-map.md` (if present), `git status`, `git log --oneline -10` and open branches.
2. Find the deployment status of the current commit with the hosting connector or CLI when available; otherwise say NOT CHECKED.
3. Show a board of tasks and lanes by stage (Planned / Building / Review / Verified / Deployed / Blocked), then the Mission Control block. List pending approval IDs and anything reported as NOT RUN or NOT VERIFIED.
4. In a running conversation, start with a plain-language answer: what MOS is doing now (the real state, also shown in the optional MOS status line), what is done, what is blocked and why, what remains, and whether a stop request is active. Never estimate percentages or times that were not measured.
5. Natural language works too ("where are we?", "status?"). Claude Code's own `/status` is a different, built-in command.

End with the communication footer and the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
