---
name: mos-email-delivery-test
description: Test the app's emails end to end: SMTP or provider set-up, verification and reset emails, templates on phones, links, failures and retries, and inbox placement signals.
argument-hint: "[app or email type]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Email Delivery Test

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `email-health` (SPF, DKIM, DMARC). Send only to the developer's own test addresses, never to customers.

## 1. Inventory (read-only)
Every email the app sends, what triggers it, the provider (for example a Google app password over SMTP, or an email API), and where credentials live (server environment variables only).

## 2. Test each email
With approval, trigger each one to a test address and check:
- it arrives, with the right sender name and reply-to;
- subject and content are correct, with no placeholders or broken variables;
- links work, use the live domain, and expire when they should;
- it reads well on a phone and in dark mode, with a plain-text part;
- authentication headers pass (SPF, DKIM, DMARC) and it lands in the inbox, not spam.

## 3. Failure handling
Simulate the provider failing (wrong password in a preview, provider down): the app must show a sensible message, log the error without secrets, and retry or let the user resend. Check sending limits and rate limits on resend buttons.

## 4. Report and fix
Each email PASS, FAIL or NOT TESTED with evidence. Fixes go through `fix` with approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
