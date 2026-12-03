---
name: mos-connectors
description: Recommend skills and connectors for this project from the detected stack and the developer's goals, with capabilities, costs and required permissions; then offer the full library.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Connectors

Read .claude/mos/policy/core-policy.md first and follow it.

1. Use the inspection results and goals. Recommend the minimum set that serves the goals.
2. For each recommendation give: why, what it can do, the permissions or scopes it needs, the plan and published cost from .claude/mos/connectors.json (with its source and review date; say "verify current price" if older than 7 days), and the official documentation link.
3. Prefer services the project already uses. Never suggest replacing a working one without a reason the developer accepts.
4. Offer the full library from .claude/mos/connectors.json as optional.
5. Connecting is done with the developer's own accounts, by the developer. Never ask for passwords, card details or keys in chat; point to the provider's sign-in or the environment's secret settings.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
