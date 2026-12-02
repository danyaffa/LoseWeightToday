import { safeFetchText, sanitizeErrorCode, sanitizeUntrustedText } from './security';
import { ProviderSnapshot, SeoScoutConfig } from './types';

export interface CompetitorPageSummary {
  url: string;
  status: number;
  title: string;
  h1: string;
  wordCountEstimate: number;
}

export async function inspectApprovedCompetitors(
  config: SeoScoutConfig
): Promise<{ snapshot: ProviderSnapshot; competitors: CompetitorPageSummary[] }> {
  const retrievedAt = new Date().toISOString();
  if (!config.approvedCompetitors.length) {
    return {
      snapshot: {
        provider: 'competitors',
        property: 'none',
        dateRange: 'point_in_time',
        retrievedAt,
        status: 'skipped',
        summary: {
          reason: 'No owner-approved competitor URLs configured; manual review recommended',
        },
      },
      competitors: [],
    };
  }

  const allowedHosts = config.approvedCompetitors.map((u) => new URL(u).hostname);
  const competitors: CompetitorPageSummary[] = [];

  try {
    for (const url of config.approvedCompetitors.slice(0, 5)) {
      const res = await safeFetchText(url, {
        timeoutMs: 7000,
        maxBytes: 800_000,
        extraAllowedHosts: allowedHosts,
      });
      const titleMatch = res.body.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
      const h1Match = res.body.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i);
      const textOnly = sanitizeUntrustedText(res.body, 25_000);

      competitors.push({
        url,
        status: res.status,
        title: titleMatch?.[1] ? sanitizeUntrustedText(titleMatch[1], 160) : '',
        h1: h1Match?.[1] ? sanitizeUntrustedText(h1Match[1], 160) : '',
        wordCountEstimate: textOnly ? textOnly.split(/\s+/).length : 0,
      });
    }

    return {
      snapshot: {
        provider: 'competitors',
        property: allowedHosts.join(','),
        dateRange: 'point_in_time',
        retrievedAt,
        status: competitors.some(c => c.status !== 200) ? 'partial' : 'ok',
        summary: { inspectedCount: competitors.length, pages: competitors },
      },
      competitors,
    };
  } catch (err) {
    return {
      snapshot: {
        provider: 'competitors',
        property: allowedHosts.join(','),
        dateRange: 'point_in_time',
        retrievedAt,
        status: 'error',
        errorCode: sanitizeErrorCode(err),
        summary: {},
      },
      competitors,
    };
  }
}
