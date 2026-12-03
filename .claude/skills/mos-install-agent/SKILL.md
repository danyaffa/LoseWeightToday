---
name: mos-install-agent
description: Install the Master of All Skills repository agent (.mos/ files and a GitHub Actions workflow) into the current repository for scheduled checks and approved repairs. Preview first; nothing is enabled automatically.
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Install Agent

Read .claude/mos/policy/core-policy.md first and follow it.

1. Confirm the current directory is the project's git repository root and the working tree is clean or the developer accepts the current state. Create a branch, for example `mos-agent-install`.
2. Preview: run `python3 ".claude/mos/agent-package/install.py" "$(git rev-parse --show-toplevel)"` and show the developer the file list.
3. Only after the developer approves, run the same command with `--apply`. Existing files and `.mos/config.json` are never overwritten.
   If the preview says an agent file differs because an earlier MOS agent is installed, this is an upgrade (agent 1.3.0 adds automatic recovery of a RED Vercel deployment). Preview with `--upgrade` instead: files the developer never edited are replaced; edited files are refused and listed. Only if the developer approves replacing them, add `--replace-modified`, which backs them up to `.mos/upgrade-backup/` first. `.mos/config.json` is never changed.
4. Help the developer set the test/build commands and `approved_paths` in `.mos/config.json`, then commit and open a pull request.
5. Optional automatic recovery (agent 1.3.0): explain the `recovery` block in `.mos/config.json` (`enabled`, `send_logs_to_ai` as explicit consent for Claude to read the redacted build log, `approved_paths`) and that it needs the developer's own Vercel token as the Actions secret `VERCEL_TOKEN`. It never merges; at most 2 draft-PR attempts per failed commit.
6. Explain enabling: after merging, set the Actions variable `MOS_ENABLED=yes`, add their own `ANTHROPIC_API_KEY` as an Actions secret if they want AI repairs, and run the `inspect` workflow task first. Read `.mos/README.md` for permissions and the emergency stop.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
