# Living, ranking website addendum

Source: the "master website prompt" addendum supplied by a contributor on 16 Oct 2026, added to Master of All Skills on the same day.

Use it for every **public** website build, relaunch or growth task. Add it to the master website workflow before its RULES.

## Stack adaptations (The developer's rules win on any conflict)

| Addendum says | Apply as |
|---|---|
| SES sending domain | The sending domain of the developer's **Google App Password SMTP** (Gmail or Google Workspace). Configure SPF, DKIM and DMARC for that domain. No AWS SES unless the developer asks. |
| Accessibility testing (axe) in CI | Run axe locally (`@axe-core/playwright` in the existing Playwright suite) and record it with the engine's `check`. **No GitHub CI is added**, per the developer's rule. |
| GA4 server-side tagging, Meta Conversions API, TikTok Events API | **Optional, the developer approves first.** Paid or account-bound services need a decision and `.env.example` entries. Default to free GA4 with Consent Mode v2. |
| Microsoft Clarity "or equivalent" | Clarity is free and is the default. Enable it only behind consent. |
| Daily Firestore backups | Use a scheduled Firestore export (Firebase/GCP) with a documented restore test. Cost is low but not zero, so tell the developer. |
| Staging, preview deploys, one-click rollback | Use Vercel preview deployments and Vercel instant rollback. These already exist on Vercel. |
| Domain lock, registrar 2FA, auto-renew | Owner checklist item. Claude cannot log in to registrars. |

Never guarantee page-one rankings. Target winnable keyword clusters first and expand from there.

Agents surface issues and propose fixes weekly. A human approves content and changes before publication.

## A. Additional audit checks (Stage 1, Phase 2)

- **Backlink profile:** referring domains, authority, top linked pages and PR coverage. State which tool was used.
- **Review footprint:** on-site reviews, Google reviews, Amazon and retailer ratings.
- **Google Business Profile and local presence** (if there is a physical location or retail stockists).
- **Google Merchant Center** and free Shopping listings presence.
- **YouTube channel** and video SEO.
- **E-E-A-T signals:** author bios, expert reviewers, credentials, press, depth of the about page.
- **Site basics:** site search, the 404 page, the accessibility statement, and the quality of the policy pages.
- **Email/SMS flows** observed after signup (welcome, abandoned cart).

## B. Keyword strategy (Stage 1, Phase 4)

- Map every category the brand competes in into keyword clusters:
  - head terms
  - mid-tail
  - long-tail questions
  - comparisons ("X vs Y")
  - "best X for Y"
  - local terms
- Score each cluster by difficulty against our authority. Launch with winnable long-tail and comparison clusters, then climb to head terms.
- Give each cluster one pillar page with supporting articles, internally linked.
- Use programmatic pages where valid (ingredient, use case, location, retailer), but only with unique content. No thin pages.

## C. Technical additions (Stage 2 build)

- **Search consoles:** Google Search Console and Bing Webmaster Tools verified, sitemap submitted, IndexNow enabled.
- **Google Merchant Center** product feed (if selling products).
- **Analytics:** GA4 with Google Consent Mode v2. Server-side tagging, Meta Conversions API and TikTok Events API only with the developer's approval (see adaptations).
- **Behaviour analytics:** Microsoft Clarity or equivalent for heatmaps and session recordings, behind consent.
- **Legal pages and consent:** cookie consent banner, privacy policy, terms, accessibility statement, shipping/returns, CCPA/GDPR compliance. Also the Australian Privacy Act where it applies.
- **Accessibility:** automated axe tests run locally to reduce ADA risk.
- **Email authentication:** SPF, DKIM and DMARC configured for the sending domain.
- **Environments:** staging, preview deploys and one-click rollback (Vercel).
- **Backups:** daily Firestore backups and a documented restore process.
- **Domain security:** domain lock, registrar 2FA, auto-renew.
- **Multi-market:** internationalisation and hreflang if the site serves more than one market.
- **Site search** with tracked queries, which feed content gaps.
- **If replacing an existing site:**
  - a full URL crawl;
  - a 301 redirect map;
  - preserve the pages that rank today;
  - monitor traffic and 404s for 90 days after launch.

## D. Off-site growth plan (new Stage 1 deliverable)

- **Digital PR and backlinks:** 20 target publications, podcasts and roundups, each with a pitch angle.
- **Review generation flow:** post-purchase email/SMS requests, a Google review link, retailer review syndication.
- **Google Business Profile:** setup and weekly posts (if applicable).
- **Creators and affiliates:** content that links back to the site.
- **Retailers and stockists:** their pages link to the brand site.

Research never authorises outreach, spending or publishing. Drafts go to the developer for approval.

## E. Living website operating cadence (also built into agents)

**Weekly**

- Publish 1 to 2 SEO articles or FAQ updates from the keyword map.
- Health agent report: uptime, broken links, 404s, Core Web Vitals, form and email tests.
- Review Search Console: new queries, pages losing clicks, indexing errors.

**Monthly**

- Refresh the top 10 pages: stats, dates, FAQs, internal links.
- Run 1 conversion A/B test (hero, offer, product page layout or checkout).
- Check AI search visibility: does the brand appear in AI answers for 20 tracked category questions? Add answer blocks where it is missing.
- Apply dependency and security updates. Review the Vercel and Firestore error logs.
- Produce a backlink and ranking report against the benchmark competitors.

**Quarterly**

- Re-benchmark fully against the Stage 1 competitors and update the scorecard.
- Run a content gap analysis and plan new pillars.
- Re-check accessibility and legal compliance.
- Test a restore from backup.

## F. Success targets (KPIs)

- Indexed pages and impressions growing month over month.
- Number of keywords ranking in the top 10 and top 3, per cluster.
- Referring domains growing.
- Core Web Vitals passing on mobile for 100% of templates.
- Organic conversion rate and revenue.
- AI search citation rate on the tracked questions.

Report each target with its measured value and source. Never estimate silently.

## G. Action items before the build (owner checklist)

1. Confirm domain ownership, DNS access and the registrar login.
2. Confirm the Google account for Search Console, GA4, Merchant Center and Business Profile.
3. Gather brand assets, product data and approved claims.
4. Assign an owner for weekly content and review approvals.
5. If migrating, export the current URL list and analytics history.

## How the engine uses this file

- **Triage:** build and extend tasks on public sites add the A–G items to the plan as task ids. Each one is adopted, deferred (with a reason) or not applicable.
- **Competitor research:** the D and E benchmarks feed `master-competitor-intelligence`.
- **Verification:** each adopted item needs a real check (Search Console screenshot or API, axe results, a curl of `robots.txt`/`sitemap.xml`, the DMARC DNS record, and so on). A check that has not run is reported as NOT RUN, never PASS.
