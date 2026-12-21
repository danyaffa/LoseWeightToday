import { SeoScoutConfig } from './types';

// Generic, non-branded Australian search intent worth prioritising. Deliberately
// excludes the Herbalife trademark itself — see RESTRICTED_BRAND_TERMS below for
// why "Herbalife ..." queries are handled as a compliance case, not an opportunity.
export const AUSTRALIAN_WATCHLIST_QUERIES: string[] = [
  'high protein meal replacement shakes',
  'protein shakes for weight management',
  'healthy weight management Australia',
  'personalised nutrition coaching Melbourne',
  'meal replacement shake delivery Australia',
  'protein shake recipes Australia',
];

// Trademarked/brand terms this site must not be optimised to rank for. As a
// Herbalife Independent Distributor, the site may truthfully describe and sell
// genuine Herbalife product, but SEO-targeting the company's own trademark
// (title tags, meta copy, on-page optimisation aimed at outranking Herbalife's
// own channels or other distributors for the brand name itself) is a distributor
// Rules of Conduct / trademark-use matter, not an organic "opportunity" to chase.
// Case-insensitive, substring match against the query text.
//
// NOTE: this list reflects the generally-documented restriction in direct-selling
// distributor agreements against targeting the parent brand's own trademark in
// paid/organic search. It has not been checked against Herbalife's current,
// non-public Rules of Conduct text (distributor back-office only, not reachable
// from here) — if that document specifies additional or different restricted
// terms, update this list to match it.
export const RESTRICTED_BRAND_TERMS: string[] = [
  'herbalife',
];

export function containsRestrictedBrandTerm(text: string | undefined | null): string | null {
  if (!text) return null;
  const lower = text.toLowerCase();
  for (const term of RESTRICTED_BRAND_TERMS) {
    if (lower.includes(term.toLowerCase())) return term;
  }
  return null;
}

export function loadSeoScoutConfig(): SeoScoutConfig {
  const siteUrl = (process.env.SEO_SCOUT_SITE_URL || 'https://www.loseweighttoday.com.au').replace(/\/+$/, '');
  const competitorsRaw = process.env.SEO_SCOUT_APPROVED_COMPETITORS || '';
  const approvedCompetitors = competitorsRaw
    .split(',')
    .map((u) => u.trim())
    .filter((u) => u.startsWith('https://'));

  return {
    enabled: process.env.SEO_SCOUT_ENABLED === 'true',
    cronSecret: process.env.CRON_SECRET || '',
    siteUrl,
    reportEmail: process.env.SEO_SCOUT_REPORT_EMAIL || '',
    gscProperty: process.env.SEO_SCOUT_GSC_PROPERTY,
    googleCredentialsJson: process.env.SEO_SCOUT_GOOGLE_CREDENTIALS,
    ga4PropertyId: process.env.SEO_SCOUT_GA4_PROPERTY_ID,
    firebaseProjectId: process.env.SEO_SCOUT_FIREBASE_PROJECT_ID,
    firebaseCredentialsJson: process.env.SEO_SCOUT_FIREBASE_CREDENTIALS,
    bingSiteUrl: process.env.SEO_SCOUT_BING_SITE_URL || siteUrl,
    bingClientId: process.env.SEO_SCOUT_BING_CLIENT_ID,
    bingClientSecret: process.env.SEO_SCOUT_BING_CLIENT_SECRET,
    bingRefreshToken: process.env.SEO_SCOUT_BING_REFRESH_TOKEN,
    pageSpeedApiKey: process.env.SEO_SCOUT_PAGESPEED_API_KEY,
    approvedCompetitors,
    gmailUser: process.env.GMAIL_USER,
    gmailAppPassword: process.env.GMAIL_APP_PASSWORD,
    commitSha: process.env.VERCEL_GIT_COMMIT_SHA || 'local-dev',
    configVersion: '1.1.0',
  };
}

export function getMelbourneDateContext(now = new Date()): {
  localDate: string;
  isMonday: boolean;
  isoTimestamp: string;
} {
  const formatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Australia/Melbourne',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  });
  const weekdayFormatter = new Intl.DateTimeFormat('en-US', {
    timeZone: 'Australia/Melbourne',
    weekday: 'short',
  });

  return {
    localDate: formatter.format(now),
    isMonday: weekdayFormatter.format(now) === 'Mon',
    isoTimestamp: now.toISOString(),
  };
}
