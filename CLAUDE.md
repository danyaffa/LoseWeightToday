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

URL slugs (e.g. `/herbalife-formula-1-shakes-australia`) were deliberately left unchanged — the rule's "domain name (URL)" wording most literally targets the hostname, not the path, and renaming slugs would need redirects and risk existing rankings. Revisit only if the owner asks.

## Current state of "Price List" wording (updated 26 Dec 2026)

History: in Dec 2026 the owner, after being shown this rule and its risk twice, chose to put "Herbalife ... Price List Australia" wording in the shop pages' `<title>`, `og:title`, meta descriptions and JSON-LD `pageName`. Commit `99a0c57` later replaced those titles with the generic compliant wording below, which is what is live now.

**Pending Herbalife approval:** the owner has asked Herbalife to approve "Herbalife Australia Price List" wording. Until the owner confirms that approval in chat, do not put "Herbalife" or "Price List" into any page title, meta description, JSON-LD name, H1/H2, button label or alt text. Once approved, the plan is to use it in the relevant page title and heading, with a plain "View the price list" button linking to `https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699`. The owner was advised against "For Herbalife Australia Price List Login" wording (it targets Herbalife's own sign-in searches and can read as an official login page); don't use it unless the owner raises it again.

Live shop-page titles (also used for `og:title` and JSON-LD `pageName`) — don't change them without the owner's approval, and check their ranking history first:
- `/herbalife-formula-1-shakes-australia` → "Meal-Replacement Shakes Australia"
- `/protein-powder-australia` → "Protein Powder & Protein Shakes Australia"
- `/vitamins-and-supplements-australia` → "Vitamins & Supplements Australia"
- `/herbalife-weight-management-programs` → "Weight Management Programs Australia"
- `/herbalife-sports-nutrition` → "Sports Nutrition Australia"
- `/current-offers` → "Current Member Offers Australia"
- `/herbalife-delivery-australia` → "Nutrition Product Delivery Australia"
- Homepage title stays exactly `Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne`.

Leftovers from the earlier exception that are still live, awaiting an owner decision — don't change them without approval, and don't copy their wording anywhere new:
- Homepage tap-to-call banner heading (`components/HomePageClient.tsx`): "Australia products price list" / "Herbalife Independent Distributor – Price List".
- Homepage price link labels (`app/page.tsx` `priceLinks`): "Price List - Herbalife Independent Distributor" and "Herbalife Independent Distributor - Price List".
- `public/llms.txt` "Key pages" labels still say "Herbalife ... Price List Australia", which no longer matches the live titles.
- `/products-price-list` is a noindex page staged for compliance review; keep it noindex unless the owner says otherwise.

## Retired `/herbalife-products-australia` address

The page was deleted in commit `f325554`. On 26 Dec 2026 the owner chose to reconnect the address as a redirect, not a page: `next.config.ts` sends it with a temporary (307) redirect to `https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699`. Don't recreate it as a page, and don't add it to the sitemap. Keep the redirect temporary unless the owner asks for a permanent one.

## Shopping links

General "Shop Products" CTAs use `https://weight-loss-shakes.goherbalife.com/Catalog/Home/Index/en-AU`. Never replace a shop link with a direct registration URL, and never reintroduce the removed Register buttons.
