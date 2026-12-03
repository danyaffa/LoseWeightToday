---
name: mos-database-migration
description: Plan, test and roll back database schema and data migrations: dry run on a copy, backup first, verify counts, and a tested way back; runs only when you call it.
argument-hint: "[the change to the data]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Database Migration

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `data-safety`. Changing stored data is always an approval checkpoint.

## 1. Plan (read-only)
1. Describe the change in one sentence and list every collection or table, index, rule and piece of code it touches.
2. Count the affected records with a read-only query.
3. Write the plan: backup, forward steps, how the app keeps working during the change (old and new code both able to read the data), verification, and the rollback steps.

## 2. Rehearse
1. Make sure a fresh backup exists and that it can be read (`data-safety`).
2. Run the migration against a copy: the Firebase emulator with exported data, a staging project, or a local database. Never rehearse on production.
3. Make the script safe to run twice, process in batches, log progress without personal data, and stop on the first error.
4. Verify on the copy: record counts before and after, sample records, rules and indexes still valid, and the app's tests pass.
5. Rehearse the rollback too.

## 3. Run (only with approval)
Show the rehearsal evidence and ask for approval naming the target environment. Run, verify the same counts and samples, and keep the backup. If anything differs, stop and roll back.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
