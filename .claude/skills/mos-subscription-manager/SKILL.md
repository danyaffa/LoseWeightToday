---
name: mos-subscription-manager
description: Audit the subscription and billing lifecycle: sign-up, renewals, failed payments, upgrades, cancellations, refunds and the access each state should give, against the provider's real records.
argument-hint: "[billing provider or app]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Subscription Manager

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `payment-audit`, `role-permission-test` and `legal-pages`. Read-only unless the developer approves a change; test mode for any test payments.

## 1. Map the lifecycle
States the app supports (trial, active, past due, cancelled, expired, refunded, paused) and what access each gives. Find where the app learns about changes (webhooks, scheduled checks) and where entitlements are stored.

## 2. Check each transition
- New subscription grants access only after the provider confirms payment.
- Renewal extends access; failed renewal follows the grace period and retry rules.
- Upgrade and downgrade change access and price correctly.
- Cancellation keeps access until the paid period ends (or as the policy says), with no further charges.
- Refunds and disputes remove access as the policy says.
- Renewal and cancellation emails are sent; terms and cancellation are easy to find (consumer law).

## 3. Reconcile
Compare the app's records with the provider's for a sample of customers: active in the provider but no access in the app, or the reverse. Report mismatches without exposing personal details.

## 4. Fix (only with approval)
Changes go through `fix`, tested in sandbox mode.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
