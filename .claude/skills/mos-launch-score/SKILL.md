---
name: mos-launch-score
description: Combined launch score: technical SEO 30%, AI search 15%, speed 20%, accessibility 20%, security 15%, with coverage, blockers and the top ten fixes.
argument-hint: "<url> [--expanded]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Launch Score

Read .claude/mos/policy/core-policy.md first and follow it.

Audit first. Only audit sites the user owns or is authorised to check (competitor pages: public pages only). If no target was given, ask; for a project, find the live URL in the repository (Vercel project, `NEXT_PUBLIC_SITE_URL`, package.json homepage) and confirm it. The engines refuse private and internal network addresses; use `--allow-private` only when the user asks to audit their own local dev server.

## Measure
1. Run `python3 ".claude/mos/siteaudit.py" launch <url> --max-pages 25`. Add `--expanded` to also run indexing, links, privacy, conversion, social, schema, content-trust, forms and analytics (reported separately, not in the total).
2. Show each category's score and coverage, the blockers beside the total, and the top ten fixes. The total appears only when every category has at least 80% evidence coverage; otherwise it is NOT VERIFIED (say what evidence is missing, e.g. a PageSpeed key or Playwright).
3. Also run `node ".claude/mos/browser-check.js" mobile <url>` and include its findings. See `launch-readiness` for the project-side checklist.

## Report (required format)
1. Header: target URL or repository, UTC time, tool and rubric versions, pages sampled and crawl limit, devices and widths tested (all in the engine's JSON `meta`).
2. **Score /100 and evidence coverage %** (score = passed weight ÷ verified weight; coverage = verified ÷ applicable weight; rubric: `python3 ".claude/mos/siteaudit.py" rubric`). Show **launch blockers** beside the score. A score with low coverage is provisional; say so.
3. Rubric table: each item PASS / FAIL / NOT VERIFIED / N/A. Unavailable tools, blocked pages, missing keys or access and unknown results are NOT VERIFIED, never PASS.
4. Fix list in priority order: problem, evidence (exact URL, header, element or file), impact, suggested remedy, retest command. Mark each finding **observed** or **inferred** (from the engine's `kind`).
5. Never promise rankings, AI mentions, traffic, sales, legal compliance, inbox delivery or store approval.

## Fix (only with approval)
Present a concrete patch for approval before changing code, content, crawler rules, business profiles, analytics or production settings. Preserve layouts, navigation, IDs, accounts, permissions and data. Make the smallest change, commit and push, and verify the Vercel deployment for that exact commit (the `deployment-check` service) before another code change; stop on RED or when the gate cannot be checked. Never merge without approval. Stop after two failed attempts at the same issue and report evidence and blockers. Re-run the same check after deployment and show before/after.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
