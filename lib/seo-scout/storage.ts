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

  private leaseVersions = new Map<string, string>();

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

    let version: string | undefined;
    if (existing.status !== 200 && existing.status !== 404) throw new Error('FIRESTORE_LEASE_READ_' + existing.status);
    if (existing.status === 200) {
      const parsed = JSON.parse(existing.body) as {
        updateTime?: string;
        fields?: { status?: { stringValue?: string }; expiresAtMs?: { doubleValue?: number } };
      };
      version = parsed.updateTime;
      if (!version) throw new Error('FIRESTORE_LEASE_VERSION_MISSING');
      const status = parsed.fields?.status?.stringValue;
      const expiresAtMs = parsed.fields?.expiresAtMs?.doubleValue || 0;

      if (status === 'completed') return false;
      if (status === 'running' && expiresAtMs > Date.now()) return false;
    }

    const precondition = version ? 'currentDocument.updateTime=' + encodeURIComponent(version) : 'currentDocument.exists=false';
    const writeRes = await safeFetchText(docUrl + '?' + precondition, {
      method: 'PATCH',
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

    if (writeRes.status === 409 || writeRes.status === 412) return false;
    if (writeRes.status !== 200 && writeRes.status !== 201) throw new Error('FIRESTORE_LEASE_WRITE_' + writeRes.status);
    const updateTime = (JSON.parse(writeRes.body) as { updateTime?: string }).updateTime;
    if (!updateTime) throw new Error('FIRESTORE_LEASE_VERSION_MISSING');
    this.leaseVersions.set(runId, updateTime);
    return true;
  }

  async finalizeLease(localDate: string, runId: string, status: 'completed' | 'failed'): Promise<void> {
    if (!this.isConfigured()) return;
    const token = await this.getToken();
    const docUrl = `${firestoreBaseUrl(this.config.firebaseProjectId!)}/seo_scout_leases/${localDate}`;

    const version = this.leaseVersions.get(runId);
    if (!version) throw new Error('FIRESTORE_LEASE_NOT_OWNED');
    const res = await safeFetchText(docUrl + '?currentDocument.updateTime=' + encodeURIComponent(version), {
      method: 'PATCH',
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
    if (res.status !== 200) throw new Error('FIRESTORE_LEASE_FINALIZE_' + res.status);
    this.leaseVersions.delete(runId);
  }

  async persistRunArtifacts(params: {
    run: RunRecord;
    snapshots: ProviderSnapshot[];
    findings: SeoFinding[];
  }): Promise<void> {
    if (!this.isConfigured()) return;
    const token = await this.getToken();
    const base = firestoreBaseUrl(this.config.firebaseProjectId!);

    const runWrite = await safeFetchText(`${base}/seo_scout_runs/${params.run.runId}`, {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ fields: toFirestoreFields(params.run as unknown as Record<string, unknown>) }),
      timeoutMs: 6000,
    });

    if (runWrite.status !== 200) throw new Error('FIRESTORE_RUN_WRITE_' + runWrite.status);
    for (const snap of params.snapshots) {
      if (snap.status === 'ok' || snap.status === 'partial') {
        const snapId = `${params.run.localDate}_${snap.provider}`;
        const snapWrite = await safeFetchText(`${base}/seo_scout_snapshots/${snapId}`, {
          method: 'PATCH',
          headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({
            fields: toFirestoreFields({
              provider: snap.provider,
              property: snap.property,
              dateRange: snap.dateRange,
              retrievedAt: snap.retrievedAt,
              status: snap.status,
              summary: snap.summary,
              rows: snap.rows,
            }),
          }),
          timeoutMs: 6000,
        });
        if (snapWrite.status !== 200) throw new Error('FIRESTORE_SNAPSHOT_WRITE_' + snapWrite.status);
      }
    }

    for (const finding of params.findings.slice(0, 50)) {
      const findingWrite = await safeFetchText(`${base}/seo_scout_findings/${finding.id}`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          fields: toFirestoreFields({
            ...finding,
            lastSeen: params.run.startedAt,
          }),
        }),
        timeoutMs: 6000,
      });
      if (findingWrite.status !== 200) throw new Error('FIRESTORE_FINDING_WRITE_' + findingWrite.status);
    }
  }
}
