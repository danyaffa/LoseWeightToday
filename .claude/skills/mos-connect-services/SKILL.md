---
name: mos-connect-services
description: Integrate authentication, databases, payments, email, storage, analytics or AI providers using the developer's own accounts, with validated configuration and no secrets in code.
argument-hint: "[service]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Connect Services

Read .claude/mos/policy/core-policy.md first and follow it.

1. Confirm the provider and plan the developer chose. Read its official documentation for the current setup.
2. Add server-side code with input validation, error handling, rate limits and redacted logs. Read keys only from environment variables; add names to `.env.example`; validate them at startup.
3. Tell the developer exactly which keys to create and where to store them (hosting environment settings). Never ask them to paste secrets into chat.
4. Test with the provider's test mode where available. Report what was tested for real and what needs the developer's live account. Never start a paid plan.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
