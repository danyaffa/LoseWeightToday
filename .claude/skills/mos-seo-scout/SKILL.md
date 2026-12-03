---
name: mos-seo-scout
description: Deployable autonomous, read-only SEO & AI visibility monitoring agent blueprint (Next.js App Router + Vercel Cron) for any user website or app.
argument-hint: "<target-repo-path-or-url>"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# SEO Scout (Autonomous Monitoring Blueprint)

Read .claude/mos/policy/core-policy.md first and follow it.

Deploy only into repositories the user owns or is authorised to configure. Unlike interactive `seo-audit` or `seo-geo` checks, `seo-scout` installs a **disabled-by-default (`SEO_SCOUT_ENABLED=false`), read-only cloud monitoring agent** into a target Next.js + Vercel project.

## Measure & Pre-Flight Check
1. Inspect the target repository for existing `app/api/seo-scout/cron/route.ts`, `lib/seo-scout/`, or `vercel.json` cron entries before writing files; never overwrite existing routes or credentials.
2. Verify target framework compatibility (Next.js App Router, Node.js runtime, `nodemailer` dependency) and confirm live production URL (`SEO_SCOUT_SITE_URL`).
3. Run the blueprint installer:
   `bash ".claude/mos/skills/seo-scout/blueprint/install-to-project.sh" <target-repo-path>`
   (If running from source repo: `bash plugin-src/services/seo-scout/blueprint/install-to-project.sh <target-repo-path>`).

## Report (required format)
1. Header: target repository, target URL, UTC timestamp, blueprint version (`1.2.0-mos`), and branch/commit SHA.
2. **Readiness & Security Checklist**: PASS / FAIL / NOT VERIFIED / N/A for:
   - Disabled-by-default switch (`SEO_SCOUT_ENABLED=false`)
   - Constant-time `CRON_SECRET` Bearer auth (`401` on missing/invalid header)
   - SSRF host allowlist & private-IP/redirect protection
   - Read-only provider scopes (GSC `webmasters.readonly`, GA4 `analytics.readonly`, isolated Firestore)
   - Local `tsc --noEmit` & `npm run build` verification
   - Exact-commit Vercel deployment verification (`deployment-check`)
3. Never promise rankings, AI mentions, traffic, sales, legal compliance, or inbox delivery until verified by real run evidence.

## Fix & Activation (only with owner approval)
1. Open a feature branch (`feat/seo-scout-agent`), verify local build, push, and confirm Vercel Preview is GREEN (`deployment-check`) before merging.
2. Configure `CRON_SECRET`, `SEO_SCOUT_SITE_URL`, `SEO_SCOUT_REPORT_EMAIL`, `GMAIL_USER`, and `GMAIL_APP_PASSWORD` in Vercel Production (keep Preview disabled).
3. Smoke-test `401` (unauthenticated) and `200 {"status":"disabled"}` before switching `SEO_SCOUT_ENABLED=true`.

End with the Mission Control block from the core policy, and append a ledger entry when this service installed files, ran checks, or verified deployments.
