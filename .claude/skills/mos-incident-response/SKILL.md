---
name: mos-incident-response
description: Coordinate a live production incident: confirm impact, contain safely, restore service, keep a timeline and status updates, then hand over to root-cause fixing and a short post-incident review.
argument-hint: "[what is happening]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Incident Response

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `triage-issues` (sorting reports), `observability` (evidence), `deployment-check` and `fix`. Calm, factual, one step at a time.

## 1. Confirm (minutes, read-only)
What is broken, for whom, since when, and in production or not. Gather evidence: error logs, the deployment list around the start time, provider status pages (Vercel, Firebase, PayPal and so on). Start a timeline in `.mos/incidents/<date>.md` with UTC times.

## 2. Contain (fastest safe step, with approval)
Prefer reversible steps: roll back to the previous good deployment, switch off the broken feature, pause a failing scheduled job, rotate a leaked key, or put up a maintenance notice. Each step needs the developer's approval; say why each one is safe. Do not deploy an untested permanent fix during the incident.

## 3. Restore and verify
Confirm the containment worked with the same evidence that showed the problem: error rate back to normal, key journey working, deployment GREEN. Mark it VERIFIED only when you saw it.

## 4. Communicate
Draft short status updates for customers and the team (what is affected, what is being done, when the next update comes). Send nothing without approval.

## 5. After the incident
Hand the root cause to `fix` with the evidence. Write a short blameless review: timeline, impact, cause, what worked, and two or three actions to stop a repeat.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
