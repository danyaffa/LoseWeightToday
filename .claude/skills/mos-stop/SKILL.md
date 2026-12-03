---
name: mos-stop
description: Safe stop: start no new actions, keep completed work, report what is still running and how to resume. Works without a licence check.
---

# Stop

This is a safe stop, not an undo. Read .claude/mos/policy/core-policy.md for the end-of-task report format.

1. Start no new actions. The MOS session hook blocks new tool use (except reading) from the moment the stop request arrives until the user says continue or gives a new instruction. Esc in Claude Code is the host's immediate interrupt; this request takes effect at the next action and cannot interrupt a tool that is already running.
2. Do not undo, revert, delete or roll back anything. Completed changes stay as they are.
3. Report, from facts you already have (reading files is allowed):
   - Outcome: Stopped.
   - Done: what was completed before the stop (files changed, commits, pushes, deployments).
   - Still running: background commands, builds or deployments started earlier, and how to check or cancel them.
   - Unverified: work that was in progress and is not checked.
   - Next: how to resume (say "continue" or `next`) or what to undo if the user wants that (only on request).

End with the footer `MOS: Stopped · waiting for you` and `You can: add context · ask a question · change direction · request the next step · stop`.
