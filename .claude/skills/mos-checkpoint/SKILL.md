---
name: mos-checkpoint
description: Save a durable checkpoint of the current task: goal, decisions, approvals, files changed, verified results and next steps, so any later session or person can continue without guessing.
argument-hint: "[optional note]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Checkpoint

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on the compound engineering discipline and `handover`. Use it at milestones, before risky steps, and before ending a session.

## 1. Collect facts
- The goal and the approved scope.
- Decisions made and their reasons.
- Approvals given, with what they covered.
- Files changed (from git), commits and pushes.
- Checks run with their actual results.
- Deployment status of the latest commit.
- Open problems and anything NOT VERIFIED.
- The next step.

## 2. Write it
Update `.mos/checkpoint.md` (newest at the top), keeping the last ten checkpoints. Use plain words and exact facts, with no secrets, tokens or personal data. Reference commits and files rather than copying code.

## 3. Confirm
Show the checkpoint to the developer. Commit it with the work only if the project keeps `.mos/` files in git (ask once and remember the answer in the ledger).

`resume-work` reads this file first when work is interrupted.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
