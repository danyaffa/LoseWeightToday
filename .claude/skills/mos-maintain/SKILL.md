---
name: mos-maintain
description: Monitor an application's health, identify regressions and hand authorised fixes to Claude Code's six-stage repair workflow.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.

# Maintain

Read .claude/mos/policy/core-policy.md first and follow it. Claude Code is the primary investigator and repair engine; Compound Engineering may assist with review and tests only when installed and permitted.

## Detect and classify

1. Confirm the selected repository and owner-approved scope, then read existing instructions, `git status`, `git diff`, current HEAD and the last MOS report or ledger entry if available. Never overwrite unrelated changes.
2. Use the project's existing test, typecheck, lint, build, dependency audit and hosting checks where configured and safe. For an accessible public site, check only the authorised pages and health endpoints. Do not access private or patient data, or run paid scans without approval.
3. Record each actual command, exit code, SHA, timestamp and observed error. Compare with the previous baseline and label newly observed failures as regressions. A missing connector, missing test or missing baseline is NOT VERIFIED, not a pass. Remove secrets and personal information from any evidence passed to Claude or external tools.

## Diagnose and coordinate repair

4. Prioritise regressions by severity and scope; identify the likely affected file, function, route or dependency. State what is confirmed versus hypothesised. Do not change application files on the basis of speculative findings.
5. For each approved code defect, invoke the existing `mos-fix` skill's complete six-stage workflow: Detect → Diagnose → Repair → Verify → exact-commit Vercel Deploy Gate → Report. Follow `.mos/config.json` repair allowlists if the repository agent is installed. Stop immediately on RED or unknown deployment state, and after two failed attempts at the same issue. Do not start another source write before the previous change's exact SHA is GREEN.
6. Do not change auth, payments, security rules, architecture, dependencies, database schema, credentials, production settings, layout or navigation without the owner's explicit approval. Infrastructure or credential failures become owner action items, not speculative code fixes.

## Scheduled operation and report

7. An unattended scheduler is optional and must be requested and configured by the repository owner. Never install, enable or alter GitHub Actions/CI as a side effect of routine maintenance. If the owner explicitly chooses the existing `install-agent` workflow, review its permissions, repair scope, budget, emergency stop, preview isolation and deployment gate before enabling it. Otherwise perform this run only in the current Claude Code session.
8. Produce a per-repository report: detected regressions, evidence and suspected root causes, approved repairs, changed files and tests, matching commit and Vercel state, findings still NOT VERIFIED, remaining risk and next action. Do not claim autonomous monitoring after this session unless a real authorised scheduler is enabled and verified.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
