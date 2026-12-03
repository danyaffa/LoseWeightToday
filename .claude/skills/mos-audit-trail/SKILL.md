---
name: mos-audit-trail
description: Verify that every administrative and sensitive action is logged with who, what, when and on which record, that logs cannot be edited by users, and that retention matches your rules.
argument-hint: "[app or admin area]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Audit Trail

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `security-review` and `firebase-audit`.

## 1. List the actions that must be logged (read-only)
Admin and owner actions, role changes, exports, deletions, refunds, payment changes, setting changes, sign-in events for privileged accounts, and any access to sensitive records such as health data. Confirm the list with the developer.

## 2. Check each one
- Is a log entry written, on the server, every time (including failures)?
- Does it record who (user id and role), what action, which record, when (server time) and from where (request id), without secrets or unnecessary personal data?
- Can ordinary users or admins edit or delete log entries? They should not; check the database rules.
- Is retention defined, and does something delete old entries on schedule?
- Can the owner actually read and search the log?

## 3. Prove it
In a test or emulator environment, perform each action and show the matching log entry. Try to edit a log entry as a non-privileged user and show it is denied. Mark each action PASS, FAIL or NOT TESTED.

## 4. Fix (only with approval)
Add missing logging through `fix`, with a test for each action.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
