---
name: mos-prompt-regression
description: Catch AI behaviour changes before users do: keep fixed test cases for prompts and tool calls, and re-run them whenever a prompt, model, tool or library changes.
argument-hint: "[prompt, agent or AI feature]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Prompt Regression

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `agent-evaluation` and `ci-setup`.

## 1. Lock current behaviour
Collect 15 to 50 representative inputs, including tricky ones. For each, record what must stay true: required content, output format, which tools are called with which arguments, things that must never happen, and limits on length and cost.

## 2. Make it repeatable
Store the cases in the repository (for example `evals/prompts/<feature>.json`) and add a script that runs them and checks the rules in code. Use model grading only with a written rubric, and flag cases whose results vary between runs.

## 3. Run on change
Run before and after any change to prompts, model versions, tools, retrieval or libraries. Offer to run it on pull requests that touch AI code (`ci-setup`), with a cost limit.

## 4. Report
Cases that changed from pass to fail (regressions), from fail to pass (improvements), and unstable cases, with the actual outputs side by side. A change ships only when there are no unexplained regressions, or the developer approves the trade-off.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
