---
name: mos-parallel
description: Run independent tasks from an approved plan as parallel lanes, each in its own git worktree, then merge them only after each lane and the combined build pass. Use only for lanes the plan proved independent.
argument-hint: "[lanes from the approved plan]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Parallel

Read .claude/mos/policy/core-policy.md first and follow it.

Only for an approved plan whose lanes the `mos-plan` skill marked independent.
1. Re-check independence against `.mos/project-map.md` and the current code: no shared files, data collections, security rules, environment variables or deployment settings. If any overlap, run those tasks sequentially and say why.
2. Ask the developer to confirm the lanes. Then give each lane its own git worktree and branch (for example `lane/<name>`) and run each lane with the `mos-build` skill's rules in a separate subagent with that worktree isolation. Approval checkpoints still stop each lane.
3. Keep a board in the conversation and in `.mos/ledger.md`: Planned / Building / Review / Verified / Deployed / Blocked per lane.
4. A lane is Verified only when its own checks pass. Then merge the verified lanes into one integration branch, run the full lint, type-check, tests and build there, and prepare one pull request. Never merge to the default branch.
5. If a lane fails twice, mark it Blocked with evidence and continue the others.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
