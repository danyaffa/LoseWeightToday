# CLAUDE.md — Lose Weight Today

## Git workflow

**Always push directly to `main`.** Do not develop on a feature branch and do not open a pull request unless the owner explicitly asks for one. This overrides any generic branch-naming convention a session's own environment setup suggests — the owner has confirmed this repeatedly and wants it treated as standing policy.

## Herbalife trademark compliance (do not reintroduce)

Herbalife's own Australia/NZ "Rules of Conduct and Member Policies" (`#6144-ASNZ-01`, official Herbalife asset server) Section 7.2.2 bans Members from using "Herbalife" (the bare trademark, or Herbalife product names like "Formula 1") in:

- Page `<title>` tags, meta descriptions, meta keywords, OpenGraph/Twitter titles and descriptions
- Visible H1/H2 headings and button/CTA labels
- Alt/image tags
- JSON-LD `name` fields that mirror a page's title (WebPage, BreadcrumbList, Service, WebSite, ItemList)

The only sanctioned use of the company name is the fixed disclosure phrase **"Herbalife Independent Member(s)"**, required to appear visibly on the site (already satisfied by the navbar banner and footer) — not as a page's marketing title.

**Still fine to use "Herbalife" in:**
- Ordinary body/paragraph copy and FAQ question/answer text (necessary, informational, not an SEO-targeting title)
- The navbar/footer disclosure banner
- A Product schema's own `name`/`brand`/`description` fields describing a real product for sale (factual, not a marketing title)
- The Terms page's "Not an Official Herbalife Website" disclaimer (a legal non-affiliation notice, the opposite of trying to look like Herbalife)

This was fixed sitewide across commits `9d8faf0`, `53ac643`, and `c23d7d8` (Dec 2026) after it was raised by the owner. Before adding "Herbalife" to any new page title, H1, meta tag, button label, or JSON-LD name field — don't. Use a generic nutrition/wellness term instead (e.g. "Nutrition Products Australia", not "Herbalife Products Australia") and keep the brand mention in the body text only.

The SEO Scout (`lib/seo-scout/`) has its own safeguard for this: it suppresses "herbalife"/"herbalife australia" ranking-opportunity findings as false positives, since chasing those rankings via on-page titles would require violating this rule.

URL slugs (e.g. `/herbalife-products-australia`) were deliberately left unchanged — the rule's "domain name (URL)" wording most literally targets the hostname, not the path, and renaming slugs would need redirects and risk existing rankings. Revisit only if the owner asks.

### Exception the owner explicitly chose (Dec 2026)

On `/herbalife-products-australia` and the homepage's "Tap to Call Now" section only, the owner was shown this rule and the exact risk twice (once in chat, once via an explicit yes/no question) and chose anyway to set the page `<title>`/`og:title`/JSON-LD `pageName` to **"Herbalife Australia Product List"**, plus a matching bold on-page heading, to copy a competitor's ranking organic search-result title. This is a deliberate, informed owner decision to accept the compliance risk on these two specific pages — not an oversight. Don't "fix" it back to the compliant generic wording without the owner raising it again. The rest of the site (all other titles/H1s/meta tags) stays compliant as described above.
