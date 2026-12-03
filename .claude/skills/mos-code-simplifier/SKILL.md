---
name: mos-code-simplifier
description: Simplify complicated code without changing what it does: tests first, small steps, the same behaviour proven before and after; runs only when you call it.
argument-hint: "[file, function or tech-debt item]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Code Simplifier

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `tech-debt-audit` and `test-suite`. Behaviour must not change; a simplification that changes behaviour is a bug.

## 1. Lock the behaviour
Read the code and its callers. Make sure tests cover its current behaviour, including edge cases; if they do not, add them first and show they pass on the current code.

## 2. Simplify in small steps (with approval)
Show the plan, then work one step at a time:
- remove duplication;
- name things clearly;
- split long functions;
- flatten deep nesting;
- delete dead code;
- replace hand-written logic with existing project helpers.

Do not change public interfaces, data formats, layouts or behaviour without separate approval.

## 3. Prove nothing changed
Run the tests, typecheck, lint and build after each step. Compare before and after size or complexity where a tool exists. Follow the project's gates: small commits and the deployment check.

## 4. Report
What changed and why it is simpler, the evidence that behaviour is unchanged, and anything left for later.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
