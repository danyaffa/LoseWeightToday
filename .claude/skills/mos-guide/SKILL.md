---
name: mos-guide
description: Explain the current step in plain language and help the user decide: requirements, content, acceptance criteria or next steps, with a recommendation.
argument-hint: "[what you need help with]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Guide

Read .claude/mos/policy/core-policy.md first and follow its Communication section.

Read-only: guidance never changes files or settings.
1. Explain where the task is now and why this step matters, in a few plain sentences.
2. If a decision is open, give 2-3 options with the consequence of each (effort, cost, risk, what the user will see) and recommend one. Ask only the questions that change the result.
3. Offer concrete help with requirements, page content or acceptance criteria when that is the blocker; mark any example text as a draft for the user to confirm, never as facts.

End with the communication footer (state: Awaiting input when a decision is needed).
