---
name: mos-cross-platform-test
description: Run a device test matrix across iPhone, Android, tablet and desktop browsers: layout, touch, forms, sign-in and key journeys, with screenshots and a pass/fail grid.
argument-hint: "[app or URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Cross-Platform Test

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `mobile-check`, `visual-check` and `e2e-generator`.

## 1. Choose the matrix
Agree the devices from the project's audience and analytics where available. A typical set:
- iPhone with Safari, small and large;
- Android with Chrome;
- an iPad or Android tablet;
- desktop Chrome, Safari, Firefox and Edge.

Include right-to-left languages when the app has them.

## 2. Test
Use Playwright device emulation for layout and journeys. Use real devices or a device cloud only when the developer has one; emulation cannot prove everything, so say which parts need a real device (camera, push notifications, payments in in-app browsers, Google sign-in in in-app browsers).

For each device, check:
- layout at that width, with no sideways scrolling;
- tap targets, the keyboard covering inputs, safe areas and notches;
- sign-in, forms, uploads and the main journeys;
- orientation changes.

## 3. Report
A grid of device × journey with PASS, FAIL or NOT TESTED and a screenshot for each failure. Fixes go through `fix` with approval, then retest the failing cells.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
