---
name: mos-code-review
description: Review a change (working tree, branch, commit or pull request) before it is committed or merged: correctness bugs, security, data safety, project rules, tests and simplification, with file-and-line findings ranked by severity.
argument-hint: "[diff, branch, commit or PR number]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Code Review

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only unless the developer approves fixes.

1. Identify the change: `git status` and `git diff` (uncommitted), `git diff <base>...HEAD` (branch) or `gh pr diff <n>` (pull request). Read the approved plan (`.mos/approved-brief.md`), CLAUDE.md/AGENTS.md and the files around each hunk, not only the diff.
2. When a dedicated review skill or tool is visible in this session (for example a compound-engineering, Qodo or built-in code-review skill), run it as an extra reviewer and merge its findings; never let it replace this checklist.
3. Check, in this order:
   - **Correctness:** logic errors, wrong conditions, off-by-one, null and empty handling, async races, error paths swallowed, broken callers of changed functions.
   - **Security and data:** server-side auth, role and ownership checks, validation, injection, secrets, logging of personal data, tenant isolation, destructive or irreversible operations.
   - **Scope:** changes outside the approved plan, removed features, design or route changes nobody asked for.
   - **Tests:** behaviour changed without a test, tests weakened or skipped, mocks hiding the real behaviour.
   - **Simplicity:** duplicated logic, dead code, needless abstraction. Report these as nits, separate from bugs.
4. Verify each finding before reporting it: quote the line, give the concrete input or state that triggers it, and drop anything you cannot support. Mark each one **confirmed** (reproduced or certain from the code) or **plausible**.
5. Report findings most severe first with file:line, the failure scenario and the smallest fix. For auth, payments, security rules, migrations and destructive scripts, the core policy's independent review also applies. Apply fixes only after approval, then re-run the tests.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
