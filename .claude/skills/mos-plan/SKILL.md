---
name: mos-plan
description: Turn the developer's request into a one-screen Scope Contract and a task plan with dependencies, acceptance tests, approval checkpoints and parallel lanes, for the developer to edit and approve before any work starts.
argument-hint: "[request]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Plan

Read .claude/mos/policy/core-policy.md first and follow it.

1. Write the **Scope Contract** (one screen): goal; in scope; out of scope; what must not change; acceptance tests in testable terms; risks; approval mode; approvals that will be needed (with IDs A1, A2, ...); estimated number of changes; deadline.
2. List tasks in order. For each: goal, files and mapped areas touched (from `.mos/project-map.md` when present), dependency, acceptance test, check to run, risk, approval checkpoint ID if any (see the core policy list), and whether it needs a paid service or new access.
3. **Parallel lanes:** group tasks that touch no shared files, data collections, security rules, environment variables or deployment settings into lanes and say why they are independent. Anything uncertain stays in one sequential lane.
4. Costs: each service with its published plan and price source, marked "verify at checkout". No purchase is made.
5. Ask: "Approve, edit, or reject?" and wait. After approval, save the contract and plan to `.mos/approved-brief.md` with the approval date and the developer's exact edits.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
