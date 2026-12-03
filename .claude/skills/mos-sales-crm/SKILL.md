---
name: mos-sales-crm
description: Organise leads and follow-ups in the developer's own CRM or a simple sheet: capture, qualify, next steps and pipeline reports; follow-up messages are drafts until approved, and consent and anti-spam rules apply.
argument-hint: "[CRM or lead source]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Sales CRM

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `forms-check` (lead capture) and `analytics-check`. Uses the developer's own connected CRM when visible; otherwise a sheet or CSV the developer provides.

## 1. Capture
Check that leads from forms, email and bookings arrive in one place with source, date, consent to contact, and the details needed to follow up, and that the form itself works (`forms-check`).

## 2. Qualify and plan
For each lead: stage (new, contacted, qualified, proposal, won, lost), next step and due date. Flag leads waiting too long.

## 3. Follow up (drafts only)
Draft personal follow-up emails or messages for approval. Contact only people who gave consent or have an existing relationship; include who you are and how to opt out; follow anti-spam and privacy law (for example the Spam Act in Australia, CAN-SPAM, GDPR). No bulk cold messaging.

## 4. Report
Pipeline by stage, conversion between stages, average time to close, and leads at risk. Updating CRM records or sending anything happens only with approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
