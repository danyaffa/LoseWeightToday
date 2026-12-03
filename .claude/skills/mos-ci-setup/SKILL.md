---
name: mos-ci-setup
description: Set up or repair the project's own continuous integration (for example GitHub Actions): install, lint, type-check, test and build on every pull request, with caching, least-privilege permissions and no secrets in logs.
argument-hint: "[provider]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# CI Setup

Read .claude/mos/policy/core-policy.md first and follow it.

This is the project's own CI. The MOS scheduled agent belongs to `install-agent`.

1. Inspect what exists: `.github/workflows/`, other CI files, package-manager lockfile, scripts for lint, type-check, test and build, the runtime version (`.nvmrc`, `engines`, `.python-version`) and the hosting provider's own build checks (for example Vercel). Read recent runs with `gh run list` when available.
2. Propose one workflow for approval: triggers (pull requests and the default branch), the exact commands the developer already uses locally, the pinned runtime version, dependency caching, a timeout, `permissions: contents: read` by default, and concurrency that cancels outdated runs. Pin third-party actions to a full version or commit.
3. Secrets: never add secret values. Name the repository secrets the developer must add in GitHub settings, avoid running secrets on pull requests from forks, and make sure nothing echoes them.
4. Do not duplicate what the hosting provider already builds unless the developer wants both. Do not turn on required checks or branch protection without approval.
5. Push on a branch and open a pull request. Show the real CI run result for that commit (`gh run watch` or the checks page). A workflow that never ran is NOT VERIFIED. Fix failures caused by the workflow itself; report failures caused by existing code separately.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
