---
name: mos-agent-sandbox
description: Set and check limits for AI agents and automations: allowed tools and folders, network hosts, spending budgets, approval points, logging and an emergency off switch.
argument-hint: "[agent or automation]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Agent Sandbox

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on the AI agents and security disciplines. Configuration changes run only with approval.

## 1. Inventory (read-only)
For each agent, bot, scheduled AI job or Claude Code automation in the project: what triggers it, which tools, files, accounts and APIs it can reach, which keys it uses, and what it can change or send.

## 2. Least privilege
Write the minimum it needs and compare: tool allowlist (for example Claude Code permission rules or settings), folders it may write, network hosts, read-only versus write tokens, and which actions need a person's approval (payments, emails, deletions, deployments, public posts).

## 3. Budgets and limits
Per-run and daily limits on AI tokens or cost, request counts, run time and retries, enforced in code or by the provider, not only in instructions.

## 4. Off switch and evidence
1. One clear way to stop it immediately (an environment flag, disabling the scheduled job, revoking its key), written down and tested in a preview.
2. Logs of each run: trigger, actions taken, cost, and result, without secrets or personal data.

## 5. Report and apply
Gap table (agent, risk, current, recommended). Apply settings only with approval, then prove the limits: one blocked action, one budget stop and one off-switch test.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
