---
name: mos-security-review
description: Review access controls, tenant isolation, secrets handling, input validation and dependencies; flag issues that need specialist review.
argument-hint: "[area]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Security Review

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only unless the developer approves fixes.
1. Check every API route and server action: authentication, role and ownership checks on the server, validation, rate limiting, error handling.
2. Check data rules (database security rules, row-level policies) for tenant isolation.
3. Search for committed secrets and unsafe logging. Check dependency advisories with the package manager's audit.
4. Report findings by severity with file and line, the attack it allows and the fix. Say which items need a specialist (penetration test, legal or compliance).

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
