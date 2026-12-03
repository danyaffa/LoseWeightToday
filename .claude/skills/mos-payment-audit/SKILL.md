---
name: mos-payment-audit
description: Verify PayPal or Stripe payments end to end in test mode: amounts set on the server, webhooks signed, refunds, duplicate-charge protection, and payment records that match the provider.
argument-hint: "[payment provider or flow]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Payment Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `security-review` and `api-check`. Real money is never moved: sandbox or test mode only.

## 1. Inventory (read-only)
Find the checkout, capture, subscription, refund and webhook code; where prices and currencies come from; and where payments are stored (orders, purchases, entitlements).

## 2. Check the rules that protect money
- The amount and currency are set on the server, never taken from the browser.
- The capture verifies with the provider: status completed, your merchant account, exact amount and currency, and the order belongs to the signed-in customer.
- Requests use idempotency keys (for example PayPal-Request-Id or Stripe idempotency keys), so a retry cannot charge twice.
- Webhooks verify the provider's signature, ignore replays and handle events arriving out of order.
- Refunds update entitlements only after the provider confirms the refund completed.
- Payment records hold the provider ids and never card details.
- Secrets live only in server environment variables.

## 3. Prove it in test mode
With the developer's sandbox or test keys, run: a successful payment, a declined payment, a double-clicked pay button, a repeated webhook, a refund, and a cancelled or expired order. Compare each stored record with the provider's dashboard or API. Mark each check PASS, FAIL or NOT VERIFIED.

## 4. Report and fix
Findings ranked by money at risk, each with evidence and the fix. Changes go through `fix` with approval; anything touching live keys or live payments is a separate approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
