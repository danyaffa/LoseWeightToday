import { safeFetchText, sanitizeErrorCode, sanitizeUntrustedText } from './security';
import { OfficialUpdateItem, ProviderSnapshot } from './types';

export async function fetchOfficialSearchUpdates(): Promise<{
  snapshot: ProviderSnapshot;
  updates: OfficialUpdateItem[];
}> {
  const retrievedAt = new Date().toISOString();
  const updates: OfficialUpdateItem[] = [];

  try {
    const statusRes = await safeFetchText('https://status.search.google.com/incidents.json', {
      timeoutMs: 7000,
    });

    if (statusRes.status !== 200) throw new Error(`GOOGLE_STATUS_HTTP_${statusRes.status}`);
    {
      const incidents = JSON.parse(statusRes.body) as Array<{
        id: string;
        external_desc?: string;
        uri?: string;
        begin?: string;
      }>;

      for (const item of incidents.slice(0, 5)) {
        updates.push({
          source: 'Google Search Status',
          title: sanitizeUntrustedText(item.external_desc || 'Google Search Incident', 180),
          url: item.uri
            ? `https://status.search.google.com/${item.uri.replace(/^\/+/, '')}`
            : 'https://status.search.google.com/',
          publishedAt: item.begin || retrievedAt,
          retrievedAt,
        });
      }
    }

    return {
      snapshot: {
        provider: 'official-updates',
        property: 'status.search.google.com',
        dateRange: 'latest_5_incidents',
        retrievedAt,
        status: 'ok',
        summary: { count: updates.length },
      },
      updates,
    };
  } catch (err) {
    return {
      snapshot: {
        provider: 'official-updates',
        property: 'status.search.google.com',
        dateRange: 'latest',
        retrievedAt,
        status: 'error',
        errorCode: sanitizeErrorCode(err),
        summary: {},
      },
      updates,
    };
  }
}
