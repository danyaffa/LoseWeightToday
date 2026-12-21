export type Severity = 'critical' | 'high' | 'medium' | 'info';

export type FindingCategory =
  | 'technical'
  | 'ranking-opportunity'
  | 'ranking-drop'
  | 'traffic-drop'
  | 'ctr-optimization'
  | 'cannibalization'
  | 'performance'
  | 'official-update'
  | 'competitor-gap'
  | 'compliance-restricted';

export interface SeoScoutConfig {
  enabled: boolean;
  cronSecret: string;
  siteUrl: string;
  reportEmail: string;
  gscProperty?: string;
  googleCredentialsJson?: string;
  ga4PropertyId?: string;
  firebaseProjectId?: string;
  firebaseCredentialsJson?: string;
  bingSiteUrl?: string;
  bingClientId?: string;
  bingClientSecret?: string;
  bingRefreshToken?: string;
  pageSpeedApiKey?: string;
  approvedCompetitors: string[];
  gmailUser?: string;
  gmailAppPassword?: string;
  commitSha: string;
  configVersion: string;
}

export interface SearchMetricRow {
  query?: string;
  page?: string;
  country?: string;
  device?: string;
  date?: string;
  clicks: number;
  impressions: number;
  ctr: number;
  position: number;
}

export interface ProviderSnapshot {
  provider: 'gsc' | 'bing' | 'ga4' | 'crawler' | 'pagespeed' | 'official-updates' | 'competitors';
  property: string;
  dateRange: string;
  retrievedAt: string;
  status: 'ok' | 'partial' | 'skipped' | 'error';
  errorCode?: string;
  summary: Record<string, unknown>;
  rows?: SearchMetricRow[];
}

export interface CrawledPageResult {
  url: string;
  status: number;
  redirectChain: string[];
  title: string;
  metaDescription: string;
  canonical: string;
  robotsMeta: string;
  h1Count: number;
  h1Text: string;
  hasJsonLd: boolean;
  internalLinksCount: number;
  responseTimeMs: number;
  issues: string[];
}

export interface OfficialUpdateItem {
  source: 'Google Search Status' | 'Google Search Central' | 'Bing Webmaster';
  title: string;
  url: string;
  publishedAt: string;
  retrievedAt: string;
}

export interface SeoFinding {
  id: string;
  category: FindingCategory;
  severity: Severity;
  title: string;
  pageOrQuery: string;
  evidence: string;
  hypothesis: string;
  recommendedAction: string;
  complianceNote?: string;
  retrievedAt: string;
  firstSeen?: string;
  lastSeen?: string;
  resolutionStatus: 'open' | 'resolved';
}

export interface RunRecord {
  runId: string;
  localDate: string;
  isWeeklyDigest: boolean;
  startedAt: string;
  finishedAt?: string;
  status: 'running' | 'completed' | 'partial' | 'failed' | 'disabled';
  sourceStatus: Record<string, string>;
  findingsCount: number;
  criticalCount: number;
  sanitizedError?: string;
  configVersion: string;
  commitSha: string;
  deliveryStatus?: 'sent' | 'skipped' | 'failed';
  integrityVerified?: boolean;
  integrityIssues?: string[];
}
