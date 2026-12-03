---
name: mos-test-journeys
description: Test user journeys: forms, navigation, sign-in, permissions and data persistence on mobile (375px) and desktop, reporting only what was actually tested.
argument-hint: "[journeys or URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Test Journeys

Read .claude/mos/policy/core-policy.md first and follow it.

1. List the journeys and roles to test with the developer. Use a preview or test environment and test accounts; never real customer data.
2. Use a real browser tool when available (Playwright or a connected browser). Test at 375px and desktop width.
3. For each step record PASS, FAIL, BLOCKED or NOT RUN with evidence (screenshot path, response, console errors).
4. Report failures with reproduction steps. State clearly what could not be tested (for example email delivery or payments).

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
