---
name: mos-improve-site
description: Find and fix performance, accessibility, SEO and AI-discoverability issues on a public website.
argument-hint: "[URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Improve Site

Read .claude/mos/policy/core-policy.md first and follow it.

1. Measure first: page weight, slow requests, Core Web Vitals where a tool is available, accessibility (axe or manual checks), titles, descriptions, canonical tags, sitemap, robots rules, structured data.
2. List issues with evidence and expected benefit; never promise rankings.
3. Propose fixes in priority order. Implement only approved ones, preserving design, then measure again.
For depth, apply the `master-business-seo` and `master-website-builder` skills.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
