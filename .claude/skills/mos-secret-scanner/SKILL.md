---
name: mos-secret-scanner
description: Find exposed keys, tokens, passwords and private keys in code, configuration, build output and the full git history, without printing them, and guide safe rotation.
argument-hint: "[repository]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Secret Scanner

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `security-review`. Never print, copy or send a secret value: show only the file, line, type and the first four characters.

## 1. Scan
1. Current files, including configuration, test fixtures, notebooks and documentation. Skip dependency folders.
2. The whole git history, including deleted files and other branches. Use an installed scanner such as gitleaks or trufflehog when one is present; otherwise search the history with git for known key formats (cloud, payment, email, AI, GitHub and Firebase keys, private key blocks, passwords in connection strings).
3. Built and public output: anything prefixed `NEXT_PUBLIC_` or sent to the browser, `public/`, source maps, and the live site's JavaScript bundles.
4. Environment files committed by mistake (`.env`, `.env.local`), and `.gitignore` coverage.

## 2. Judge each finding
Real secret, test or sample value, or a public identifier that is safe to share (for example a Firebase web config or a publishable key). Explain why in one line.

## 3. Respond (only with approval)
For each real secret, in this order:
1. The developer rotates or revokes it at the provider; this is what actually fixes the leak.
2. Move it to server environment variables and add a placeholder name to `.env.example`.
3. Removing it from history is optional and rewrites history, so it needs a separate approval and a backup; a rotated key no longer matters.

Add a pre-commit or CI secret check if the developer wants one (`ci-setup`).

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
