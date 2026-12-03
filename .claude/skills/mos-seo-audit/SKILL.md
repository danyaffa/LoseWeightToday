---
name: mos-seo-audit
description: Technical SEO audit with a published rubric score and evidence coverage: titles, descriptions, headings, canonicals, robots, sitemap, duplicates, images.
argument-hint: "<url>"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# SEO Audit

Read .claude/mos/policy/core-policy.md first and follow it.

Audit first. Only audit sites the user owns or is authorised to check (competitor pages: public pages only). If no target was given, ask; for a project, find the live URL in the repository (Vercel project, `NEXT_PUBLIC_SITE_URL`, package.json homepage) and confirm it. The engines refuse private and internal network addresses; use `--allow-private` only when the user asks to audit their own local dev server.

## Measure
1. Run `python3 ".claude/mos/siteaudit.py" seo <url> --max-pages 25` (up to 200 with the user's agreement). It crawls same-site pages, respects robots.txt and paces requests.
2. Run `python3 ".claude/mos/siteaudit.py" indexing <url>` for robots, noindex, canonical and sitemap conflicts.
3. Order: blockers (unreachable, HTTPS, robots/noindex on public pages, canonical to another site), then on-page items, then enhancements. Private pages (accounts, admin) may correctly be noindex; ask before changing.
Public checks show indexing readiness; verified Google indexing needs Search Console (see `indexing-check`). For depth apply `master-business-seo`.

## Report (required format)
1. Header: target URL or repository, UTC time, tool and rubric versions, pages sampled and crawl limit, devices and widths tested (all in the engine's JSON `meta`).
2. **Score /100 and evidence coverage %** (score = passed weight ÷ verified weight; coverage = verified ÷ applicable weight; rubric: `python3 ".claude/mos/siteaudit.py" rubric`). Show **launch blockers** beside the score. A score with low coverage is provisional; say so.
3. Rubric table: each item PASS / FAIL / NOT VERIFIED / N/A. Unavailable tools, blocked pages, missing keys or access and unknown results are NOT VERIFIED, never PASS.
4. Fix list in priority order: problem, evidence (exact URL, header, element or file), impact, suggested remedy, retest command. Mark each finding **observed** or **inferred** (from the engine's `kind`).
5. Never promise rankings, AI mentions, traffic, sales, legal compliance, inbox delivery or store approval.

## Fix (only with approval)
Present a concrete patch for approval before changing code, content, crawler rules, business profiles, analytics or production settings. Preserve layouts, navigation, IDs, accounts, permissions and data. Make the smallest change, commit and push, and verify the Vercel deployment for that exact commit (the `deployment-check` service) before another code change; stop on RED or when the gate cannot be checked. Never merge without approval. Stop after two failed attempts at the same issue and report evidence and blockers. Re-run the same check after deployment and show before/after.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
