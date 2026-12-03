---
name: mos-build
description: Implement approved features, pages, APIs, dashboards or workflows in small reviewable changes while preserving existing functionality and design, stopping at approval checkpoints.
argument-hint: "[approved task]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Build

Read .claude/mos/policy/core-policy.md first and follow it.

Only work on tasks the developer approved in this session or in `.mos/approved-brief.md`. If none is approved, run the `mos-plan` skill instead.
1. Create a branch. Read `.mos/project-map.md` (refresh it if stale) and state the mapped areas this task touches. Read the live files you will change and their tests.
2. Before any change on the approval-checkpoint list, stop and ask for that checkpoint's approval ID. Do not continue that part until the developer replies "approve <ID>".
3. Implement one task at a time in small commits. Follow the project's patterns, keep design and routes, add `.env.example` entries for new variables.
4. Run the project's lint, type-check, tests and build after each task; add meaningful tests for new behaviour. For high-risk changes, run the independent review from the core policy.
5. Update the project map if routes, data, rules, environment variable names or integrations changed. Prepare a pull request; do not merge.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
