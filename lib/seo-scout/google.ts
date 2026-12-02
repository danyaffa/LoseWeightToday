import { getGoogleAccessToken } from './google-auth';
import { safeFetchText, sanitizeErrorCode } from './security';
import { ProviderSnapshot, SearchMetricRow, SeoScoutConfig } from './types';

function formatDateOffset(daysAgo: number): string {
  const d = new Date(Date.now() - daysAgo * 86_400_000);
  return d.toISOString().slice(0, 10);
}

export async function fetchGoogleSearchConsoleSnapshot(
  config: SeoScoutConfig,
  days = 28,
  offsetDays = 0
): Promise<ProviderSnapshot> {
  const retrievedAt = new Date().toISOString();
  if (!config.gscProperty || !config.googleCredentialsJson) {
    return {
      provider: 'gsc',
      property: config.gscProperty || 'unconfigured',
      dateRange: `last_${days}_days`,
      retrievedAt,
      status: 'skipped',
      summary: { reason: 'GSC credentials or property not configured' },
    };
  }

  try {
    const token = await getGoogleAccessToken(config.googleCredentialsJson, [
      'https://www.googleapis.com/auth/webmasters.readonly',
    ]);

    const endDate = formatDateOffset(3 + offsetDays);
    const startDate = formatDateOffset(3 + offsetDays + days - 1);
    const encodedProp = encodeURIComponent(config.gscProperty);
    const apiUrl = `https://searchconsole.googleapis.com/webmasters/v3/sites/${encodedProp}/searchAnalytics/query`;

    const res = await safeFetchText(apiUrl, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        startDate,
        endDate,
        dimensions: ['query', 'page', 'country', 'device'],
        dimensionFilterGroups: [{ filters: [{ dimension: 'country', operator: 'equals', expression: 'aus' }] }],
        rowLimit: 500,
        dataState: 'final',
      }),
      timeoutMs: 10_000,
    });

    if (res.status !== 200) {
      throw new Error(`GSC_HTTP_${res.status}`);
    }

    const parsed = JSON.parse(res.body) as {
      rows?: Array<{ keys: string[]; clicks: number; impressions: number; ctr: number; position: number }>;
    };

    const rows: SearchMetricRow[] = (parsed.rows || []).map((r) => ({
      query: r.keys[0],
      page: r.keys[1],
      country: r.keys[2],
      device: r.keys[3],
      clicks: r.clicks,
      impressions: r.impressions,
      ctr: r.ctr,
      position: r.position,
    }));

    const totalClicks = rows.reduce((acc, r) => acc + r.clicks, 0);
    const totalImpressions = rows.reduce((acc, r) => acc + r.impressions, 0);

    return {
      provider: 'gsc',
      property: config.gscProperty,
      dateRange: `${startDate}..${endDate}`,
      retrievedAt,
      status: 'ok',
      summary: {
        rowCount: rows.length,
        coverage: 'Australian query/page/device rows only; top 500, not property totals',
        totalClicks,
        totalImpressions,
        avgCtr: totalImpressions > 0 ? totalClicks / totalImpressions : 0,
      },
      rows,
    };
  } catch (err) {
    return {
      provider: 'gsc',
      property: config.gscProperty,
      dateRange: `last_${days}_days`,
      retrievedAt,
      status: 'error',
      errorCode: sanitizeErrorCode(err),
      summary: {},
    };
  }
}
