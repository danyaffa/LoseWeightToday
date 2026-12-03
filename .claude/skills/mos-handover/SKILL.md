---
name: mos-handover
description: Document and hand over: what changed, configuration, test evidence, unresolved issues and recovery steps.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Handover

Read .claude/mos/policy/core-policy.md first and follow it.

Write or update `HANDOVER.md` (or the project's docs location) with:
1. Summary of changes with commits or pull requests.
2. Configuration: environment variable names (never values), services and accounts used, where each setting lives.
3. Test evidence: what was tested, how, results; what was not tested.
4. Unresolved issues and risks.
5. Recovery: how to roll back, restore data and disable each automation.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
