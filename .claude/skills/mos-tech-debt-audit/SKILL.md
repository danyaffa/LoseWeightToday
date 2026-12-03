---
name: mos-tech-debt-audit
description: Find duplication, dead code, oversized files, risky patterns and missing tests, and rank the clean-ups by risk reduced per hour of work; read-only.
argument-hint: "[repository or folder]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Tech Debt Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `code-review` and `test-suite`. Read-only: it changes nothing.

## 1. Measure
- Duplicated code (similar blocks across files).
- Dead code: unused exports, files, routes, dependencies and feature flags left on.
- Very large files and functions, deep nesting, and functions with many responsibilities.
- Inconsistent patterns (two ways to call the database, two date libraries).
- Type gaps (`any`, disabled checks) and disabled lint rules.
- Areas with no tests that change often (from git history).
- TODO and FIXME comments older than six months.

Use the project's own tools where they exist (lint, typecheck, unused-export finders), and mark anything inferred as inferred.

## 2. Rank
For each item: evidence (files and lines), the risk it causes (bugs, slow changes, security), estimated effort, and a priority based on risk reduced per hour. Separate quick wins from larger refactors.

## 3. Recommend
A short plan of the top items. Code changes go through `code-simplifier` or `fix` with approval, with tests in place first.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
