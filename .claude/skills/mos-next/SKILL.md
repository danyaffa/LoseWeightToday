---
name: mos-next
description: Explain the next authorised step, or continue with it when it is already approved; asks first when the next step needs a new approval.
argument-hint: "[explain]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Next Step

Read .claude/mos/policy/core-policy.md first and follow its Communication section.

1. Work out the next step from the current task, the approved plan (`.mos/approved-brief.md` if present) and the last report.
2. If the user asked only to explain it (`explain`), describe it, what it changes and how it will be checked, then wait.
3. If it is already authorised and reversible, say in one line what you are doing and continue it. If it needs an approval checkpoint from the core policy (data, deletions, security rules, paid services, public wording, production deployment), show the concrete plan and wait.
4. A previous stop request is cleared by this command: say so, and continue only the authorised work.

End with the communication footer.
