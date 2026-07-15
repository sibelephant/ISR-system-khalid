/**
 * api.ts — thin typed wrappers over the Flask JSON API.
 * All requests go through Vite's /api proxy → http://localhost:5000.
 */
import type {
  StatsResponse,
  SearchMode,
  SearchResponse,
  PaperDetailResponse,
  EvalResponse,
} from './types'

const BASE = '/api'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`API ${res.status}: ${text}`)
  }
  return res.json() as Promise<T>
}

// ── Papers ─────────────────────────────────────────────────────────────────────

export const fetchStats = () =>
  get<StatsResponse>('/papers/stats')

export const fetchPaper = (id: number) =>
  get<PaperDetailResponse>(`/papers/${id}`)

// ── Search ─────────────────────────────────────────────────────────────────────

export interface SearchParams {
  q: string
  mode?: SearchMode
  category?: string
  year_from?: string
  year_to?: string
}

export function fetchSearch(params: SearchParams): Promise<SearchResponse> {
  const qs = new URLSearchParams()
  qs.set('q', params.q)
  if (params.mode)      qs.set('mode',      params.mode)
  if (params.category)  qs.set('category',  params.category)
  if (params.year_from) qs.set('year_from', params.year_from)
  if (params.year_to)   qs.set('year_to',   params.year_to)
  return get<SearchResponse>(`/search/?${qs.toString()}`)
}

// ── Evaluation ─────────────────────────────────────────────────────────────────

export const fetchEvaluation = () =>
  get<EvalResponse>('/evaluate/')
