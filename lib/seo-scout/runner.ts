import crypto from 'crypto';
import { fetchGa4OrganicSnapshot } from './analytics';
import { runDeterministicAnalysis } from './analyser';
import { fetchBingWebmasterSnapshot } from './bing';
import { inspectApprovedCompetitors } from './competitors';
import { getMelbourneDateContext, loadSeoScoutConfig } from './config';
import { crawlOwnedSite } from './crawler';
import { fetchGoogleSearchConsoleSnapshot } from './google';
import { fetchPageSpeedSnapshot } from './performance';
import { runSeoScoutIntegrityCheck } from './integrityCheck';
import { buildOwnerReportEmail, deliverOwnerReport } from './report';
import { fetchOfficialSearchUpdates } from './search-updates';
import { sanitizeErrorCode } from './security';
import { SeoScoutStorage } from './storage';
import { RunRecord } from './types';

export async function executeSeoScoutRun(): Promise<RunRecord> {
  const config = loadSeoScoutConfig();
  const dateCtx = getMelbourneDateContext();
  const runId = `scout_${dateCtx.localDate}_${crypto.randomBytes(4).toString('hex')}`;

  if (!config.enabled) {
    return {
      runId,
      localDate: dateCtx.localDate,
      isWeeklyDigest: dateCtx.isMonday,
      startedAt: dateCtx.isoTimestamp,
      finishedAt: new Date().toISOString(),
      status: 'disabled',
      sourceStatus: {},
      findingsCount: 0,
      criticalCount: 0,
      configVersion: config.configVersion,
      commitSha: config.commitSha,
    };
  }

  const storage = new SeoScoutStorage(config);
  const leaseAcquired = await storage.acquireDailyLease(dateCtx.localDate, runId);

  if (!leaseAcquired) {
    return {
      runId,
      localDate: dateCtx.localDate,
      isWeeklyDigest: dateCtx.isMonday,
      startedAt: dateCtx.isoTimestamp,
      finishedAt: new Date().toISOString(),
      status: 'completed',
      sourceStatus: { lease: 'already_completed_or_locked' },
      findingsCount: 0,
      criticalCount: 0,
      configVersion: config.configVersion,
      commitSha: config.commitSha,
      deliveryStatus: 'skipped',
    };
  }

  try {
    const [gscCurrent, gscPrevious, bingSnap, ga4Snap, crawlResult, pageSpeedSnap, updatesResult, compResult] =
      await Promise.all([
        fetchGoogleSearchConsoleSnapshot(config, dateCtx.isMonday ? 28 : 7),
        fetchGoogleSearchConsoleSnapshot(config, dateCtx.isMonday ? 28 : 7, dateCtx.isMonday ? 28 : 7),
        fetchBingWebmasterSnapshot(config),
        fetchGa4OrganicSnapshot(config),
        crawlOwnedSite(config),
        fetchPageSpeedSnapshot(config, dateCtx.isMonday),
        fetchOfficialSearchUpdates(),
        inspectApprovedCompetitors(config),
      ]);

    const snapshots = [
      gscCurrent,
      bingSnap,
      ga4Snap,
      crawlResult.snapshot,
      pageSpeedSnap,
      updatesResult.snapshot,
      compResult.snapshot,
    ];

    gscCurrent.summary.previousPeriod = gscPrevious.status === 'ok' ? { dateRange: gscPrevious.dateRange, ...gscPrevious.summary } : { status: gscPrevious.status, reason: gscPrevious.errorCode || gscPrevious.summary.reason };
    const retrievedAt = new Date().toISOString();
    const findings = runDeterministicAnalysis({
      gscCurrent,
      gscPrevious: gscPrevious.status === 'ok' ? gscPrevious : undefined,
      crawledPages: crawlResult.pages,
      officialUpdates: updatesResult.updates,
      retrievedAt,
    });

    const criticalCount = findings.filter((f) => f.severity === 'critical').length;
    const sourceStatus: RunRecord['sourceStatus'] = Object.fromEntries(snapshots.map((s) => [s.provider, s.status]));
    sourceStatus.storage = config.firebaseProjectId && config.firebaseCredentialsJson ? 'configured' : 'skipped: no durable storage or distributed lease';
    sourceStatus.gscPrevious = gscPrevious.status;

    const runRecord: RunRecord = {
      runId,
      localDate: dateCtx.localDate,
      isWeeklyDigest: dateCtx.isMonday,
      startedAt: dateCtx.isoTimestamp,
      finishedAt: retrievedAt,
      status: snapshots.some(s => s.status === 'error' || s.status === 'partial' || (s.status === 'skipped' && (s.provider !== 'pagespeed' || dateCtx.isMonday))) || gscPrevious.status !== 'ok' || !config.firebaseProjectId || !config.firebaseCredentialsJson ? 'partial' : 'completed',
      sourceStatus,
      findingsCount: findings.length,
      criticalCount,
      configVersion: config.configVersion,
      commitSha: config.commitSha,
    };

    const integrityStatus = runSeoScoutIntegrityCheck();
    runRecord.integrityVerified = integrityStatus.verified;
    runRecord.integrityIssues = integrityStatus.issues;

    const emailPayload = buildOwnerReportEmail({ run: runRecord, snapshots, findings, integrityStatus });
    runRecord.deliveryStatus = await deliverOwnerReport(config, emailPayload);

    await storage.persistRunArtifacts({ run: runRecord, snapshots, findings });
    await storage.finalizeLease(dateCtx.localDate, runId, 'completed');

    return runRecord;
  } catch (err) {
    const failedRun: RunRecord = {
      runId,
      localDate: dateCtx.localDate,
      isWeeklyDigest: dateCtx.isMonday,
      startedAt: dateCtx.isoTimestamp,
      finishedAt: new Date().toISOString(),
      status: 'failed',
      sourceStatus: {},
      findingsCount: 0,
      criticalCount: 0,
      sanitizedError: sanitizeErrorCode(err),
      configVersion: config.configVersion,
      commitSha: config.commitSha,
    };
    await storage.finalizeLease(dateCtx.localDate, runId, 'failed');
    return failedRun;
  }
}
