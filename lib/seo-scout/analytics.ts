import { getGoogleAccessToken } from './google-auth';
import { safeFetchText, sanitizeErrorCode } from './security';
import { ProviderSnapshot, SeoScoutConfig } from './types';

export async function fetchGa4OrganicSnapshot(config: SeoScoutConfig): Promise<ProviderSnapshot> {
  const retrievedAt = new Date().toISOString();
  if (!config.ga4PropertyId || !config.googleCredentialsJson) {
    return {
      provider: 'ga4',
      property: config.ga4PropertyId || 'unconfigured',
      dateRange: 'last_28_days',
      retrievedAt,
      status: 'skipped',
      summary: { reason: 'GA4 property or credentials not configured' },
    };
  }

  try {
    const token = await getGoogleAccessToken(config.googleCredentialsJson, [
      'https://www.googleapis.com/auth/analytics.readonly',
    ]);

    const apiUrl = `https://analyticsdata.googleapis.com/v1beta/properties/${encodeURIComponent(
      config.ga4PropertyId
    )}:runReport`;

    const res = await safeFetchText(apiUrl, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        dateRanges: [{ startDate: '28daysAgo', endDate: 'yesterday' }],
        dimensions: [{ name: 'sessionDefaultChannelGroup' }],
        metrics: [{ name: 'sessions' }, { name: 'engagedSessions' }],
        dimensionFilter: {
          filter: {
            fieldName: 'sessionDefaultChannelGroup',
            stringFilter: { matchType: 'EXACT', value: 'Organic Search' },
          },
        },
      }),
      timeoutMs: 8000,
    });

    if (res.status !== 200) {
      throw new Error(`GA4_HTTP_${res.status}`);
    }

    const parsed = JSON.parse(res.body) as {
      rows?: Array<{ metricValues: Array<{ value: string }> }>;
    };
    const metrics = parsed.rows?.[0]?.metricValues || [];
    const organicSessions = Number(metrics[0]?.value || 0);
    const engagedSessions = Number(metrics[1]?.value || 0);

    return {
      provider: 'ga4',
      property: config.ga4PropertyId,
      dateRange: '28daysAgo..yesterday',
      retrievedAt,
      status: 'ok',
      summary: {
        organicSessions,
        engagedSessions,
      },
    };
  } catch (err) {
    return {
      provider: 'ga4',
      property: config.ga4PropertyId,
      dateRange: 'last_28_days',
      retrievedAt,
      status: 'error',
      errorCode: sanitizeErrorCode(err),
      summary: {},
    };
  }
}
