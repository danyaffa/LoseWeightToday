import nodemailer from 'nodemailer';
import { ProviderSnapshot, RunRecord, SeoFinding, SeoScoutConfig } from './types';

export function buildOwnerReportEmail(params: {
  run: RunRecord;
  snapshots: ProviderSnapshot[];
  findings: SeoFinding[];
}): { subject: string; text: string; html: string } {
  const modeLabel = params.run.isWeeklyDigest ? 'Weekly Digest' : 'Daily Brief';
  const subject = `[Lose Weight Today SEO Scout] ${modeLabel} (${params.run.localDate}) — ${params.findings.length} findings (${params.run.criticalCount} critical)`;

  const sourceLines = params.snapshots.map(
    (s) => `- ${s.provider.toUpperCase()}: ${s.status}${s.errorCode ? ` (${s.errorCode})` : ''}`
  );

  const findingLines =
    params.findings.length === 0
      ? ['No threshold alerts triggered in this window.']
      : params.findings.slice(0, 20).map(
          (f, idx) =>
            `${idx + 1}. [${f.severity.toUpperCase()}] ${f.title}\n` +
            `   Target: ${f.pageOrQuery}\n` +
            `   Evidence: ${f.evidence}\n` +
            `   Hypothesis: ${f.hypothesis}\n` +
            `   Action: ${f.recommendedAction}` +
            (f.complianceNote ? `\n   Compliance: ${f.complianceNote}` : '')
        );

  const text = [
    `Lose Weight Today — Autonomous SEO Scout (${modeLabel})`,
    `Melbourne Date: ${params.run.localDate} | Run ID: ${params.run.runId}`,
    `Commit: ${params.run.commitSha} | Mode: Read-Only Advisory (No auto-publishing)`,
    '',
    'DATA SOURCE COVERAGE & FRESHNESS:',
    ...sourceLines,
    '',
    'PRIORITIZED FINDINGS & EVIDENCE:',
    ...findingLines,
    '',
    'Note: Search Console positions are averages, not live SERP guarantees. Review all copy against Herbalife & Australian Consumer Law guidelines before approving changes.',
  ].join('\n');

  const htmlFindings =
    params.findings.length === 0
      ? '<p>No threshold alerts triggered in this window.</p>'
      : `<ol>${params.findings
          .slice(0, 20)
          .map(
            (f) =>
              `<li style="margin-bottom:14px;"><strong>[${f.severity.toUpperCase()}] ${f.title}</strong><br/>` +
              `<code>${f.pageOrQuery}</code><br/>` +
              `<em>Evidence:</em> ${f.evidence}<br/>` +
              `<em>Hypothesis:</em> ${f.hypothesis}<br/>` +
              `<em>Recommended Action:</em> ${f.recommendedAction}</li>`
          )
          .join('')}</ol>`;

  const html = `
    <div style="font-family:Arial,sans-serif;max-width:680px;color:#1a202c;line-height:1.5;">
      <h2 style="color:#1b365d;margin-bottom:4px;">Lose Weight Today — SEO Scout ${modeLabel}</h2>
      <p style="color:#4a5568;font-size:13px;margin-top:0;">
        Melbourne Date: <strong>${params.run.localDate}</strong> | Run ID: <code>${params.run.runId}</code>
      </p>
      <h3>Data Source Coverage</h3>
      <ul>${params.snapshots
        .map(
          (s) =>
            `<li><strong>${s.provider.toUpperCase()}</strong>: ${s.status}${
              s.errorCode ? ` (<code>${s.errorCode}</code>)` : ''
            }</li>`
        )
        .join('')}</ul>
      <h3>Prioritized Findings</h3>
      ${htmlFindings}
      <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0;"/>
      <p style="font-size:12px;color:#718096;">
        Read-only research agent. No website content was modified automatically. Verify all proposed edits against Herbalife Independent Distributor rules and Australian Consumer Law.
      </p>
    </div>
  `;

  return { subject, text, html };
}

export async function deliverOwnerReport(
  config: SeoScoutConfig,
  email: { subject: string; text: string; html: string }
): Promise<'sent' | 'skipped' | 'failed'> {
  if (!config.reportEmail || !config.gmailUser || !config.gmailAppPassword) {
    return 'skipped';
  }

  try {
    const transporter = nodemailer.createTransport({
      service: 'gmail',
      auth: {
        user: config.gmailUser,
        pass: config.gmailAppPassword,
      },
    });

    await transporter.sendMail({
      from: `"Lose Weight Today SEO Scout" <${config.gmailUser}>`,
      to: config.reportEmail,
      subject: email.subject,
      text: email.text,
      html: email.html,
    });

    return 'sent';
  } catch {
    return 'failed';
  }
}
