---
name: mos-visual-check
description: Visual verification for websites and apps: optional layout variants before building, screenshots at 375, 768 and 1280 px in key states, comparison with saved baselines, manual accessibility checks and a design-system inventory.
argument-hint: "[pages or URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Visual Check

Read .claude/mos/policy/core-policy.md first and follow it.

1. **Before building a new page (optional):** propose two or three layout directions in words or quick static mock-ups, and let the developer choose.
2. With a real browser tool (Playwright or a connected browser) on a local, preview or test environment, capture screenshots at 375, 768 and 1280 px for each key page in the states that apply: empty, loading, error, success and populated. Save them under `.mos/visual/<date>/`.
3. If `.mos/visual/baseline/` exists, compare page by page and report visible differences with the screenshots. When the project already uses Playwright, propose `toHaveScreenshot` tests for the most important pages.
4. Check by hand, not only with automated tools: colour contrast, keyboard navigation and focus order, form error messages, reduced-motion behaviour, text scaling and touch-target size at 375 px.
5. Keep `.mos/design-inventory.md`: colours, typography, spacing, buttons, components and approved patterns found in the code, and flag inconsistencies.
6. Never use real customer data. Report each check as PASS, FAIL, BLOCKED or NOT RUN with the screenshot path. Ask before replacing a baseline.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
