import { getGoogleAccessToken } from './google-auth';
import { safeFetchText } from './security';
import { ProviderSnapshot, RunRecord, SeoFinding, SeoScoutConfig } from './types';

function firestoreBaseUrl(projectId: string): string {
  return `https://firestore.googleapis.com/v1/projects/${encodeURIComponent(
    projectId
  )}/databases/(default)/documents`;
}

function toFirestoreFields(obj: Record<string, unknown>): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null) continue;
    if (typeof v === 'string') fields[k] = { stringValue: v };
    else if (typeof v === 'number') fields[k] = { doubleValue: v };
    else if (typeof v === 'boolean') fields[k] = { booleanValue: v };
    else fields[k] = { stringValue: JSON.stringify(v) };
  }
  return fields;
}

export class SeoScoutStorage {
  constructor(private config: SeoScoutConfig) {}

  private isConfigured(): boolean {
    return Boolean(this.config.firebaseProjectId && this.config.firebaseCredentialsJson);
  }

  private async getToken(): Promise<string> {
    return getGoogleAccessToken(this.config.firebaseCredentialsJson!, [
      'https://www.googleapis.com/auth/datastore',
    ]);
  }

  async acquireDailyLease(localDate: string, runId: string): Promise<boolean> {
    if (!this.isConfigured()) return true;

    const token = await this.getToken();
    const docUrl = `${firestoreBaseUrl(this.config.firebaseProjectId!)}/seo_scout_leases/${localDate}`;

    const existing = await safeFetchText(docUrl, {
      headers: { Authorization: `Bearer ${token}` },
      timeoutMs: 6000,
    });

    if (existing.status === 200) {
      const parsed = JSON.parse(existing.body) as {
        fields?: { status?: { stringValue?: string }; expiresAtMs?: { doubleValue?: number } };
      };
      const status = parsed.fields?.status?.stringValue;
      const expiresAtMs = parsed.fields?.expiresAtMs?.doubleValue || 0;

      if (status === 'completed') return false;
      if (status === 'running' && expiresAtMs > Date.now()) return false;
    }

    const writeRes = await safeFetchText(docUrl, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        fields: toFirestoreFields({
          runId,
          localDate,
          status: 'running',
          expiresAtMs: Date.now() + 10 * 60_000,
        }),
      }),
      timeoutMs: 6000,
    });

    return writeRes.status === 200 || writeRes.status === 201;
  }

  async finalizeLease(localDate: string, runId: string, status: 'completed' | 'failed'): Promise<void> {
    if (!this.isConfigured()) return;
    const token = await this.getToken();
    const docUrl = `${firestoreBaseUrl(this.config.firebaseProjectId!)}/seo_scout_leases/${localDate}`;

    await safeFetchText(docUrl, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        fields: toFirestoreFields({
          runId,
          localDate,
          status,
          expiresAtMs: 0,
        }),
      }),
      timeoutMs: 6000,
    });
  }

  async persistRunArtifacts(params: {
    run: RunRecord;
    snapshots: ProviderSnapshot[];
    findings: SeoFinding[];
  }): Promise<void> {
    if (!this.isConfigured()) return;
    const token = await this.getToken();
    const base = firestoreBaseUrl(this.config.firebaseProjectId!);

    await safeFetchText(`${base}/seo_scout_runs/${params.run.runId}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ fields: toFirestoreFields(params.run as unknown as Record<string, unknown>) }),
      timeoutMs: 6000,
    });

    for (const snap of params.snapshots) {
      if (snap.status === 'ok' || snap.status === 'partial') {
        const snapId = `${params.run.localDate}_${snap.provider}`;
        await safeFetchText(`${base}/seo_scout_snapshots/${snapId}`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({
            fields: toFirestoreFields({
              provider: snap.provider,
              property: snap.property,
              dateRange: snap.dateRange,
              retrievedAt: snap.retrievedAt,
              status: snap.status,
              summary: snap.summary,
            }),
          }),
          timeoutMs: 6000,
        });
      }
    }

    for (const finding of params.findings.slice(0, 50)) {
      await safeFetchText(`${base}/seo_scout_findings/${finding.id}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          fields: toFirestoreFields({
            ...finding,
            lastSeen: params.run.startedAt,
          }),
        }),
        timeoutMs: 6000,
      });
    }
  }
}
