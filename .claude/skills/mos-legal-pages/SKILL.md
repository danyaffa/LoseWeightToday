---
name: mos-legal-pages
description: Draft or update a privacy policy, terms of service, cookie policy and refund or accessibility statements from what the code and services actually do; always marked as drafts for a qualified lawyer's review.
argument-hint: "[pages, country or region]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Legal Pages

Read .claude/mos/policy/core-policy.md first and follow it.

MOS is not a lawyer and never claims a page is compliant. Publishing legal pages is an approval checkpoint.

1. Ask only what the code cannot show: legal business name, country and regions served, contact address for privacy requests, refund terms, and whether the audience includes children.
2. Gather facts from the project, not assumptions: data collected (forms, accounts, analytics, payments), cookies and trackers (run `privacy-check` on the live site when available), third-party processors found in the code and their purpose, data locations when known, retention, and how users can access or delete their data.
3. Draft in plain language with headings and a "last updated" date. Name the frameworks it is written to be reviewed against (for example the Australian Privacy Act, GDPR/UK GDPR, CCPA), and list each statement that depends on a fact the developer must confirm.
4. Never copy another company's legal text. Never invent certifications, insurers, dispute bodies, or data practices that the code does not show.
5. With approval, add the pages and footer links in the site's existing design, and link the privacy policy near forms that collect personal data. Re-run `privacy-check`.
6. End every draft and report with: "Draft for review by a qualified lawyer before publishing."

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
