---
name: mos-data-safety
description: Backups, restore drills and safe database changes: check backup coverage and retention, test a restore into a separate environment, and plan schema or data migrations with a dry run, rollback and independent review.
argument-hint: "[backups | restore-test | migration <description>]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Data Safety

Read .claude/mos/policy/core-policy.md first and follow it.

Never run a destructive command, restore over existing data or migrate production data without an approval ID for that exact step.

## Backups (read-only)
1. Identify every data store from the code and `.mos/project-map.md`: database (Firestore, Postgres, Supabase, MongoDB and so on), file storage, auth users, and configuration that lives only in a dashboard.
2. For each one record: backup method (provider point-in-time recovery, scheduled export, none), frequency, retention, where copies live, who can delete them, and whether a restore was ever tested. Use read-only CLI or console views; if access is missing, report NOT VERIFIED and the exact page the developer should check.
3. Recommend the smallest fix for each gap with its published cost (an approval checkpoint when it costs money).

## Restore drill (approval)
4. Restore the latest backup into a separate, clearly named test project or database, never into production. Compare record counts and sample records with fake-data checks; report how long it took and anything missing.

## Migrations (approval and independent review)
5. Write the plan: current and target model, the migration script, idempotency (safe to run twice), batch size, a dry run that reports what would change without writing, the backup taken immediately before, and the rollback.
6. Prefer expand-and-contract: add the new shape, write both, backfill, switch reads, then remove the old shape in a later release.
7. Have a separate reviewer check the script against the plan (core policy). Run the dry run on test data, then on a production read-only count, and present both before asking to run it for real.
8. After running it, verify counts and sample records, keep the backup until the developer confirms, and record everything in the ledger.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
