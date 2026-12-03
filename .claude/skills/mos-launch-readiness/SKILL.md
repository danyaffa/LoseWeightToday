---
name: mos-launch-readiness
description: Production launch runway for a website or app: domain, DNS, SSL, redirects, production environment, database rules, indexes and backups, search and analytics setup, accessibility and performance, rollback plan and a day 1 / week 1 / month 1 monitoring checklist.
argument-hint: "[site URL]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Launch Readiness

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only checks first; fixes only with approval. Produce `.mos/launch-readiness.md` with PASS, FAIL, BLOCKED or NOT RUN and evidence for each item:
1. **Domain and delivery:** DNS records, SSL certificate and expiry, `www`/apex and HTTP→HTTPS redirects, canonical URLs, custom 404 page.
2. **Production configuration:** every required environment variable **name** is set in production (never print values), startup validation exists, debug flags off, error reporting connected.
3. **Data:** production security rules and permissions reviewed, required indexes created, backup schedule exists and one restore has been tested (or marked NOT RUN), retention and privacy notices match what is collected.
4. **Search and sharing:** sitemap, robots rules, structured data, titles and descriptions, Open Graph/social previews, Search Console and Bing Webmaster verification, analytics with consent where required.
5. **Quality:** accessibility checks, Core Web Vitals or lab performance, broken links, forms and email delivery tested end to end, 375 px mobile checks (use `visual-check` and `test-journeys`).
6. **Rollback:** the previous good deployment to roll back to, database backup point, feature flags, who to contact, and the exact rollback steps.
7. **Monitoring checklist:** day 1 (errors, forms, email, payments, uptime), week 1 (performance, search indexing, analytics sanity), month 1 (backups, dependency updates, security review, SEO progress).
Ask approval (checkpoint) for any change to DNS, production settings, data or rules.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
