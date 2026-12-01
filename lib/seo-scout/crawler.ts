import { safeFetchText, sanitizeErrorCode, sanitizeUntrustedText } from './security';
import { CrawledPageResult, ProviderSnapshot, SeoScoutConfig } from './types';

function extractTag(html: string, regex: RegExp): string {
  const match = html.match(regex);
  return match?.[1] ? sanitizeUntrustedText(match[1], 300) : '';
}

export async function crawlOwnedSite(
  config: SeoScoutConfig
): Promise<{ snapshot: ProviderSnapshot; pages: CrawledPageResult[] }> {
  const retrievedAt = new Date().toISOString();
  const baseHost = new URL(config.siteUrl).hostname;
  const pages: CrawledPageResult[] = [];

  try {
    const robotsRes = await safeFetchText(`${config.siteUrl}/robots.txt`, { timeoutMs: 6000 });
    const llmsRes = await safeFetchText(`${config.siteUrl}/llms.txt`, { timeoutMs: 6000 });
    const sitemapRes = await safeFetchText(`${config.siteUrl}/sitemap.xml`, { timeoutMs: 8000 });

    const locMatches = [...sitemapRes.body.matchAll(/<loc>([^<]+)<\/loc>/gi)]
      .map((m) => m[1].trim())
      .filter((u) => {
        try {
          return new URL(u).hostname === baseHost;
        } catch {
          return false;
        }
      })
      .slice(0, 25);

    const urlsToInspect = locMatches.length > 0 ? locMatches : [config.siteUrl];

    for (const url of urlsToInspect) {
      const pageRes = await safeFetchText(url, { timeoutMs: 8000, maxBytes: 1_000_000 });
      const html = pageRes.body;
      const title = extractTag(html, /<title[^>]*>([\s\S]*?)<\/title>/i);
      const metaDescription = extractTag(
        html,
        /<meta[^>]+name=["']description["'][^>]+content=["']([^"']*)["']/i
      );
      const canonical = extractTag(
        html,
        /<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']*)["']/i
      );
      const robotsMeta = extractTag(
        html,
        /<meta[^>]+name=["']robots["'][^>]+content=["']([^"']*)["']/i
      );
      const h1Matches = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)];
      const h1Text = h1Matches[0]?.[1] ? sanitizeUntrustedText(h1Matches[0][1], 180) : '';
      const hasJsonLd = /<script[^>]+type=["']application\/ld\+json["']/i.test(html);
      const internalLinksCount = [...html.matchAll(/<a[^>]+href=["'](\/[^"']*|https:\/\/www\.loseweighttoday\.com\.au[^"']*)["']/gi)].length;

      const issues: string[] = [];
      if (pageRes.status >= 400) issues.push(`HTTP_${pageRes.status}`);
      if (/noindex/i.test(robotsMeta)) issues.push('NOINDEX_DETECTED');
      if (!title || title.length < 15) issues.push('MISSING_OR_SHORT_TITLE');
      if (!metaDescription || metaDescription.length < 50) issues.push('MISSING_OR_SHORT_DESCRIPTION');
      if (!canonical) issues.push('MISSING_CANONICAL');
      if (canonical && canonical.replace(/\/+$/, '') !== url.replace(/\/+$/, '')) {
        issues.push(`CANONICAL_MISMATCH:${canonical}`);
      }
      if (h1Matches.length !== 1) issues.push(`H1_COUNT_${h1Matches.length}`);
      if (!hasJsonLd) issues.push('MISSING_JSON_LD');

      pages.push({
        url,
        status: pageRes.status,
        redirectChain: pageRes.redirectChain,
        title,
        metaDescription,
        canonical,
        robotsMeta,
        h1Count: h1Matches.length,
        h1Text,
        hasJsonLd,
        internalLinksCount,
        responseTimeMs: pageRes.elapsedMs,
        issues,
      });
    }

    return {
      snapshot: {
        provider: 'crawler',
        property: config.siteUrl,
        dateRange: 'point_in_time',
        retrievedAt,
        status: 'ok',
        summary: {
          robotsStatus: robotsRes.status,
          llmsTxtStatus: llmsRes.status,
          sitemapStatus: sitemapRes.status,
          crawledCount: pages.length,
          pagesWithIssues: pages.filter((p) => p.issues.length > 0).length,
        },
      },
      pages,
    };
  } catch (err) {
    return {
      snapshot: {
        provider: 'crawler',
        property: config.siteUrl,
        dateRange: 'point_in_time',
        retrievedAt,
        status: 'error',
        errorCode: sanitizeErrorCode(err),
        summary: {},
      },
      pages,
    };
  }
}
