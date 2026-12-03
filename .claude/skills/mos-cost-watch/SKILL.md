---
name: mos-cost-watch
description: Hosting and service cost review: current usage against plan limits for Vercel, Firebase, databases, email and AI providers, the code patterns that drive cost, and spend alerts; read-only, changes only with approval.
argument-hint: "[provider]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Cost Watch

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only. Never change a plan, add a payment method or buy anything.

1. List every paid or metered service from the code, environment variable names and connected tools: hosting, functions, database reads and writes, storage and bandwidth, email, maps, AI model calls, analytics.
2. Get real usage where access exists (a Vercel or other connector, provider CLI, billing exports the developer shares). Otherwise report NOT VERIFIED and the exact billing page to check. Quote published prices with the date and source URL; never guess a bill.
3. Find cost drivers in the code: database reads inside loops or on every render, missing caching, unbounded queries, image optimisation of huge originals, polling instead of events, AI calls without limits or caching, functions that run long or too often, preview deployments for every branch.
4. Report a table: service, plan, usage versus limit, trend if known, driver, and the saving each fix could make (marked estimate). Recommend budget alerts in each provider's own console, and usage caps for AI keys.
5. Code fixes go through `build` with approval. Plan changes are the developer's decision in the provider's own dashboard.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
