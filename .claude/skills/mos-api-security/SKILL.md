---
name: mos-api-security
description: Test API routes for authentication, ownership checks, rate limits, input validation, safe errors and abuse protection, using test accounts against a local or preview deployment.
argument-hint: "[route, folder or 'all API routes']"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# API Security

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `api-check` (inventory and contracts) and `security-review`. Test only your own local, preview or staging deployment; production only with approval.

## 1. Inventory
Every route and server action with its method, who may call it, what input it takes and what it returns. Reuse the `api-check` inventory when one exists.

## 2. Check each route
- Authentication on the server for every non-public route.
- Ownership: the record belongs to the caller or their tenant (change an id and try).
- Input validation with a schema on the server; reject unknown fields, oversized bodies and wrong types.
- Rate limits on sign-in, sign-up, password reset, email-sending, AI and payment routes.
- Safe errors: no stack traces, internal ids, queries or secrets in responses.
- Methods: unsafe methods refuse GET, and cross-site requests are blocked where cookies are used.
- Abuse: request floods, very large inputs, repeated expensive calls, and file uploads (type and size).

## 3. Test
Send real requests with test accounts and record status and response for each case. Keep load gentle and stop at the first sign of harm to the service. Mark PASS, FAIL or NOT TESTED.

## 4. Report and fix
Ranked findings with the exact request, response and fix. Changes go through `fix` with approval, and each new test joins the project's suite.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
