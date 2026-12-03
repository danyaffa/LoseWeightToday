---
name: mos-observability
description: Production visibility: error tracking, uptime checks, structured redacted logs, alerts and an incident runbook, using the developer's own monitoring accounts; read-only assessment first, setup only with approval.
argument-hint: "[app or URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Observability

Read .claude/mos/policy/core-policy.md first and follow it.

## Assess (read-only)
1. Find what already exists: error-tracking SDKs (for example Sentry, Bugsnag, Rollbar, Datadog), hosting logs and analytics (Vercel runtime logs, Firebase/Google Cloud logging), uptime monitors, health endpoints, alert routes and any runbook. Use a connected Vercel, Datadog or similar connector for real data when one is visible.
2. Check logging quality in API routes and server code: errors logged with context, request IDs, no secrets, tokens, passwords or personal data in logs, no silent `catch {}`.
3. Report gaps as a table: signal (errors, uptime, latency, logs, alerts, backups), current state, evidence, risk.

## Set up (only with approval)
4. Prefer the project's existing provider. Recommend one free or low-cost option for each missing signal with its published price; the developer creates the account and keys (core policy: no purchases, no secrets in chat). A new service is an approval checkpoint.
5. Add the SDK with environment-based configuration (`.env.example` names only), source-map upload only when the developer approves, sampling that respects the plan's limits, and personal-data scrubbing on.
6. Add or check a lightweight health endpoint that reveals no internals. Configure uptime checks on public URLs only.
7. Write `.mos/runbook.md`: where to look first, how to roll back (the hosting provider's previous deployment), who is alerted, and how to hand an incident to the `fix` service.
8. Verify with a real test event in a preview or test environment and show it arrived. If it could not be sent, report NOT VERIFIED.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
