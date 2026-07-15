import { useState, useEffect, useCallback } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { fetchSearch, fetchStats } from '../api'
import type { Paper, SearchMode } from '../types'

const MODES: { value: SearchMode; label: string }[] = [
  { value: 'keyword', label: 'Keyword' },
  { value: 'boolean', label: 'Boolean' },
  { value: 'ranked',  label: 'Ranked'  },
]

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const navigate       = useNavigate()

  const [query,    setQuery]    = useState(searchParams.get('q')        ?? '')
  const [mode,     setMode]     = useState<SearchMode>((searchParams.get('mode') as SearchMode) ?? 'keyword')
  const [category, setCategory] = useState(searchParams.get('category') ?? '')
  const [yearFrom, setYearFrom] = useState(searchParams.get('year_from') ?? '')
  const [yearTo,   setYearTo]   = useState(searchParams.get('year_to')   ?? '')

  const [results,   setResults]   = useState<Paper[]>([])
  const [count,     setCount]     = useState<number | null>(null)
  const [elapsed,   setElapsed]   = useState<number | null>(null)
  const [loading,   setLoading]   = useState(false)
  const [error,     setError]     = useState<string | null>(null)
  const [categories, setCategories] = useState<string[]>([])

  // Load categories for filter dropdown
  useEffect(() => {
    fetchStats().then(s => setCategories(s.categories.map(c => c.category)))
  }, [])

  const runSearch = useCallback(async (q: string) => {
    if (!q.trim()) return
    setLoading(true); setError(null)
    try {
      const data = await fetchSearch({ q, mode, category: category || undefined,
        year_from: yearFrom || undefined, year_to: yearTo || undefined })
      setResults(data.results)
      setCount(data.count)
      setElapsed(data.elapsed_ms)

      // Sync URL
      const p = new URLSearchParams({ q, mode })
      if (category)  p.set('category',  category)
      if (yearFrom)  p.set('year_from', yearFrom)
      if (yearTo)    p.set('year_to',   yearTo)
      navigate(`/search?${p.toString()}`, { replace: true })
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Search failed')
    } finally {
      setLoading(false)
    }
  }, [mode, category, yearFrom, yearTo, navigate])

  // Auto-search if URL has ?q=
  useEffect(() => {
    const q = searchParams.get('q')
    if (q) { setQuery(q); runSearch(q) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    runSearch(query)
  }

  return (
    <div className="page">
      <div className="container">
        <h1 style={{ fontSize: '1.5rem', fontWeight: 700, letterSpacing: '-0.02em',
          marginBottom: 24, color: 'var(--text)' }}>
          🔍 Search Papers
        </h1>

        {/* Search form */}
        <form onSubmit={handleSubmit} style={{ marginBottom: 24 }}>
          <div className="search-bar" style={{ marginBottom: 12 }}>
            <input
              id="search-query"
              className="search-input"
              type="text"
              placeholder='Search papers… e.g. "transformer attention"'
              value={query}
              onChange={e => setQuery(e.target.value)}
            />
            <button type="submit" className="search-btn">
              {loading ? '…' : 'Search'}
            </button>
          </div>

          {/* Mode tabs */}
          <div className="mode-tabs" style={{ marginBottom: 12 }}>
            {MODES.map(m => (
              <button key={m.value} type="button"
                className={`mode-tab ${mode === m.value ? 'active' : ''}`}
                onClick={() => setMode(m.value)}>
                {m.label}
              </button>
            ))}
          </div>

          {/* Filters */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 8 }}>
            <select id="filter-category" className="select" value={category}
              onChange={e => setCategory(e.target.value)}>
              <option value="">All Categories</option>
              {categories.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
            <input id="filter-year-from" className="input" type="number" placeholder="Year from"
              value={yearFrom} onChange={e => setYearFrom(e.target.value)} min={1950} max={2030} />
            <input id="filter-year-to" className="input" type="number" placeholder="Year to"
              value={yearTo} onChange={e => setYearTo(e.target.value)} min={1950} max={2030} />
          </div>
        </form>

        {/* Status bar */}
        {count !== null && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20,
            fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
            <span className="badge badge-green">{count} results</span>
            <span>{elapsed} ms</span>
            <span style={{ marginLeft: 'auto' }}>
              Mode: <span className="badge badge-accent">{mode}</span>
            </span>
          </div>
        )}

        {error && <div className="error-banner" style={{ marginBottom: 16 }}>{error}</div>}

        {/* Results */}
        {loading ? (
          <div className="loading-center"><div className="spinner" /><span>Searching…</span></div>
        ) : results.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            {results.map((paper, i) => (
              <PaperCard key={paper.id} paper={paper} delay={i} />
            ))}
          </div>
        ) : count === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🔍</div>
            <div className="empty-title">No results found</div>
            <p style={{ fontSize: '0.875rem' }}>Try a different query or broaden your filters.</p>
          </div>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">📝</div>
            <div className="empty-title">Start searching</div>
            <p style={{ fontSize: '0.875rem' }}>Enter a query above to find papers.</p>
          </div>
        )}
      </div>
    </div>
  )
}

function PaperCard({ paper, delay }: { paper: Paper; delay: number }) {
  return (
    <Link to={`/paper/${paper.id}`}
      className={`card paper-card fade-up`}
      style={{ animationDelay: `${Math.min(delay * 0.03, 0.25)}s` }}>
      <div className="paper-card-meta">
        <span className="badge badge-accent">{paper.category}</span>
        <span>{paper.year}</span>
        <span style={{ color: 'var(--text-dim)' }}>·</span>
        <span>{paper.authors.split(',')[0]}{paper.authors.includes(',') ? ' et al.' : ''}</span>
        {paper.citations > 0 && (
          <><span style={{ color: 'var(--text-dim)' }}>·</span>
          <span>{paper.citations.toLocaleString()} citations</span></>
        )}
        {paper.score != null && (
          <span className="paper-score">score {paper.score}</span>
        )}
      </div>
      <div className="paper-card-title">{paper.title}</div>
      <div className="paper-card-abstract">{paper.abstract}</div>
      <div className="paper-card-footer">
        {paper.keywords.split(',').slice(0, 4).map(kw => (
          <span key={kw} className="badge badge-dim">{kw.trim()}</span>
        ))}
      </div>
    </Link>
  )
}
