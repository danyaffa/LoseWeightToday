---
name: mos-isolation-audit
description: Prove that agents, automations and admin tools cannot mix one customer's or project's repositories, credentials, data or records with another's.
argument-hint: "[agents, automations or multi-customer setup]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Isolation Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `firebase-audit`, `role-permission-test`, `agent-sandbox` and `portfolio`.

## 1. Map what is shared (read-only)
List the agents, scheduled jobs, CI workflows, deployment projects, AI tools and admin scripts that serve more than one customer, project or repository. For each: the credentials it uses, their scope, and the data stores it touches.

## 2. Check the boundaries
- **Credentials:** one per repository or customer where possible (for example fine-grained tokens limited to named repositories), never a single broad personal token.
- **Working folders:** separate per repository; no shared scratch space that keeps files between runs.
- **Data:** every query filters by tenant or customer on the server; caches, queues and logs keep tenants apart.
- **AI context:** one customer's files, tickets or records never enter another customer's prompts or memory.
- **Configuration:** deployment and environment settings are not copied between projects.

## 3. Prove it
In a test set-up with two dummy customers, try to read, write or deploy across the boundary with each credential and tool. Mark each check HELD, BROKEN or NOT TESTED.

## 4. Fix (only with approval)
Narrow token scopes, split credentials, add tenant filters with tests, and clear shared caches. Credential changes are made by the developer at the provider.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
