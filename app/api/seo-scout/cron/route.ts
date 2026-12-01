import { NextRequest, NextResponse } from 'next/server';
import { loadSeoScoutConfig } from '@/lib/seo-scout/config';
import { executeSeoScoutRun } from '@/lib/seo-scout/runner';
import { verifyCronSecretConstantTime } from '@/lib/seo-scout/security';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';
export const maxDuration = 60;

export async function GET(request: NextRequest) {
  const config = loadSeoScoutConfig();
  const authHeader = request.headers.get('authorization');

  if (!verifyCronSecretConstantTime(authHeader, config.cronSecret)) {
    return NextResponse.json({ ok: false, error: 'Unauthorized' }, { status: 401 });
  }

  const result = await executeSeoScoutRun();

  return NextResponse.json(
    {
      ok: result.status !== 'failed',
      runId: result.runId,
      localDate: result.localDate,
      status: result.status,
      findingsCount: result.findingsCount,
      deliveryStatus: result.deliveryStatus || 'skipped',
    },
    { status: result.status === 'failed' ? 500 : 200 }
  );
}
