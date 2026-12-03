---
name: mos-workflow-automation
description: Build a controlled multi-step automation (for example form to CRM to email to report) with retries, idempotency, approval steps, logs and an off switch; runs only when you call it.
argument-hint: "[the workflow]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Workflow Automation

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `agent-sandbox`, `scheduled-jobs`, `connect-services` and `observability`.

## 1. Design
Write the steps, the trigger (event, schedule or manual), the data passed between steps, which steps change things or contact people, and where a person must approve. Prefer the project's stack (for example API routes and scheduled functions) or an automation tool the developer already uses; a new paid service is an approval checkpoint.

## 2. Make it safe
- Each step can run twice without doing the work twice (idempotency keys).
- Retries with backoff for temporary failures, and a clear stop for permanent ones.
- Approval steps for payments, emails to customers, deletions and public posts.
- Limits on volume and cost, and an off switch (`agent-sandbox`).
- Logs of every run without secrets or personal data, and an alert on failure (`observability`).

## 3. Build and test (with approval)
Build in a preview or test environment with test data. Test the normal path, a failing step, a retry, a duplicate trigger and the off switch.

## 4. Go live
Turn it on only with approval, watch the first runs, and document how it works and how to stop it.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
