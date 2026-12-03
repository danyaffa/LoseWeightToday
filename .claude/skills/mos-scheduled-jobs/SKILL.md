---
name: mos-scheduled-jobs
description: Check that scheduled jobs (cron jobs, scheduled functions, queues) actually run: schedule, last run, failures, overlaps, time zones, security of the trigger, and alerts when one stops.
argument-hint: "[project]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Scheduled Jobs

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `observability` and `api-security`.

## 1. Inventory (read-only)
Every scheduled job: where it is defined (for example `vercel.json` crons, Firebase scheduled functions, GitHub Actions schedules, external cron services), its schedule in UTC and in the business's time zone, and what it does.

## 2. Check each job
- It actually ran recently: check the provider's logs or the job's own records, and compare with the schedule. "Configured" is not "running".
- Failures and their errors over the last runs.
- The trigger is protected (for example a secret header that is compared safely), so strangers cannot run it.
- It is safe if two runs overlap or a run is repeated.
- Its time limit fits the work, and large work is processed in batches.
- Time-zone and daylight-saving surprises.
- Someone is alerted when it fails or stops running (`observability`).

## 3. Report and fix
Table: job, schedule, last successful run, status (RUNNING, FAILING, NOT RUNNING, UNKNOWN), risk and fix. Fixes go through `fix` with approval, then confirm the next scheduled run succeeded.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
