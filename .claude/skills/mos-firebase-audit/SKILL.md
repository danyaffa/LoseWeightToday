---
name: mos-firebase-audit
description: Audit Firebase Auth, Firestore rules, Storage rules and tenant isolation: who can read and write what, proven with the Firebase emulator; fixes only with approval.
argument-hint: "[project folder or Firebase project id]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Firebase Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `security-review` (code) and `data-safety` (backups). This service goes deep on Firebase itself.

## 1. Inventory (read-only)
1. Find `firebase.json`, `.firebaserc`, `firestore.rules`, `storage.rules`, `firestore.indexes.json`, client and admin SDK set-up, and every collection and storage path the code reads or writes.
2. List the sign-in methods in use (email and password, Google, phone, passkeys) and whether email verification and multi-factor are enforced on the server, not only in the page.
3. Map the tenants (organisations, clinics, practices) and how a document records its owner or tenant.

## 2. Rules review
For each collection and storage path, write who may read, create, update and delete it, then check:
- no `allow read, write: if true` and no rule that only checks `request.auth != null` for private data;
- ownership and tenant checks on every read and write, including list queries;
- update rules that stop users changing their own role, tenant or owner fields;
- field validation (types, sizes, allowed keys) on create and update;
- admin-only data (audit logs, payments, roles) writable only by the Admin SDK on the server;
- Storage paths tied to the owner, with file type and size limits.

## 3. Prove it with the emulator
Write rules tests with the Firebase emulator and `@firebase/rules-unit-testing` (use the project's existing test set-up when there is one). Cover at least: a stranger, a signed-in user from another tenant, the owner, and each role. Each test states the expected allow or deny. A rule is SAFE only when a deny test passed; otherwise NOT VERIFIED.

## 4. Report and fix
Table: path, current rule, risk, evidence (test name and result), fix. Changing rules is an approval checkpoint: show the exact diff, run the emulator tests again, and remember that rules changed in a file are not rules deployed. Deploy only with approval, then run one denied-read check against the deployed rules.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
