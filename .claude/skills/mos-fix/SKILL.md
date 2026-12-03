---
name: mos-fix
description: Claude-first six-stage incident repair — detect, diagnose, repair, verify, exact-commit deploy gate, report.
argument-hint: "[error, failing check, URL or symptom]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.

# Claude-first repair

Read .claude/mos/policy/core-policy.md first. Claude Code is the primary diagnostic and coding engine. Use Compound Engineering, if installed and permitted, as an optional review/testing aid, never as a prerequisite or a second unsupervised editor. An unavailable connector is a blocker for the capability it provides, not a reason to claim a successful repair or to grant broader access.

Keep the work inside the selected repository. Do not change layouts, navigation, protected files, auth, permissions, payments, dependencies, secrets, customer data or infrastructure beyond the approved scope. Sensitive, destructive or architectural changes require a separate approval. Never disable a failing test or security control to obtain GREEN.

## 1. Detect — establish the failing baseline

- Record the repository, branch, HEAD SHA, intended deployment project and target environment. Inspect `git status`, `git diff`, repository instructions and relevant recent commits before editing. If there are unrelated uncommitted changes, preserve them and stop if isolation is impossible.
- Collect actionable evidence: the exact failure message, reproduction command and exit code, affected user journey, relevant test results, dependency/security advisory or deployment status. Check the actual current files; do not invent or assume logs, findings or tests.
- Classify severity, scope and customer impact. Redact secrets, personal data, tokens, cookies, healthcare data and log payloads before passing evidence to any AI or third-party service. Confirm that the selected repository and any tools are authorised.
- If no failure can be reproduced, label it NOT VERIFIED and continue diagnosis read-only. Do not make a speculative repair.
- Choose a proportional investigation: for an obvious mechanical error, verify the specific cause and expected correction without a lengthy investigation; for non-trivial failures, require a reproducible baseline and an evidence-supported explanation before patching. Record why a fast path was appropriate.

## 2. Diagnose — identify root cause

- Trace symptoms through the affected route, component, function, test and dependencies. Describe the entire sequence from triggering event to failure, citing concrete file/line evidence. Explicitly identify any missing links rather than treating correlation as a cause.
- Record key assumptions as VERIFIED or ASSUMED. For a non-trivial hypothesis, predict at least one independently observable result in a different relevant code path, log or test. Check that prediction. If it fails, reject or revise the hypothesis before proposing a patch; a test that happens to pass after a change does not by itself establish the correct diagnosis.
- Inspect the smallest relevant source set, its imports, configuration and existing tests. Validate the expected behaviour and whether the defect originates in code, credentials, external services, Vercel configuration or a failing test.
- State the minimal patch, its permitted files, regression risks and the test that should fail before and pass after. If evidence points to a credential, service, permission or deployment configuration problem, report the owner action instead of guessing or changing application code.
- Classify the incident before repair: CONVERGENT means the implemented behaviour violates an existing tested or documented contract and can be corrected within scope; DIVERGENT means the requested result would alter an intentional product decision or contract and requires owner approval; INFRASTRUCTURE means credentials, provider state or deployment configuration is responsible; UNKNOWN means evidence is insufficient. Never automatically repair DIVERGENT, INFRASTRUCTURE or UNKNOWN incidents as application-code defects.
- Review the proposed change against the approved plan. Seek explicit approval before expanding scope or altering sensitive behaviour.

## 3. Repair — one bounded change

- Use Claude Code's existing edit tools on an isolated task branch, never the default branch. Respect the project's MOS source-write gate, frozen plan and allowlist. Do not install or invoke unapproved tools or download executable skills.
- Make only the smallest change needed to address the confirmed root cause. Preserve existing features, account IDs, tenant isolation, records, API contracts, layouts and navigation.
- Inspect the existing test closest to the behavioural contract first. Prefer strengthening it over creating duplicate tests. On non-trivial repairs, confirm a focused test fails for the expected reason before applying the patch; then rerun it after the fix. Record when test-first execution is impossible and why. An absent runnable test must be disclosed as NOT VERIFIED rather than replaced with a fabricated result.
- After EACH source write, the next action is the Vercel gate specified in the core policy. Do not perform a second source write until that exact change has been committed and pushed and its matching Vercel deployment is READY/GREEN. An unrelated older successful deployment does not satisfy this gate. If deployment is RED, investigate that failure only; if access or mapping is unavailable, stop writing and report the blocker.
- Count attempts at the same root cause. After two failed fixes, stop rather than guessing again.

## 4. Verify — record actual evidence

- Run the narrow regression test, then the applicable lint, TypeScript, unit/integration tests, build and dependency/security checks that exist in the repository. Use the established scripts rather than creating GitHub CI.
- Inspect the resulting diff for accidental changes, exposed secrets, privilege escalation, broken role/tenant boundaries and compatibility regressions. For non-trivial repairs, separately simplify only the changed code without altering behaviour, then perform an independent risk-based diff review (a fresh Claude reviewer or approved CE review if available). Validate each finding against source evidence; apply only relevant fixes under the same per-write gate, rerun checks and disclose unresolved findings. Skip independent review only for genuinely trivial changes with a recorded reason.
- If the change affects UI, check relevant browser journeys and responsive widths (including 375px) when an actual browser is available. Do not claim browser, Firebase, email, payments, production data or E2E checks unless executed.
- Record command, actual result, environment, commit SHA and evidence for each applicable area as PASS, FAIL, BLOCKED, NOT VERIFIED or NOT APPLICABLE. A green build alone must be reported as: "Build passed only. E2E not verified."
- If a required check fails, return to diagnosis without broadening the patch. Stop after the second unsuccessful repair attempt.

## 5. Deploy gate — exact commit only

- Commit and push the approved branch using the repository's existing remote. Identify the exact pushed SHA. Check a trusted Vercel deployment or a Vercel-published GitHub status that explicitly matches this SHA, repository, project, branch and target environment.
- READY/GREEN is required for that SHA before another source write or any claim of successful deployment. PENDING, ERROR/RED, canceled, blocked, absent or unverified status is not GREEN. A status posted by a different provider does not qualify.
- When Vercel access is unavailable, report the identity/scope/project discrepancy and stop; do not change tokens, bypass the gate or ask the customer to disable security controls. GREEN establishes deployment only, never security or E2E correctness.
- Prepare a reviewable PR after the gate permits. Never merge or promote to production without the owner's authorisation.

## 6. Report — customer-readable and auditable

Finish with the existing Mission Control block, and append a ledger entry whenever files, checks or external services were involved. Include:

- Repository/branch, incident, observed impact, exact root cause and evidence (or "NOT VERIFIED").
- Files inspected and changed, the minimal fix, unchanged functionality and any security finding.
- Actual test commands/results, browser/mobile/Firebase/email/E2E status, and limitations.
- Pushed commit SHA, GitHub PR link if created, Vercel project/environment and matching deployment result; mark each absent item NOT VERIFIED.
- Remaining risks, unresolved blockers, rollback approach, permissions/approvals required and the single next action.
- A precise machine-readable outcome for callers: FIXED_AND_PUSHED (only if committed, pushed, tests and exact-commit gate passed), FIXED_NOT_PUSHED (committed but push failed), DIAGNOSED_NO_FIX, INFRASTRUCTURE_BLOCKED, NEEDS_OWNER_DECISION, or BLOCKED. Include root_cause, evidence, changed_files, test_results, commit_sha, deployment_status and residual_risks; do not label any outcome successful without its evidence.
- Save a concise reusable lesson only for genuinely recurring or non-obvious causes, including the verified diagnostic evidence and prevention check; do not clutter the repository with one-off debugging notes.

Never say "fixed", "secure", "production-ready" or "fully tested" when corresponding checks did not run or did not pass. Do not emit credentials or sensitive log contents.
