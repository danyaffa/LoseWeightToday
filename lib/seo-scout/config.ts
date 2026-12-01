import { SeoScoutConfig } from './types';

export const AUSTRALIAN_WATCHLIST_QUERIES: string[] = [
  'Herbalife distributor Melbourne',
  'Herbalife products Melbourne',
  'Herbalife distributor Caulfield',
  'Herbalife products Australia',
  'buy Herbalife products Australia',
  'Herbalife delivery Australia',
  'Herbalife Formula 1 shakes Australia',
  'Herbalife protein powder Australia',
  'Herbalife nutritional supplements',
  'Herbalife sports nutrition Australia',
  'high protein meal replacement shakes',
  'protein shakes for weight management',
  'healthy weight management Australia',
  'Herbalife shake recipes',
  'become a Herbalife Independent Member',
  'Herbalife business opportunity Australia',
  'personalised nutrition coaching Melbourne',
];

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
