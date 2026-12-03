---
name: mos-skill-registry
description: Keep a record of every installed skill, plugin, hook and MCP server: where it came from, version, permissions, file fingerprint, scan and test evidence, and how to roll it back.
argument-hint: "[update, check or show]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Skill Registry

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `skill-security-scan`, `skill-benchmark` and `doctor`.

When the `skill-hub` service is available, build the inventory from its `index`, `check-updates` and `log` commands; skills it installed already have a backup for `rollback`.

## 1. Inventory
List the user-level and project-level installed skills, plugins (with marketplace and version), hooks, MCP servers and agents.

## 2. Record each item
In `.mos/skill-registry.json` (or the user-level MOS folder for user-wide items), record:
- name, source (marketplace, repository or link) and version or commit;
- date installed;
- who approved it;
- the permissions and hooks it adds;
- a fingerprint of its files;
- the latest `skill-security-scan` verdict and date;
- benchmark or test evidence;
- how to remove or roll it back.

Never record secrets.

## 3. Check for drift
Compare the current files with the recorded fingerprints. Report:
- items that changed without a recorded update;
- items with no known source;
- items never scanned;
- items not updated for a long time;
- duplicates.

## 4. Act (only with approval)
Re-scan changed items, roll back or remove untrusted ones, and update the record. Every change is logged with the date and the reason.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
