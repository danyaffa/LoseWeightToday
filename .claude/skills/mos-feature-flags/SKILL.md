---
name: mos-feature-flags
description: Release risky changes safely with feature flags: turn features on for testers or a small share of users first, watch errors, and switch off instantly without a redeploy.
argument-hint: "[feature]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Feature Flags

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `release-manager`, `observability` and `incident-response`.

## 1. Choose the mechanism
Use what the project already has (for example Vercel flags or Edge Config, Firebase Remote Config, or a simple database setting). A new paid service is an approval checkpoint.

## 2. Add the flag (with approval)
- Wrap the new behaviour so the old behaviour stays the default.
- Evaluate on the server for anything security- or money-related.
- Name the flag clearly and record its owner and removal date.

## 3. Roll out
Start with internal testers, then a small percentage of users, watching errors and key metrics at each step (`observability`). Increase only when the numbers are healthy.

## 4. Switch off
Prove the off switch works in a preview: turning the flag off restores the old behaviour without a redeploy.

## 5. Clean up
Once fully on and stable, remove the flag and the old code (`code-simplifier`). Stale flags are tech debt.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
