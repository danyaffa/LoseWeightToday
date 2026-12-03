---
name: mos-context
description: Add information to the current task (requirements, content, constraints, preferences) without restarting it. Natural language works too.
argument-hint: "<what MOS should know>"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Add Context

Read .claude/mos/policy/core-policy.md first and follow its Communication section.

1. Treat the text as an update to the current task, not a new task, unless it clearly changes or cancels the objective. Keep earlier requirements and approved decisions.
2. Say in one or two lines what you understood and how it changes the plan: nothing, a step added, a step dropped, or a decision now needed. If it conflicts with an earlier approved decision, ask which one wins instead of choosing silently.
3. If it changes the approved scope, cost, security or user experience, show the revised plan and wait for approval; otherwise continue the work.
4. If the project has `.mos/approved-brief.md`, propose the exact addition to it (it is changed only with approval).

End with the communication footer.
