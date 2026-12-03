---
name: mos-role-permission-test
description: Test every role (for example owner, admin, staff, customer or doctor and patient) against every protected action, including privilege escalation and cross-tenant access, with real allow and deny tests.
argument-hint: "[roles and app, or 'all roles']"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Role and Permission Test

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `security-review`, `api-check` and `firebase-audit`. Roles come from the project, never assumed.

## 1. Build the permission matrix (read-only)
1. Find the roles in the code, database and rules (for example Owner, Admin, Doctor, Patient, Guest) and how a user gets each role.
2. List the protected actions: pages, API routes, server actions, database paths, admin tools, exports and payments.
3. Write the expected matrix: role × action → allowed or denied, and whether the action is limited to the user's own records or tenant. Ask the developer to confirm any cell that is unclear; do not guess.

## 2. Test it
1. Use test accounts or emulator users for each role. Never use real customer accounts or production data without approval.
2. For each cell, call the real route, page or rule and record the result. Test from the server side; hiding a button is not access control.
3. Escalation cases: a user changing their own role field, reading another user's record by changing an id, calling an admin route directly, reusing an old session after a role is removed, and cross-tenant reads.
4. Record each test as PASS (matches the matrix), FAIL (access where there should be none, or the reverse) or NOT TESTED.

## 3. Report and fix
Matrix with results, every FAIL first with the exact request and response, and the smallest fix. Code and rules changes go through `fix` with approval; add each test to the project's suite so it keeps running.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
