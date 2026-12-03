---
name: mos-docs-writer
description: Write and update the documentation people actually need: README and setup, user help pages, admin guides and API docs, checked against the real code and tested step by step.
argument-hint: "[audience and topic]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Docs Writer

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `handover`, `api-check` and `customer-support`.

## 1. Audience and gaps
Who reads it (new developer, admin, customer) and what they need to do. Compare existing docs with the real code and settings to find what is missing, wrong or out of date.

## 2. Write
Plain words, short steps, one task per page, exact commands in copy-paste blocks, screenshots where they help, and variable names only (never values). Explain terms once. Include what success looks like and what to do when a step fails.

## 3. Test the docs
Follow every step yourself in a clean environment (or a fresh clone for setup docs) and fix what does not work. Mark any step that could not be tested as NOT VERIFIED.

## 4. Deliver (with approval)
Add or update the files (for example `README.md`, `docs/`, the help centre content), linked from where readers will look. Offer a check that flags docs when the code they describe changes.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
