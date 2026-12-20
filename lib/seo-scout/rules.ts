import crypto from 'crypto';
import { AUSTRALIAN_WATCHLIST_QUERIES, containsRestrictedBrandTerm } from './config';
import {
  CrawledPageResult,
  OfficialUpdateItem,
  SearchMetricRow,
  SeoFinding,
} from './types';

function makeFindingId(category: string, key: string): string {
  return crypto.createHash('sha256').update(`${category}:${key}`).digest('hex').slice(0, 16);
}

const COMPLIANCE_GUARDRAIL_NOTE =
  'Before publishing changes, verify compliance with Herbalife Independent Distributor rules, Australian Consumer Law (ACL), and TGA/FSANZ health & nutrition claim standards.';

const RESTRICTED_TERM_NOTE =
  'Not an actionable opportunity: this query contains a Herbalife trademark term. As an Independent Distributor, this site must not be SEO-optimised to rank for Herbalife\'s own brand name. Suppressed instead of recommended — see Open product decisions / compliance config for the restricted-term list.';

export function evaluateTechnicalRules(pages: CrawledPageResult[], retrievedAt: string): SeoFinding[] {
  const findings: SeoFinding[] = [];

  for (const page of pages) {
    if (page.issues.some((i) => i.startsWith('HTTP_') || i === 'NOINDEX_DETECTED' || i.startsWith('CANONICAL_MISMATCH'))) {
      findings.push({
        id: makeFindingId('technical-urgent', page.url),
        category: 'technical',
        severity: 'critical',
        title: 'Urgent indexability or canonical issue detected',
        pageOrQuery: page.url,
        evidence: `HTTP ${page.status}; issues: ${page.issues.join(', ')} (retrieved ${retrievedAt})`,
        hypothesis: 'Search engines may drop or misattribute canonical signals for this URL.',
        recommendedAction: 'Inspect route metadata/redirects in Next.js App Router before deploying a fix.',
        retrievedAt,
        resolutionStatus: 'open',
      });
    } else if (page.issues.length > 0) {
      findings.push({
        id: makeFindingId('technical-hygiene', page.url),
        category: 'technical',
        severity: 'medium',
        title: 'On-page metadata or structured data gap',
        pageOrQuery: page.url,
        evidence: `Detected: ${page.issues.join(', ')} (retrieved ${retrievedAt})`,
        hypothesis: 'Completing title, description, single H1, and Schema.org JSON-LD improves snippet clarity and AI discovery.',
        recommendedAction: 'Review page metadata export and JSON-LD schema.',
        complianceNote: COMPLIANCE_GUARDRAIL_NOTE,
        retrievedAt,
        resolutionStatus: 'open',
      });
    }
  }

  return findings;
}

export function evaluateSearchConsoleRules(
  currentRows: SearchMetricRow[],
  previousRows: SearchMetricRow[],
  retrievedAt: string
): SeoFinding[] {
  const findings: SeoFinding[] = [];
  const prevByQuery = new Map<string, SearchMetricRow>();
  for (const r of previousRows) {
    if (r.query) prevByQuery.set(JSON.stringify([r.query, r.page, r.country, r.device]), r);
  }

  const pagesPerQuery = new Map<string, Set<string>>();
  const suppressedRestrictedQueries = new Set<string>();

  for (const row of currentRows) {
    if (!row.query || row.impressions < 30) continue;

    if (row.page) {
      const set = pagesPerQuery.get(row.query) || new Set<string>();
      set.add(row.page);
      pagesPerQuery.set(row.query, set);
    }

    const isWatchlist = AUSTRALIAN_WATCHLIST_QUERIES.some(
      (w) => w.toLowerCase() === row.query!.toLowerCase()
    );
    const restrictedTerm = containsRestrictedBrandTerm(row.query);

    // Restricted-term queries (e.g. "herbalife ...") are never presented as
    // ranking/CTR opportunities to pursue — doing so would recommend optimising
    // this site's own content to outrank/compete for Herbalife's own trademark,
    // which this distributor site must not do. Tallied below instead of silently
    // dropped, so the digest stays auditable.
    if (restrictedTerm) {
      suppressedRestrictedQueries.add(row.query);
    } else {
      if (row.position >= 4 && row.position <= 10 && row.impressions >= 50) {
        findings.push({
          id: makeFindingId('pos-4-10', `${row.query}:${row.page}`),
          category: 'ranking-opportunity',
          severity: isWatchlist ? 'high' : 'medium',
          title: 'Top-3 ranking opportunity (Positions 4–10)',
          pageOrQuery: `${row.query} -> ${row.page || 'site'}`,
          evidence: `Avg pos ${row.position.toFixed(1)}, ${row.impressions} impressions, ${row.clicks} clicks, CTR ${(row.ctr * 100).toFixed(1)}% (retrieved ${retrievedAt})`,
          hypothesis: 'Strengthening local Australian relevance, FAQ schema, and internal links can push this page into top 3.',
          recommendedAction: 'Audit on-page headings and internal anchor text for this query.',
          complianceNote: COMPLIANCE_GUARDRAIL_NOTE,
          retrievedAt,
          resolutionStatus: 'open',
        });
      }

      if (row.position > 10 && row.position <= 20 && row.impressions >= 50) {
        findings.push({
          id: makeFindingId('pos-11-20', `${row.query}:${row.page}`),
          category: 'ranking-opportunity',
          severity: isWatchlist ? 'high' : 'info',
          title: 'Page-1 breakthrough opportunity (Positions 11–20)',
          pageOrQuery: `${row.query} -> ${row.page || 'site'}`,
          evidence: `Avg pos ${row.position.toFixed(1)}, ${row.impressions} impressions (retrieved ${retrievedAt})`,
          hypothesis: 'Content partially matches Australian buyer/distributor search intent but lacks depth.',
          recommendedAction: 'Expand structured guidance and Australian delivery/consultation details.',
          complianceNote: COMPLIANCE_GUARDRAIL_NOTE,
          retrievedAt,
          resolutionStatus: 'open',
        });
      }

      if (row.position <= 8 && row.impressions >= 150 && row.ctr < 0.015) {
        findings.push({
          id: makeFindingId('weak-ctr', `${row.query}:${row.page}`),
          category: 'ctr-optimization',
          severity: 'medium',
          title: 'High impressions with weak CTR',
          pageOrQuery: `${row.query} -> ${row.page || 'site'}`,
          evidence: `Pos ${row.position.toFixed(1)}, ${row.impressions} impressions, CTR ${(row.ctr * 100).toFixed(2)}% (retrieved ${retrievedAt})`,
          hypothesis: 'Title tag or meta description may not clearly communicate Australian availability or value.',
          recommendedAction: 'Test clearer title & meta description copy with owner approval.',
          complianceNote: COMPLIANCE_GUARDRAIL_NOTE,
          retrievedAt,
          resolutionStatus: 'open',
        });
      }
    }

    const prev = prevByQuery.get(JSON.stringify([row.query, row.page, row.country, row.device]));
    if (prev && prev.impressions >= 50) {
      const posDelta = row.position - prev.position;
      if (posDelta >= 3) {
        findings.push({
          id: makeFindingId('pos-drop', `${row.query}:${row.page}`),
          category: 'ranking-drop',
          severity: 'high',
          title: `Position drop of ${posDelta.toFixed(1)} spots`,
          pageOrQuery: `${row.query} -> ${row.page || 'site'}`,
          evidence: `Moved from pos ${prev.position.toFixed(1)} to ${row.position.toFixed(1)} across comparable periods (retrieved ${retrievedAt})`,
          hypothesis: 'Competitor content update, seasonality, or recent page edit shifted relevance.',
          recommendedAction: restrictedTerm
            ? 'Monitor only — do not adjust copy to chase ranking for this Herbalife trademark term.'
            : 'Review recent commits and SERP intent before making changes.',
          complianceNote: restrictedTerm ? RESTRICTED_TERM_NOTE : undefined,
          retrievedAt,
          resolutionStatus: 'open',
        });
      }

      if (prev.clicks >= 20 && row.clicks < prev.clicks * 0.8) {
        const dropPct = (((prev.clicks - row.clicks) / prev.clicks) * 100).toFixed(0);
        findings.push({
          id: makeFindingId('click-drop', `${row.query}:${row.page}`),
          category: 'traffic-drop',
          severity: 'high',
          title: `Organic clicks down ${dropPct}%`,
          pageOrQuery: `${row.query} -> ${row.page || 'site'}`,
          evidence: `Clicks fell from ${prev.clicks} to ${row.clicks} (retrieved ${retrievedAt})`,
          hypothesis: 'Demand shift, SERP layout change, or ranking slip.',
          recommendedAction: restrictedTerm
            ? 'Monitor only — do not adjust copy to chase ranking for this Herbalife trademark term.'
            : 'Cross-check GSC impressions and technical crawl status.',
          complianceNote: restrictedTerm ? RESTRICTED_TERM_NOTE : undefined,
          retrievedAt,
          resolutionStatus: 'open',
        });
      }
    }
  }

  if (suppressedRestrictedQueries.size > 0) {
    findings.push({
      id: makeFindingId('compliance-restricted', [...suppressedRestrictedQueries].sort().join('|')),
      category: 'compliance-restricted',
      severity: 'info',
      title: `${suppressedRestrictedQueries.size} ranking/CTR finding(s) suppressed for Herbalife trademark compliance`,
      pageOrQuery: [...suppressedRestrictedQueries].slice(0, 10).join(', '),
      evidence: `Queries matched a restricted brand term (retrieved ${retrievedAt}); full query list above, truncated to 10.`,
      hypothesis: 'These are real Search Console rows, but optimising this site to rank for them would mean SEO-targeting Herbalife\'s own trademark — not permitted for an Independent Distributor site.',
      recommendedAction: 'No action. Not an opportunity to pursue. Review RESTRICTED_BRAND_TERMS in lib/seo-scout/config.ts if this list needs updating.',
      complianceNote: RESTRICTED_TERM_NOTE,
      retrievedAt,
      resolutionStatus: 'open',
    });
  }

  for (const [query, pageSet] of pagesPerQuery.entries()) {
    if (pageSet.size > 1) {
      findings.push({
        id: makeFindingId('cannibalization', query),
        category: 'cannibalization',
        severity: 'info',
        title: 'Multiple pages ranking for the same query',
        pageOrQuery: `${query} (${pageSet.size} URLs)`,
        evidence: `URLs: ${[...pageSet].slice(0, 4).join(', ')} (retrieved ${retrievedAt})`,
        hypothesis: 'Overlapping search intent may split internal authority.',
        recommendedAction: 'Review intent separation; do not automatically merge or redirect pages.',
        retrievedAt,
        resolutionStatus: 'open',
      });
    }
  }

  return findings;
}

export function evaluateOfficialUpdates(
  updates: OfficialUpdateItem[],
  retrievedAt: string
): SeoFinding[] {
  const sevenDaysAgo = Date.now() - 7 * 86_400_000;
  return updates
    .filter((u) => {
      const ts = Date.parse(u.publishedAt);
      return !Number.isNaN(ts) && ts >= sevenDaysAgo;
    })
    .map((u) => ({
      id: makeFindingId('official-update', u.url),
      category: 'official-update',
      severity: 'info',
      title: `Recent official search update: ${u.title}`,
      pageOrQuery: u.url,
      evidence: `Source: ${u.source}, published ${u.publishedAt}, retrieved ${retrievedAt}`,
      hypothesis: 'May affect search indexing or ranking volatility; correlation does not prove causation.',
      recommendedAction: 'Monitor ranking stability over the next 7–14 days.',
      retrievedAt,
      resolutionStatus: 'open',
    }));
}
