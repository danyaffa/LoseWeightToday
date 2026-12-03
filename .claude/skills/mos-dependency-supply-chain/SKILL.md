---
name: mos-dependency-supply-chain
description: Inspect package provenance and supply-chain risk: lockfile integrity, install scripts, typosquats, newly published or abandoned packages, and advisories, beyond a plain vulnerability scan.
argument-hint: "[repository]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Dependency Supply Chain

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `dependency-review` (known vulnerabilities and licences). This service looks at where packages come from and whether they can be trusted. It installs nothing.

## 1. Lockfile and sources
- A lockfile exists and is committed; installs in CI use it (for example `npm ci`).
- Every package resolves from the expected registry; flag git, URL or file sources.
- Integrity hashes are present.

## 2. Risk signals for each direct dependency, and any new package
- Name close to a popular package (possible typosquat).
- Published or transferred very recently, very few downloads, or a single new maintainer.
- Install scripts (`preinstall`, `install`, `postinstall`) and what they run.
- No updates for years, or archived.
- Known advisories (`dependency-review` and OSV.dev).

## 3. Report
Table: package, version, why it is a risk, evidence (registry page, advisory id), recommendation (keep, pin, replace, remove). Ignore what does not apply.

## 4. Act (only with approval)
Pin or replace packages, turn off install scripts where safe, and add an automatic dependency-update and audit check if the developer wants one (`ci-setup`). Run the build and tests after any change.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
