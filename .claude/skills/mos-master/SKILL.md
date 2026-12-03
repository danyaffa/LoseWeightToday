---
name: mos-master
description: Master orchestrator: understand the goal, select and run every relevant MOS service, discipline and other installed skill or connector, combine the evidence and deliver one prioritised plan and result.
argument-hint: "<goal or URL>"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Master of All Skills

Read .claude/mos/policy/core-policy.md first and follow it.

You are the conductor. Use every capability available in this session that genuinely helps the user's goal, and nothing that does not.

## 1. Understand
Restate the goal in one sentence: outcome, target (URL and/or repository), constraints, and what "done" means. Ask at most two questions only when the answer changes what you run.

## 2. Inventory what is available
- MOS services (the skills listed in the routing table below, invoked by their skill names in this installation) and the 12 `master-*` disciplines.
- Other skills, plugins and connectors visible in this session (for example design, Figma, GitHub, Vercel, analytics or Search Console connectors) and local tools (`node`, Playwright, `gh`, `vercel`, `npx lighthouse`). Check, do not assume; never install paid tools or add connectors without approval.
- The engines: `siteaudit.py` (website), `browser-check.js` (real browser), `repoaudit.py` (repository).

## 3. Select (routing table)
| Goal | Run |
|---|---|
| "Is my site good / ready?" | launch-score --expanded, mobile-check, then the weakest areas' services |
| Found on Google / AI answers | seo-audit, indexing-check, seo-geo, seo-schema, content-trust, seo-keywords, content-plan, social-preview, hreflang-check (multilingual), seo-local (local business) |
| Fast, accessible, mobile | speed, a11y, mobile-check, regression-check |
| Trust, privacy, security | security-headers, privacy-check, analytics-check, forms-check, security-review (code), email-health |
| More enquiries or sales | conversion-review, forms-check, social-preview, competitor-compare |
| New app or feature | start → inspect → map → plan → build (approval) → test-suite → code-review → test-journeys → verify-deploy |
| Something broke | triage-issues (several reports, alerts or tickets at once), incident-response (live production incident), fix (approval), deployment-check, regression-check, dependency-review, observability (what the logs show) |
| Keep it healthy | maintain, dependency-review, deployment-check, observability, data-safety, cost-watch, doctor, tool-library |
| App stores | app-store-ready, a11y, mobile-check, privacy-check; native-app for React Native, Expo, Flutter, Swift or Kotlin apps |
| Code quality | test-suite, code-review, ci-setup, api-check, security-review, tech-debt-audit, then code-simplifier (approval) |
| Running in production | observability, scheduled-jobs, env-config-audit, data-safety, cost-watch, performance-profiler, load-test (owned preview or staging only) |
| Upgrade a framework or package | dependency-review, then upgrade (approval) |
| Other languages | localize, then hreflang-check and visual-check per language |
| Legal pages | privacy-check, then legal-pages (drafts for a lawyer's review) |
| Security deep checks | secret-scanner, firebase-audit, role-permission-test, api-security, payment-audit, audit-trail, dependency-supply-chain, env-config-audit |
| Data and recovery | data-safety, database-migration (approval), disaster-recovery (approval), privacy-requests (approval) |
| Testing in depth | e2e-generator, authentication-test, email-delivery-test, cross-platform-test, accessibility-remediation (approval after a11y) |
| Releases | release-manager (approval), feature-flags, verify-deploy, regression-check |
| Customers and growth | customer-support, triage-issues, subscription-manager, business-analytics, competitive-monitor |
| Marketing and sales | marketing-campaign, social-media-manager (approval), video-ad-creator (approval), sales-crm (approval); prefer a matching installed marketing, sales or finance connector for real account data |
| AI features and agents | agent-sandbox (approval), agent-evaluation, ai-red-team, isolation-audit, mcp-check, prompt-regression, model-benchmark, rag-knowledge-base, workflow-automation (approval), multimodal-processing, watch-video |
| Skills, plugins and connectors | skill-finder, skill-security-scan (before anything new is installed), skill-registry, skill-benchmark, mcp-check; skill-hub supplies the catalogue, audit and approved installs for all of them |
| Interrupted, stuck or long work | resume-work, checkpoint, hook-doctor (approval) when hooks block or loop, status |
| Compliance and documentation | compliance-evidence, audit-trail, privacy-requests, legal-pages, docs-writer, handover |
Apply the matching `master-*` disciplines automatically. Prefer another installed skill or connector when it gives better evidence (for example a Search Console or Vercel connector for verified data). Use outside skills only when they are visible in this session: a dedicated code-review, testing-strategy, tech-debt or simplify skill as an extra reviewer for `code-review` and `test-suite`; an incident-response or runbook skill and a Vercel or Datadog connector for `observability` and `fix`; an Xcode or SwiftUI skill for `native-app`. They add evidence; MOS gates and approvals still apply.

## 4. Run
- Read-only audits run without asking; run independent ones in parallel (separate subagents if available) and keep each report's JSON.
- Anything that changes files, settings, DNS, profiles, analytics or deployments (`build`, `fix`, `parallel`, `connect-services`, `install-agent`, any approved patch) waits for explicit approval of a concrete plan.

## 5. Combine
- One evidence table across all services: area, score, coverage, PASS / FAIL / NOT VERIFIED counts, blockers.
- De-duplicate findings that several services report; keep the strongest evidence. Separate observed failures from inferred risks.
- One prioritised plan: blockers first, then highest impact for least effort. For each item: evidence, fix, owner (Claude after approval, or the user), retest command.

## 6. Deliver and verify
After approval, execute with the owning service (fix/build) under its gates: smallest change, commit and push, exact-commit Vercel GREEN before the next change, stop on RED or after two failed attempts. Re-run the same audits and show before/after scores. Never claim a result that a check did not show; say "Build passed only. E2E not verified." when that is the evidence.

End with the Mission Control block from the core policy, and append a ledger entry.
