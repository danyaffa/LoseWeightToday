---
name: mos-skill-benchmark
description: Compare skills that do similar jobs on the same real tasks, measure which helps more, find duplicates among installed skills, and recommend which to keep.
argument-hint: "[skills to compare, or 'installed skills']"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Skill Benchmark

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `agent-evaluation` and `skill-registry`. Benchmark runs use AI time: estimate the cost and get approval first.

When the `skill-hub` service is available, start from its `dupes` command, which lists skills that shadow a plugin's and plugins that overlap.

## 1. Find overlaps
List the installed skills, plugins and connectors with one line each on what they do and when they trigger. Group those that cover the same job (for example two code reviewers or three SEO auditors). Overlapping skills that trigger together waste time and can give conflicting advice.

## 2. Compare on real tasks
For each group, pick three to five real tasks from the developer's projects. Run each skill on the same tasks with the same model and settings, in a safe copy or read-only mode. Score with a written rubric: correct findings, false alarms, missed problems, clarity, time and cost.

## 3. Recommend
Per group: keep one (or a clear split of duties), disable or remove the rest, and note any unique strength worth keeping. Disabling or removing skills happens only with approval, and is recorded in `skill-registry`.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
