// Self-check run on every SEO Scout cron execution, right after
// runDeterministicAnalysis produces findings. Exercises the deterministic
// rule functions against known fixtures - same idea as a unit test, but run
// inline since this repo's package.json has no "test" script and nothing
// runs it in CI. It never changes a finding or a rule; it only proves the
// rules still behave as documented, for a "Scout Verified" line in the
// owner's digest email.

import { containsRestrictedBrandTerm } from './config';
import { evaluateSearchConsoleRules } from './rules';
import { SearchMetricRow } from './types';

function assertEqual(actual: unknown, expected: unknown, label: string, issues: string[]) {
  const a = JSON.stringify(actual);
  const e = JSON.stringify(expected);
  if (a !== e) issues.push(`${label}: expected ${e}, got ${a}`);
}

function row(query: string, position: number, impressions: number, ctr: number, clicks = 1): SearchMetricRow {
  return { query, page: 'https://www.loseweighttoday.com.au/', country: 'AU', device: 'MOBILE', clicks, impressions, ctr, position };
}

/** Pure, fixture-based invariant checks. Returns an issue list (empty = all passed). */
export function checkSeoScoutInvariants(): string[] {
  const issues: string[] = [];
  const retrievedAt = new Date(0).toISOString();

  assertEqual(containsRestrictedBrandTerm('Herbalife Australia'), 'herbalife', "'Herbalife Australia' is flagged as a restricted trademark term", issues);
  assertEqual(containsRestrictedBrandTerm('protein shakes for weight management'), null, 'a generic, non-branded query is not flagged', issues);

  const rows = [
    row('herbalife australia', 6, 80, 0.02),
    row('herbalife', 6, 80, 0.02),
    row('protein shakes for weight management', 6, 80, 0.02),
  ];
  const findings = evaluateSearchConsoleRules(rows, [], retrievedAt);

  const opportunityTargets = findings.filter((f) => f.category === 'ranking-opportunity').map((f) => f.pageOrQuery);
  assertEqual(
    opportunityTargets.some((t) => t.toLowerCase().startsWith('herbalife')),
    false,
    'a Herbalife-trademark query never produces a ranking-opportunity finding',
    issues,
  );
  assertEqual(
    opportunityTargets.some((t) => t.toLowerCase().startsWith('protein shakes')),
    true,
    'a legitimate, non-branded query still produces a ranking-opportunity finding',
    issues,
  );

  const suppressionRollup = findings.find((f) => f.category === 'compliance-restricted');
  assertEqual(!!suppressionRollup, true, 'suppressed Herbalife-trademark queries are rolled up into one compliance finding, not silently dropped', issues);

  return issues;
}

export type SeoScoutIntegrityStatus = { verified: boolean; checkedAt: string; issues: string[] };

/** Runs the invariant check. Never throws - a bad fixture result is reported, not crashed on. */
export function runSeoScoutIntegrityCheck(): SeoScoutIntegrityStatus {
  let issues: string[];
  try {
    issues = checkSeoScoutInvariants();
  } catch (error) {
    issues = [`integrity check threw: ${error instanceof Error ? error.message : 'unknown error'}`];
  }
  if (issues.length > 0) console.error('seo-scout-integrity-check-failed', { issues });
  return { verified: issues.length === 0, checkedAt: new Date().toISOString(), issues };
}
