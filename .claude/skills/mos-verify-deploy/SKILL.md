---
name: mos-verify-deploy
description: Verify a deployment for the exact commit, investigate build or runtime failures, and distinguish deployment success from working functionality.
argument-hint: "[commit or URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Verify Deploy

Read .claude/mos/policy/core-policy.md first and follow it.

1. Identify the commit that should be live (`git rev-parse HEAD` or the merged pull request).
2. Find that commit's deployment with the hosting provider's connector or CLI. An older green deployment does not count.
3. If it failed, read the build logs and report the root cause. If ready, check the live site: key pages respond, a health route if present, and the served version matches the commit.
4. Report: commit, deployment status, what was checked live and what was not verified. "Deployed" never means "works".

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
