---
name: mos-accessibility-remediation
description: Fix accessibility issues found by `a11y`: labels, contrast, keyboard use, focus, headings and screen-reader text, one approved change at a time, then retest; runs only when you call it.
argument-hint: "[a11y report or page]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Accessibility Remediation

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `a11y` (finds the issues) and `visual-check`. Keep the design and layout; change them only with approval.

## 1. Start from evidence
Use a current `a11y` report, or run it first. Group issues by cause (for example one button component used on 30 pages).

## 2. Plan
For each group: the issue, the WCAG 2.2 criterion, the file to change, and the smallest fix. Prefer fixing shared components once. Order by impact: blockers for keyboard and screen-reader users first.

## 3. Fix (with approval)
Typical fixes:
- labels and accessible names;
- alt text that says what an image is for;
- contrast changes within the brand colours;
- visible focus and a logical tab order;
- headings in order;
- error messages linked to fields;
- dialogs that trap and return focus;
- respecting reduced-motion settings.

Follow the project's normal gates: small commits and the deployment check.

## 4. Retest
Run `a11y` again and show before and after, and check the main journeys with the keyboard only. Automated tools find about a third of issues: say so, and list what needs a human screen-reader check.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
