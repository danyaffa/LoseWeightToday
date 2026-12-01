import { safeFetchText, sanitizeErrorCode } from './security';
import { ProviderSnapshot, SeoScoutConfig } from './types';

export async function fetchPageSpeedSnapshot(
  config: SeoScoutConfig,
  shouldRun: boolean
): Promise<ProviderSnapshot> {
  const retrievedAt = new Date().toISOString();
  if (!shouldRun) {
    return {
      provider: 'pagespeed',
      property: config.siteUrl,
      dateRange: 'weekly_schedule',
      retrievedAt,
      status: 'skipped',
      summary: { reason: 'PageSpeed runs on Monday weekly digest to conserve quota' },
    };
  }

  try {
    const params = new URLSearchParams({
      url: config.siteUrl,
      strategy: 'mobile',
      category: 'performance',
    });
    if (config.pageSpeedApiKey) {
      params.set('key', config.pageSpeedApiKey);
    }

    const res = await safeFetchText(
      `https://www.googleapis.com/pagespeedonline/v5/runPagespeed?${params.toString()}`,
      { timeoutMs: 15_000, maxBytes: 2_000_000 }
    );

    if (res.status !== 200) {
      throw new Error(`PAGESPEED_HTTP_${res.status}`);
    }

    const json = JSON.parse(res.body) as {
      lighthouseResult?: {
        categories?: { performance?: { score?: number } };
        audits?: Record<string, { displayValue?: string }>;
      };
      loadingExperience?: { overall_category?: string };
    };

    const labScore = Math.round((json.lighthouseResult?.categories?.performance?.score || 0) * 100);
    const lcpLab = json.lighthouseResult?.audits?.['largest-contentful-paint']?.displayValue || 'N/A';
    const clsLab = json.lighthouseResult?.audits?.['cumulative-layout-shift']?.displayValue || 'N/A';
    const cruxFieldStatus = json.loadingExperience?.overall_category || 'NO_FIELD_DATA';

    return {
      provider: 'pagespeed',
      property: config.siteUrl,
      dateRange: 'point_in_time_mobile',
      retrievedAt,
      status: 'ok',
      summary: {
        labPerformanceScore: labScore,
        labLcp: lcpLab,
        labCls: clsLab,
        cruxRealWorldFieldCategory: cruxFieldStatus,
      },
    };
  } catch (err) {
    return {
      provider: 'pagespeed',
      property: config.siteUrl,
      dateRange: 'point_in_time_mobile',
      retrievedAt,
      status: 'error',
      errorCode: sanitizeErrorCode(err),
      summary: {},
    };
  }
}
