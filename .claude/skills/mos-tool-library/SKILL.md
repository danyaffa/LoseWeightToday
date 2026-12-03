---
name: mos-tool-library
description: Review the connectors and skills this project uses: updates, useful additions and obsolete integrations.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Tool Library

Read .claude/mos/policy/core-policy.md first and follow it.

1. List the integrations the project uses and their versions.
2. Check each provider's official changelog or release notes for breaking changes, deprecations and security notices.
3. Suggest additions only with a concrete benefit for this project, with cost and permissions.
4. Flag obsolete or unused integrations and how to remove them safely. Make no changes without approval.
5. For Claude Code plugins and skills, use the `skill-hub` service: `check-updates` for newer versions and `dupes` for
   skills that load twice or overlap.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
