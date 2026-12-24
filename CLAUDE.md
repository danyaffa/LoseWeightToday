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

The owner was shown this rule and the exact risk twice (once in chat, once via an explicit yes/no question) and chose anyway to use "Herbalife ... Price List Australia"-style page `<title>`/`og:title`/JSON-LD `pageName` wording, to copy a competitor's ranking organic search-result title, then asked for it to be applied across every product/shop page's titles and meta descriptions, not just one. This is a deliberate, informed owner decision to accept the compliance risk — not an oversight.

Applied to the `<title>`, `og:title`, meta/`og:description`, and JSON-LD `pageName` of:
- `/herbalife-products-australia` → "Herbalife Australia Product List"
- `/herbalife-formula-1-shakes-australia` → "Herbalife Formula 1 Shakes Price List Australia"
- `/protein-powder-australia` → "Herbalife Protein Powder Price List Australia"
- `/vitamins-and-supplements-australia` → "Herbalife Vitamins & Supplements Price List Australia"
- `/herbalife-weight-management-programs` → "Herbalife Weight Management Programs Price List Australia"
- `/herbalife-sports-nutrition` → "Herbalife Sports Nutrition Price List Australia"
- `/current-offers` → "Herbalife Current Offers Price List Australia"
- `/herbalife-delivery-australia` → "Herbalife Price List & Delivery Australia"
- The homepage and the hub page both also got a bold on-page "Herbalife Australia Product List" heading next to a "Tap to Call Now" click-to-call banner.
- `llms.txt`'s "Key pages" labels were updated to match.

Don't "fix" any of this back to compliant generic wording without the owner raising it again. The actual visible H1/breadcrumb text on these pages (e.g. "Nutrition Products Australia") was left as the compliant version — only the title tag, meta description, and the one new bold heading per page changed. `/wellness-evaluation`, `/herbalife-distributors-melbourne`, and every other non-shop page were left untouched and stay fully compliant.
