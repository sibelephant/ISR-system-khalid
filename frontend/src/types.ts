// ── Domain models ──────────────────────────────────────────────────────────────

export interface Paper {
  id: number
  title: string
  authors: string
  year: number
  journal: string
  category: string
  abstract: string
  keywords: string
  citations: number
  score?: number
}

export interface PaperSummary {
  id: number
  title: string
  authors: string
  year: number
  journal: string
  category: string
  citations: number
}

export interface CategoryStat {
  category: string
  cnt: number
}

export interface YearStat {
  year: number
  cnt: number
}

export interface StatsResponse {
  total: number
  year_min: number
  year_max: number
  categories: CategoryStat[]
  years: YearStat[]
}

// ── Search ─────────────────────────────────────────────────────────────────────

export type SearchMode = 'keyword' | 'boolean' | 'ranked'

export interface SearchResponse {
  query: string
  mode: SearchMode
  count: number
  elapsed_ms: number
  results: Paper[]
}

// ── Paper detail ───────────────────────────────────────────────────────────────

export interface PaperDetailResponse {
  paper: Paper
  related: PaperSummary[]
}

// ── Evaluation ─────────────────────────────────────────────────────────────────

export interface QueryMetrics {
  query_id: number
  query_text: string
  retrieved: number
  relevant: number
  p_at_5: number
  p_at_10: number
  recall: number
  f1: number
  ap: number
  ndcg_at_10: number
}

export interface EvalSummary {
  map: number
  mean_p10: number
  mean_p_at_5: number
  mean_recall: number
  mean_f1: number
  mean_ndcg_at_10: number
}

export interface EvalResponse {
  summary: EvalSummary
  queries: QueryMetrics[]
}
