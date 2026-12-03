---
name: mos-disaster-recovery
description: Run a controlled recovery drill: restore a backup into a separate environment, rebuild the app from scratch, time it, and write the recovery runbook; never touches production data.
argument-hint: "[what to rehearse: database, hosting, accounts]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Disaster Recovery Drill

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `data-safety` (backups) and `observability` (runbook). A drill never restores into production.

## 1. Define what recovery means (read-only)
Agree two numbers with the developer: how much data they could afford to lose (recovery point) and how long the app may be down (recovery time). List what must come back: database, file storage, sign-in users, environment variables, domains and DNS, scheduled jobs, payment webhooks and email.

## 2. Drill (only with approval)
1. Pick the most recent backup and restore it into a separate project, database or environment.
2. Deploy the app from the repository to a preview pointing at the restored copy, using a fresh set of environment variables.
3. Check it works: sign-in, key pages, record counts against production totals, and files.
4. Time each step and note every manual step, missing secret or undocumented setting.

## 3. Runbook
Write `.mos/recovery-runbook.md`: who to call, the accounts needed (names only, never passwords), the steps in order with the measured times, and how to switch the domain back. Compare the measured time and data loss with the targets and list the gaps to close.

Remove the drill environment afterwards, with approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
