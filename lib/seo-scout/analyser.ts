import {
  evaluateOfficialUpdates,
  evaluateSearchConsoleRules,
  evaluateTechnicalRules,
} from './rules';
import {
  CrawledPageResult,
  OfficialUpdateItem,
  ProviderSnapshot,
  SeoFinding,
  Severity,
} from './types';

const SEVERITY_RANK: Record<Severity, number> = {
  critical: 4,
  high: 3,
  medium: 2,
  info: 1,
};

export function runDeterministicAnalysis(params: {
  gscCurrent: ProviderSnapshot;
  gscPrevious?: ProviderSnapshot;
  crawledPages: CrawledPageResult[];
  officialUpdates: OfficialUpdateItem[];
  retrievedAt: string;
}): SeoFinding[] {
  const techFindings = evaluateTechnicalRules(params.crawledPages, params.retrievedAt);
  const gscFindings =
    params.gscCurrent.status === 'ok' && params.gscCurrent.rows
      ? evaluateSearchConsoleRules(
          params.gscCurrent.rows,
          params.gscPrevious?.rows || [],
          params.retrievedAt
        )
      : [];
  const updateFindings = evaluateOfficialUpdates(params.officialUpdates, params.retrievedAt);

  const combined = [...techFindings, ...gscFindings, ...updateFindings];
  const deduped = new Map<string, SeoFinding>();
  for (const f of combined) {
    if (!deduped.has(f.id)) {
      deduped.set(f.id, f);
    }
  }

  return [...deduped.values()].sort(
    (a, b) => SEVERITY_RANK[b.severity] - SEVERITY_RANK[a.severity]
  );
}
