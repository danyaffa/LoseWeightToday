import { safeFetchText, sanitizeErrorCode } from './security';
import { ProviderSnapshot, SeoScoutConfig } from './types';

export async function fetchBingWebmasterSnapshot(config: SeoScoutConfig): Promise<ProviderSnapshot> {
  const retrievedAt = new Date().toISOString();
  const siteUrl = config.bingSiteUrl || config.siteUrl;

  if (!config.bingClientId || !config.bingClientSecret || !config.bingRefreshToken) {
    return {
      provider: 'bing',
      property: siteUrl,
      dateRange: 'latest',
      retrievedAt,
      status: 'skipped',
      summary: { reason: 'Bing OAuth credentials not configured' },
    };
  }

  try {
    const tokenRes = await safeFetchText('https://www.bing.com/webmasters/oauth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        grant_type: 'refresh_token',
        client_id: config.bingClientId,
        client_secret: config.bingClientSecret,
        refresh_token: config.bingRefreshToken,
      }).toString(),
      timeoutMs: 8000,
    });

    if (tokenRes.status !== 200) {
      throw new Error(`BING_TOKEN_${tokenRes.status}`);
    }

    const { access_token } = JSON.parse(tokenRes.body) as { access_token: string };
    const statsUrl = `https://ssl.bing.com/webmaster/api.svc/json/GetRankAndTrafficStats?siteUrl=${encodeURIComponent(
      siteUrl
    )}`;

    const statsRes = await safeFetchText(statsUrl, {
      headers: { Authorization: `Bearer ${access_token}` },
      timeoutMs: 8000,
    });

    if (statsRes.status !== 200) {
      throw new Error(`BING_STATS_${statsRes.status}`);
    }

    const data = JSON.parse(statsRes.body) as { d?: unknown[] };
    return {
      provider: 'bing',
      property: siteUrl,
      dateRange: 'bing_reported_series',
      retrievedAt,
      status: 'ok',
      summary: {
        dataPoints: Array.isArray(data.d) ? data.d.length : 0,
        latestSample: Array.isArray(data.d) ? data.d.slice(-7) : [],
      },
    };
  } catch (err) {
    return {
      provider: 'bing',
      property: siteUrl,
      dateRange: 'latest',
      retrievedAt,
      status: 'error',
      errorCode: sanitizeErrorCode(err),
      summary: {},
    };
  }
}
