---
name: mos-authentication-test
description: Test every sign-in path end to end: email and password, Google and other providers, passkeys, two-factor codes, email verification, password reset, sessions, sign-out and lockout.
argument-hint: "[app]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Authentication Test

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `test-journeys`, `api-security` and `email-delivery-test`. Use test accounts in a preview, staging or emulator environment.

## 1. Map sign-in (read-only)
Which methods exist, where each is handled on the server, what happens after sign-in (redirects, onboarding), and how sessions are stored and expire.

## 2. Test each path
- Sign-up, including a duplicate email and weak passwords.
- Email verification: the link works once, expires, and unverified users are limited as intended.
- Sign-in with the right and wrong password; the error must not reveal whether the account exists.
- Google or other providers, including a cancelled pop-up and pop-up blockers on phones.
- Passkeys and two-factor codes: set-up, sign-in, wrong code, lost device and recovery codes.
- Password reset: request, link expiry, single use, and sign-out of other sessions afterwards.
- Sessions: refresh, expiry, sign-out on every device, and access after a role is removed.
- Rate limits and lockout on repeated failures.
- Phone sizes and in-app browsers where Google sign-in often fails.

## 3. Report and fix
Each path PASS, FAIL or NOT TESTED with evidence (screenshot or response). Fixes go through `fix` with approval; add the cases to `e2e-generator` tests.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
