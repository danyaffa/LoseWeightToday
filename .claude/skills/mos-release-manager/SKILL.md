---
name: mos-release-manager
description: Prepare and run a release: version number, changelog from real commits, checks, approval, deployment, smoke test and a ready rollback; runs only when you call it.
argument-hint: "[what to release]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Release Manager

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `verify-deploy`, `deployment-check` and `regression-check`.

## 1. Prepare (read-only)
- List the changes since the last release from git history and merged pull requests.
- Choose the version (major for breaking changes, minor for features, patch for fixes) and flag breaking changes clearly.
- Draft the changelog in plain words for users.
- Confirm the release checks are green: tests, typecheck, build, and the preview deployment for the exact commit.

## 2. Approve
Show the version, changelog, checks and rollback plan (the previous good deployment or tag). Wait for approval.

## 3. Release
Tag the version, merge or promote following the project's own process, and wait for the production deployment of that exact commit to be READY.

## 4. Verify and watch
Run a smoke test of the key journeys and `regression-check` against the baseline. Watch errors for a short period (`observability`). If something is wrong, roll back first and investigate second, with approval.

## 5. Announce
Draft release notes for users or the team; publish only with approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
