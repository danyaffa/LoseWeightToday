---
name: mos-hook-doctor
description: Diagnose Claude Code hooks and plugins that block every action, crash or loop: find the cause from settings and logs, and apply a safe, reversible fix only with approval.
argument-hint: "[symptom]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Hook Doctor

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `doctor` and `skill-registry`. Hooks are safety and workflow controls: never remove or weaken a safety control just to get unstuck. Fix the cause, or pause it in the way its owner documents, with the developer's approval.

## 1. Symptoms
Record the exact message, which action is blocked or repeated, when it started, and what was installed or updated just before.

## 2. Find the hook (read-only)
List the hooks that apply: user, project and local Claude Code settings, enabled plugins' hook files, and any managed settings. For each: the event, matcher, command, timeout and the plugin it belongs to. `claude --debug` shows hook runs when the developer can restart a session.

## 3. Diagnose
Run the suspected hook command by hand with a sample event, in a safe way, and read its output and exit code. Common causes:
- a missing interpreter or file after an update;
- a timeout;
- a hook that blocks until a step is done that cannot be done;
- two plugins blocking each other;
- state left over from an older version;
- a Stop hook that always asks to continue.

## 4. Fix (only with approval)
Prefer, in order:
1. the plugin's own documented reset or update (for example a reset command, or updating or reinstalling the plugin);
2. clearing stale state the plugin documents;
3. disabling only the faulty plugin or hook with `claude plugin disable` or its documented switch, until it is fixed;
4. reporting the bug to its maintainer with the evidence.

Never use permission-bypass modes. Record what was changed and how to undo it. Check afterwards that normal work proceeds and the remaining safety controls still work.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
