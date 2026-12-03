---
name: mos-resume-work
description: Recover after a crash, closed window or interrupted session: find where the work stopped from the session history, MOS ledger and git state, list unfinished steps, and continue safely.
argument-hint: "[project]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Resume Work

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `status`, `checkpoint` and the compound engineering discipline. Reading comes first; nothing is redone or undone without approval.

## 1. Gather the evidence (read-only)
- **Saved progress:** the project's checkpoint (`.mos/checkpoint.md`) and ledger (`.mos/ledger.md`).
- **Git:** the current branch, uncommitted changes, recent commits, unpushed commits, stashes and open pull requests.
- **Deployment:** the status for the latest pushed commit.
- **Earlier sessions:** Claude Code session history on this computer, when the developer agrees to it being read; `claude --resume` lists earlier sessions. Read only what is needed, and never copy secrets from it.
- **Running work:** background jobs, servers and builds that may still be running.

## 2. Reconstruct
Write a short account:
- the goal;
- what was finished and verified;
- what was changed but not verified;
- what was planned and not started;
- any approvals that were given.

Mark each item with its evidence: commit, file, test result or note. Anything unclear is marked UNKNOWN, never assumed done.

## 3. Check for damage
Look for half-written files, failed migrations, a red deployment, and duplicate work from two sessions. Report these first.

## 4. Continue
Propose the next step and wait for the developer's go-ahead before any change. Update the checkpoint as work continues.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
