import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { fetchStats } from '../api'
import type { StatsResponse } from '../types'

const CATEGORY_ICONS: Record<string, string> = {
  'Machine Learning':    '🧠',
  'NLP':                 '💬',
  'Databases':           '🗄️',
  'Computer Vision':     '👁️',
  'Algorithms':          '⚙️',
}

export default function HomePage() {
  const [query, setQuery] = useState('')
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    fetchStats()
      .then(setStats)
      .finally(() => setLoading(false))
  }, [])

  function handleSearch(e: React.FormEvent) {
    e.preventDefault()
    if (query.trim()) navigate(`/search?q=${encodeURIComponent(query.trim())}`)
  }

  return (
    <div className="page">
      {/* Hero */}
      <section style={{ textAlign: 'center', padding: '60px 0 48px' }}>
        <div className="container fade-up">
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginBottom: 16,
            padding: '4px 12px', borderRadius: 'var(--radius)', background: 'var(--blue-bg)',
            fontSize: '0.8125rem', color: 'var(--accent)', fontWeight: 500 }}>
            📄 Information Storage &amp; Retrieval System
          </div>
          <h1 style={{ fontSize: 'clamp(1.75rem, 4vw, 2.5rem)', fontWeight: 700,
            letterSpacing: '-0.03em', lineHeight: 1.2, marginBottom: 16, color: 'var(--text)' }}>
            Discover Research Papers
          </h1>
          <p style={{ fontSize: '0.9375rem', color: 'var(--text-muted)', maxWidth: 480, margin: '0 auto 32px',
            lineHeight: 1.7 }}>
            Search 50 landmark papers across ML, NLP, CV, Databases &amp; Algorithms
            using keyword, boolean, or TF-IDF ranked retrieval.
          </p>

          <form onSubmit={handleSearch} style={{ maxWidth: 560, margin: '0 auto' }}>
            <div className="search-bar">
              <input
                id="hero-search"
                className="search-input"
                type="text"
                placeholder='Try "neural network" or "machine learning AND deep"…'
                value={query}
                onChange={e => setQuery(e.target.value)}
                autoFocus
              />
              <button type="submit" className="search-btn">
                Search
              </button>
            </div>
          </form>

          <div style={{ display: 'flex', gap: 6, justifyContent: 'center', marginTop: 12, flexWrap: 'wrap' }}>
            {['neural network', 'database indexing', 'transformer', 'sorting algorithm'].map(t => (
              <button key={t} className="btn btn-ghost btn-sm"
                onClick={() => navigate(`/search?q=${encodeURIComponent(t)}`)}>
                {t}
              </button>
            ))}
          </div>
        </div>
      </section>

      <div className="container">
        {/* Stats */}
        {loading ? (
          <div className="loading-center"><div className="spinner" /></div>
        ) : stats ? (
          <>
            <div className="grid-4 fade-up fade-up-1" style={{ marginBottom: 40 }}>
              {[
                { value: stats.total,                    label: 'Research Papers' },
                { value: stats.categories.length,        label: 'Categories' },
                { value: `${stats.year_min}–${stats.year_max}`, label: 'Year Range' },
                { value: '3',                            label: 'Search Modes' },
              ].map(s => (
                <div key={s.label} className="card stat-card">
                  <div className="stat-value">{s.value}</div>
                  <div className="stat-label">{s.label}</div>
                </div>
              ))}
            </div>

            {/* Categories */}
            <h2 className="section-title fade-up fade-up-2">
              Browse by Category
            </h2>
            <div className="grid-3 fade-up fade-up-3" style={{ marginBottom: 48 }}>
              {stats.categories.map(cat => (
                <button
                  key={cat.category}
                  className="category-card"
                  onClick={() => navigate(`/search?category=${encodeURIComponent(cat.category)}`)}
                >
                  <span style={{ fontSize: '1.5rem' }}>{CATEGORY_ICONS[cat.category] ?? '📄'}</span>
                  <div>
                    <div style={{ fontWeight: 600, marginBottom: 2, fontSize: '0.875rem' }}>{cat.category}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{cat.cnt} papers</div>
                  </div>
                </button>
              ))}
            </div>

            {/* Search modes info */}
            <h2 className="section-title fade-up fade-up-4">
              Search Modes
            </h2>
            <div className="grid-3 fade-up fade-up-4">
              {[
                { icon: '🔍', name: 'Keyword', desc: 'LIKE-based search across title, abstract, keywords and authors. Results ordered by citation count.' },
                { icon: '🔀', name: 'Boolean', desc: 'Compose queries with AND, OR, NOT operators for precise inclusion/exclusion control.' },
                { icon: '📊', name: 'Ranked',  desc: 'TF-IDF scoring: title 3×, keyword 2×, abstract 1×, plus log-citation boost.' },
              ].map(m => (
                <div key={m.name} className="card info-card">
                  <div style={{ fontSize: '1.25rem', marginBottom: 10 }}>{m.icon}</div>
                  <div style={{ fontWeight: 600, marginBottom: 6, fontSize: '0.875rem' }}>{m.name}</div>
                  <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', lineHeight: 1.7 }}>{m.desc}</div>
                </div>
              ))}
            </div>
          </>
        ) : null}
      </div>
    </div>
  )
}
