---
name: mos-e2e-generator
description: Generate Playwright end-to-end tests for the app's real journeys (sign-up, sign-in, checkout, forms, admin), run them on desktop and phone sizes, and keep them stable.
argument-hint: "[journeys or 'key journeys']"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# End-to-End Test Generator

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `test-journeys` (manual journey checks) and `test-suite`. Reuse the project's existing Playwright or test set-up; adding Playwright is an approval checkpoint.

## 1. Choose journeys
List the journeys that matter most (sign-up, sign-in, password reset, main task, checkout, admin action) from the code and the developer. Confirm the list.

## 2. Test data
Use test accounts, seeded emulator or staging data and payment sandboxes. Never real customer data, real payments or real emails.

## 3. Write tests
One file per journey. Use role- and label-based selectors (`getByRole`, `getByLabel`) rather than fragile CSS paths. Wait for visible results, not fixed delays. Check what the user would check: the success message, the saved record, the page they land on. Run at 375 px phone and desktop sizes.

## 4. Prove the tests work
Run each test and show it pass. Then break the behaviour on purpose (or check against the old version) and show the test fail, then pass again. A test never seen failing is not evidence.

## 5. Hand over
Add an npm script (for example `test:e2e`), document how to run it, and offer to run it on every pull request with `ci-setup`.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
