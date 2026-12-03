---
name: mos-competitive-monitor
description: Track chosen competitors' public changes over time (pricing, features, pages, announcements) and report only the developments that matter to your business.
argument-hint: "[competitors]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Competitive Monitor

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `competitor-compare` (a one-off comparison) and the competitor intelligence discipline. This service watches for change over time.

## 1. Set up
Agree three to five competitors and what matters (pricing, feature pages, changelogs, blog announcements, job posts, reviews). Public pages only; respect their terms and robots rules; no logins, scraping behind sign-in or fake accounts.

## 2. Baseline
Record the current state of each tracked page: key facts, prices and features, with the date and link. Save it in `.mos/competitors/` as text, not full copies of their pages.

## 3. Check for changes
On each run, compare against the baseline and list real changes: new or removed features, price changes, new markets, major announcements. Mark each one observed (seen on their page, with link and date) or inferred.

## 4. Report
Only what matters: what changed, why it matters to you, and a suggested response (match, differentiate or ignore). Offer a schedule (for example monthly) through a scheduled task the developer approves.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
