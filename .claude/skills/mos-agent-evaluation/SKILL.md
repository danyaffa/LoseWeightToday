---
name: mos-agent-evaluation
description: Test an AI agent or AI feature against a fixed set of real scenarios, including failures and attacks, and score each run the same way so changes can be compared.
argument-hint: "[agent, prompt or AI feature]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Agent Evaluation

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `test-suite` and the AI agents discipline. Evaluation runs cost money: show the estimated cost and get approval first.

## 1. Scenarios
Write 10 to 30 scenarios from real use: normal requests, edge cases, missing information, wrong or hostile input (prompt injection inside documents or web pages), and requests the agent must refuse. Store them in the repository, for example `evals/<agent>.json`, without personal data.

## 2. Success rules
For each scenario, define what counts as success in a checkable way: required facts or fields present, tool calls made or avoided, no forbidden action, output format valid, time and cost within limits. Prefer code checks; use a model to grade only when needed, with a written rubric.

## 3. Run
Run every scenario the same way (same model, settings and tools), at least twice when results vary. Record pass or fail, cost, time and the transcript reference for each.

## 4. Report
Pass rate overall and per group, every failure with its cause, and the comparison with the previous run when one exists. Never call an agent reliable from one run. Recommend the next change; changes to prompts or code go through `fix` or `build` with approval, followed by a rerun.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
