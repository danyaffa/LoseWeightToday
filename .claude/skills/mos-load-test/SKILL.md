---
name: mos-load-test
description: Capacity check for the owner's own preview or staging environment: realistic gradual load with k6, autocannon or similar, response times, error rates and the first bottleneck; production only with explicit approval and never someone else's system.
argument-hint: "<owned preview or staging URL> [users]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Load Test

Read .claude/mos/policy/core-policy.md first and follow it.

A load test sends many requests. Only test systems the developer owns, in a preview or staging environment.

1. Confirm the target belongs to the developer and is not production. Production, a shared host, or any third-party API in the request path (payments, email, AI providers) needs explicit approval for that run, because it can cost money, trigger rate limits or break the provider's terms. Check the hosting plan's limits and published overage costs first; this is a money approval checkpoint when costs could apply.
2. Agree the scenario: the main journeys (for example home page, search, sign-in, checkout with test mode), expected peak users, a ramp (start low, increase in steps), a maximum duration and a stop condition (for example error rate above 5% or p95 above 3 s). Never test write endpoints against real data.
3. Use an available tool (`k6`, `autocannon`, `artillery`); installing one is an approval step. Keep the script in the repository so the test can be repeated.
4. Run it and report real numbers per step: requests per second, p50, p95 and p99 latency, error rate and status codes, and where the limit appeared (function timeouts, database quotas, cold starts, third-party limits). Use hosting logs or a connector to find the cause.
5. Recommend the smallest fixes (caching, indexes, pagination, fewer calls per request) and retest the same scenario after approved changes. Never present a lab result as a guarantee of real-traffic capacity.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
