---
name: mos-env-config-audit
description: Check environment variables across local, preview and production: missing or mismatched values, secrets exposed to the browser, wrong scopes, unused names and an up-to-date .env.example; values are never printed.
argument-hint: "[project]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Environment Configuration Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `secret-scanner` and `deployment-check`. Never print a value; show names, scopes and whether a value is set.

## 1. Expected names
Collect every variable the code reads (server and browser), the names in `.env.example`, and any start-up validation.

## 2. Actual names
Read the hosting provider's variable names and scopes (for example Vercel production, preview and development) through a connected account or the developer's export of names only, and the local `.env` names.

## 3. Compare
- Required by the code but missing in an environment (the most common cause of "works locally, broken live").
- Set but never used.
- Secrets behind a browser prefix such as `NEXT_PUBLIC_`.
- Production pointing at test services, or the reverse (for example sandbox payment keys in production).
- Values that look malformed (for example a client id that is not a client id), checked by format only.
- `.env.example` out of date, and no start-up validation.

## 4. Fix (only with approval)
Update `.env.example` and add start-up validation through `fix`. The developer changes the hosting values; redeploy and confirm with `deployment-check`.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
