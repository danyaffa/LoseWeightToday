---
name: mos-model-benchmark
description: Compare AI models or settings on your own tasks: quality, speed, cost and reliability from the same test set, so model choices are based on evidence.
argument-hint: "[task and candidate models]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Model Benchmark

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `agent-evaluation` and `cost-watch`. Benchmark runs cost money: estimate the cost and get approval first.

## 1. Test set
Use 20 to 100 real examples of the task (without personal data), with a way to score each answer: exact checks where possible, a written rubric otherwise. Reuse an existing evaluation set when there is one.

## 2. Candidates
The models and settings to compare (for example a larger and a smaller model, different reasoning levels), using the providers the developer already has access to. Keep prompts identical unless the comparison is about prompts.

## 3. Run
Run every example on every candidate, repeating where results vary. Record quality score, time to first token and total time, tokens and cost, and errors or refusals.

## 4. Report
A table per candidate: quality, median and slowest time, cost per 1,000 runs, and failure rate, with the examples where they differ. Recommend the cheapest option that meets the quality bar, and when to re-run (for example when a provider releases a new model).

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
