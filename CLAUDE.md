# CLAUDE.md — Lose Weight Today

## Tool access limits — check this before asking the owner to do anything manually

**No Vercel API access to this project from this session's Vercel MCP connection.** Confirmed two ways (28 Dec 2026): `list_projects`/`list_teams` return the owner's real account (Dan Leffler, team "Leffler-International-Investment") but zero projects, and a direct `get_project` lookup by name ("loseweighttoday", "LoseWeightToday") returns a genuine 404, not an empty filter. This means **no session can read Vercel env var values, build logs, or deployment status for this project** via that integration. Don't re-attempt this and don't ask the owner "do you have Vercel/GA4 access" again — assume no, and go straight to telling them exactly what to check/paste, in one message, not as a follow-up after they've already done something.

**No Google Analytics Admin API access either** — can't check GA4 Property access management directly.

**Resolved (29 Dec 2026): SEO Scout's GA4 fetch was returning `GA4_HTTP_403`.** Code path: `lib/seo-scout/analytics.ts` → `lib/seo-scout/google-auth.ts`, using a service account (`SEO_SCOUT_GOOGLE_CREDENTIALS` env var, `seo-scout@loseweighttoday-seo.iam.gserviceaccount.com`) to call `analyticsdata.googleapis.com/v1beta/properties/342232727:runReport`. The 403 happened *after* a successful OAuth token exchange, so it was GA4 rejecting the authenticated request, not a credentials bug.

Root cause found: the **Google Analytics Data API was not enabled** on the GCP project `loseweighttoday-seo` — confirmed via Cloud Monitoring showing zero traffic/errors for `analyticsdata.googleapis.com` across the prior 30 days (a disabled API doesn't even register as traffic). The service account's GA4 Property access management entry (Viewer, on property `342232727`) was already correctly set up the whole time — that was never the problem, despite being the more commonly-cited cause for this error. Owner enabled the API in Cloud Console on 29 Dec. Service account key did not need regenerating (it was authenticating fine all along, which is precisely why `GOOGLE_OAUTH_FAILED` was never the error seen — only `GA4_HTTP_403`, downstream of auth).

Not yet reconfirmed by an actual scheduled SEO Scout run since the fix (next daily brief email will show `GA4: ok` if resolved) — check the owner's most recent daily brief before assuming this is fully closed, but don't re-diagnose from scratch; start from "API was the cause, now enabled" and just confirm.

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

## Herbalife compliance complaint received (28 Dec 2026) — Price List wording reverted

Herbalife's own Member Business Practices and Compliance team (MPC, Australia & New Zealand) emailed the owner directly confirming they received a report of a "potential violation of Herbalife's Rules of the Road" (case ref CRE-TYA, dated 30092022 — Herbalife's own reference, not necessarily this site's report date) and said they would investigate and follow up. This is no longer a hypothetical risk the owner was choosing to accept — Herbalife is actively reviewing this exact "Herbalife ... Price List" title pattern described in the section below.

In response, the owner said to turn off "Herbalife Products Price List" wording and replace it with compliant "Nutrition Products Price List" style wording. Applied to all 4 pages that had "Herbalife" combined with "Price List" in their `<title>`/`og:title`/JSON-LD `pageName` (and visible H1, since those mirror the title on these pages):
- `/products-price-list` (noindex) → title/H1 now **"Nutrition Products Price List for Australia"** (was "Herbalife Products & Price List for Australia" / "Herbalife Price List for Australia")
- `/herbalife-weight-loss-enhancers-australia` → **"Weight Loss Enhancers Price List Australia"** (was "Herbalife Weight Loss Enhancers Price List Australia")
- `/herbalife-energy-boosters-australia` → **"Energy Boosters Price List Australia"** (was "Herbalife Energy Boosters Price List Australia")
- `/herbalife-accessories-australia` → **"Accessories Price List Australia"** (was "Herbalife Accessories Price List Australia")

**This supersedes the "owner's informed override" reasoning in the section below for these 4 pages specifically** — that override is no longer in effect for "Herbalife + Price List" title combinations anywhere on the site. Don't reintroduce "Herbalife" next to "Price List" in a title, H1, meta description, or JSON-LD name on any page without the owner explicitly clearing it with Herbalife first.

**Fixed (29 Dec 2026)** — owner said to remove "Herbalife" from these too, "till I get approval":
- Homepage tap-to-call banner heading (`components/HomePageClient.tsx`): now "Australia products price list" / "Independent Distributor – Price List" (was "Herbalife Independent Distributor – Price List")
- Homepage price link labels (`app/page.tsx` `priceLinks`): now "Price List - Independent Distributor" and "Independent Distributor - Price List" (these only render when `VERCEL_ENV === "preview"`, so were never live in production anyway, but fixed regardless)
- `public/llms.txt` "Key pages" labels: "Herbalife" dropped from all 7 Price List lines (e.g. "Herbalife Formula 1 Shakes Price List Australia" → "Formula 1 Shakes Price List Australia")

Don't reintroduce "Herbalife" into any of these three spots without the owner saying Herbalife's approval came through.

Also note: Google's search snippets can lag behind a title fix by days (cached at last crawl) — a stale "Herbalife ..." snippet showing in live Google search results after one of these fixes isn't a sign the fix failed; check the page's actual `<title>` first, then request re-indexing in Search Console if it's genuinely stale.

## Current state of "Price List" wording (updated 26 Dec 2026, superseded same day)

History: in Dec 2026 the owner, after being shown this rule and its risk twice, chose to put "Herbalife ... Price List Australia" wording in the shop pages' `<title>`, `og:title`, meta descriptions and JSON-LD `pageName`. Commit `99a0c57` later replaced those titles with generic compliant wording, pending the owner getting Herbalife's actual approval for the wording.

**Override, later same day:** the owner then supplied specific competitor title lines (from nutrilife.com.au and mylifeherbal.com) and asked for them applied to the equivalent pages. Before doing this, the owner was asked directly, in chat, whether this meant overriding the pending-Herbalife-approval hold above — the owner confirmed ("push to main", repeated after the question was asked a second time) without saying the actual Herbalife approval had come through. Treat this as the owner's explicit, informed decision to accept the compliance risk again (same as the first exception), not as confirmation that Herbalife approved anything. If Herbalife's approval is later confirmed or denied in chat, update this section accordingly.

Live shop-page titles now (also used for `og:title` and JSON-LD `pageName`) — don't change them without the owner raising it again:
- `/herbalife-formula-1-shakes-australia` → "Herbalife Formula 1 Nutritional Shake Mix | Australia"
- `/protein-powder-australia` → "Herbalife Protein Products & Protein Snacks"
- `/vitamins-and-supplements-australia` → "Herbalife Targeted Supplements | Herbalife Australia"
- `/herbalife-weight-management-programs` → "Herbalife Weight Loss Programmes | Herbalife Australia"
- `/herbalife-sports-nutrition` → "Herbalife Sports Nutrition Products"
- `/business-opportunity` → "Herbalife Membership"
- `/products-price-list` (still noindex) → title "Herbalife Products & Price List for Australia", visible H1 "Herbalife Price List for Australia" (deliberately different from the title, both owner-specified)
- `/current-offers` and `/herbalife-delivery-australia` were **not** changed — still "Current Member Offers Australia" / "Nutrition Product Delivery Australia".
- Homepage title is still untouched: `Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne`. The owner was explicitly asked about the competitors' homepage titles ("Herbalife Australia Distributor", "Herbalife Sydney Distributor") and chose not to apply either — don't add either without the owner raising it again, and the Sydney one is the wrong city regardless.

**Now live (as of 26 Dec 2026) — `noindex` removed, added to `sitemap.ts`:**
- `/herbalife-weight-loss-enhancers-australia`
- `/herbalife-energy-boosters-australia`
- `/herbalife-accessories-australia`
- `/herbalife-daily-nutrition-australia`

Before going live, it was flagged to the owner that none of these 4 pages has a category-specific GoHerbalife link — their Shop button points at the generic Programs catalogue (`.../ProductsList/en-AU/699`), same as before, not at a dedicated Weight Loss Enhancers / Energy Boosters / Accessories / Daily Nutrition category. The owner's 26 Dec "correct GoHerbalife links" list (used for the Navbar dropdown) doesn't contain an entry matching any of these 4 names either. The owner was told this directly and explicitly said to go live anyway ("I clicked each of them, checked everyone, and it's okay... go ahead with the links I gave you") — treat this as the owner's confirmed decision that the current generic Shop link is acceptable for these 4 pages, not as evidence that a specific-category link was actually applied. If the owner later wants each page's Shop button pointed at its own specific GoHerbalife category, that's still an open item — ask for the exact link per page rather than guessing one.

Not yet linked from nav/footer/llms.txt — only reachable via their own `relatedLinks` cross-links and the sitemap.

Leftovers from the earlier (Dec 2026, pre-override) exception, status unchanged - don't copy their wording anywhere new without the owner raising it:
- Homepage tap-to-call banner heading (`components/HomePageClient.tsx`): "Australia products price list" / "Herbalife Independent Distributor – Price List".
- Homepage price link labels (`app/page.tsx` `priceLinks`): "Price List - Herbalife Independent Distributor" and "Herbalife Independent Distributor - Price List".
- `public/llms.txt` "Key pages" labels still say "Herbalife ... Price List Australia" in the old wording, which may no longer match the current live titles above - check before relying on it.

## "Buy Herbalife ... Online" wording (added 26 Dec 2026)

Owner asked to add "Buy Herbalife products in Australia Online", "Buy Herbalife in Melbourne Online", and a mention of all Australian states/territories, following the same override pattern as the section above (informed acceptance of the Section 7.2.2 risk, not confirmation Herbalife approved it).

- Homepage (`app/page.tsx`) — **title left untouched** (still locked per the section above). Only `description`/`og:description` were changed to start "Buy Herbalife Products in Australia Online..." and list all 8 states/territories (NSW, VIC, QLD, WA, SA, TAS, ACT, NT).
- `/herbalife-distributors-melbourne` — title, meta description, `og:title`/`og:description`, and the JSON-LD WebPage `name` all changed to "Buy Herbalife in Melbourne Online | Jaffa and Dan Leffler" (title) / matching description. Visible H1 ("Independent Nutrition Members Melbourne") deliberately left unchanged, same title/H1 split pattern as `/products-price-list`. Added one new body paragraph listing all 8 states/territories by full name.
- Owner then explicitly asked for Sydney, Brisbane, Perth and Canberra too. Built 4 new live (indexed, in `sitemap.ts`), cross-linked pages using the existing `ShopLandingPage`/`buildLandingSchema` pattern (same as the other shop pages, not the Melbourne page's bespoke `LocalBusiness` layout, since there is no physical presence in these cities — only `WebPage`/`BreadcrumbList`/`FAQPage` schema, no false local-business claim):
  - `/herbalife-sydney-online` → title/H1 "Buy Herbalife in Sydney Online"
  - `/herbalife-brisbane-online` → title/H1 "Buy Herbalife in Brisbane Online"
  - `/herbalife-perth-online` → title/H1 "Buy Herbalife in Perth Online"
  - `/herbalife-canberra-online` → title/H1 "Buy Herbalife in Canberra Online"
  Each page's copy is honest about being Australia-wide online delivery from the Melbourne base, not a local branch in that city. Not yet linked from nav/footer/`llms.txt` — only cross-linked to each other and to Melbourne/Formula 1 via `relatedLinks`.

Owner then asked whether having more of these pages "hurts" and proposed consolidating the remaining markets into one page instead of building more near-duplicate ones. Agreed this is the better approach — many thin, templated city pages risk being treated as low-value/doorway pages by Google (not just "neutral"), which can hurt the whole site's quality signal, not just those pages. Resolution: kept the 4 dedicated city pages above as-is (already live, each targets its own specific search), and built **one** new consolidated page for everything else instead of adding Adelaide/Hobart/Darwin as more dedicated pages:
- `/herbalife-australia-online` → title/H1 "Buy Herbalife Online Australia-Wide" — names every state/territory and capital (Sydney/NSW, Melbourne/VIC, Brisbane/QLD, Perth/WA, Adelaide/SA, Canberra/ACT, Hobart/TAS, Darwin/NT) in its intro and a dedicated FAQ item, same `ShopLandingPage`/`buildLandingSchema` pattern, no false local-presence claim. Cross-linked from and to the 4 dedicated city pages. In `sitemap.ts`, not in nav/footer.

Don't build separate dedicated pages for Adelaide, Hobart or Darwin without the owner raising it again — the whole point of this page was to cover them without adding more thin duplicates.

## Retired `/herbalife-products-australia` address

The page was deleted in commit `f325554`. On 26 Dec 2026 the owner chose to reconnect the address as a redirect, not a page: `next.config.ts` sends it with a temporary (307) redirect to `https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699`. Don't recreate it as a page, and don't add it to the sitemap. Keep the redirect temporary unless the owner asks for a permanent one.

## Shopping links

General "Shop Products" CTAs use `https://weight-loss-shakes.goherbalife.com/Catalog/Home/Index/en-AU`. Never replace a shop link with a direct registration URL, and never reintroduce the removed Register buttons.
