---
name: mos-upgrade
description: Upgrade a framework, runtime or major dependency (for example Next.js, React, Node, Firebase SDK) one step at a time with official migration guides, tests and an exact-commit deployment check after each step.
argument-hint: "<package or framework> [target version]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Upgrade

Read .claude/mos/policy/core-policy.md first and follow it.

1. Start from the `dependency-review` findings or the developer's request. Record the current version, the target, and the clean baseline: install, build, test and lint results before any change. A failing baseline is reported first; do not hide pre-existing failures inside the upgrade.
2. Read the official release notes and migration guide for every major version crossed, and the project's own usage of each breaking API (search the code). Prefer the provider's official codemods when they exist.
3. Present the plan for approval: steps (one major version at a time), affected files, known breaking changes, peer dependencies that must move together, and the rollback (revert the commit and redeploy the previous build).
4. On a branch, one step per commit: update, run codemods, fix breakages, then install, build, test and lint. Keep behaviour and design unchanged; an upgrade is not a redesign.
5. After each pushed step, check the deployment for that exact commit (`deployment-check`) and smoke-test the main journeys. Stop on RED or after two failed attempts on the same problem.
6. Report versions before and after, every breaking change handled, deprecation warnings left, and what was verified versus build-only.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
