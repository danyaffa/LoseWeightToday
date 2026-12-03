---
name: mos-inspect
description: Read-only inspection of the current repository: stack, structure, routes, auth, data model, integrations, tests, deployment and risks. Changes nothing.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Inspect

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only. Do not edit files, install packages or call write APIs.
1. Read CLAUDE.md/AGENTS.md, README, package/dependency manifests, framework config, environment examples (names only, never values) and CI/deploy config.
2. Run `git status`, `git log --oneline -15` and `git diff --stat`. Report uncommitted work so it is preserved.
3. Map routes/pages, API endpoints, auth and roles, data stores and rules, email, storage, payments, analytics and AI providers.
4. Find the existing test, lint, type-check and build commands; run only fast read-only checks if the developer agrees.
5. Report: detected stack, structure, integrations, existing checks, deployment target, risks and unknowns. Mark each item as observed (file and line) or inferred.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
