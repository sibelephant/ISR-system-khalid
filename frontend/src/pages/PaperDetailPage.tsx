import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchPaper } from '../api'
import type { Paper, PaperSummary } from '../types'

export default function PaperDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [paper, setPaper]     = useState<Paper | null>(null)
  const [related, setRelated] = useState<PaperSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError]     = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    setLoading(true); setError(null)
    fetchPaper(Number(id))
      .then(data => { setPaper(data.paper); setRelated(data.related) })
      .catch(e => setError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return (
    <div className="page">
      <div className="container loading-center"><div className="spinner" /></div>
    </div>
  )
  if (error) return (
    <div className="page"><div className="container">
      <div className="error-banner">{error}</div>
      <Link to="/search" className="btn btn-ghost" style={{ marginTop: 16 }}>← Back to search</Link>
    </div></div>
  )
  if (!paper) return null

  const keywords = paper.keywords.split(',').map(k => k.trim())

  return (
    <div className="page">
      <div className="container">
        <Link to="/search" style={{ display: 'inline-flex', alignItems: 'center', gap: 4,
          color: 'var(--text-muted)', fontSize: '0.8125rem', marginBottom: 24,
          transition: 'color 0.1s' }}
          className="back-link">
          ← Back to search
        </Link>

        <div className="detail-layout">
          {/* Main content */}
          <div>
            <div style={{ marginBottom: 10, display: 'flex', gap: 6, flexWrap: 'wrap' }}>
              <span className="badge badge-accent">{paper.category}</span>
              <span className="badge badge-dim">{paper.year}</span>
            </div>

            <h1 className="fade-up" style={{ fontSize: 'clamp(1.25rem, 3vw, 1.625rem)',
              fontWeight: 700, letterSpacing: '-0.02em', lineHeight: 1.4, marginBottom: 14,
              color: 'var(--text)' }}>
              {paper.title}
            </h1>

            <div className="fade-up fade-up-1" style={{ display: 'flex', flexWrap: 'wrap',
              gap: 14, marginBottom: 24, fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
              <span>✍️ {paper.authors}</span>
              <span>📚 {paper.journal}</span>
              {paper.citations > 0 && (
                <span>🔗 {paper.citations.toLocaleString()} citations</span>
              )}
            </div>

            <div className="divider" />

            <section className="fade-up fade-up-2">
              <h2 style={{ fontWeight: 600, marginBottom: 12,
                color: 'var(--text-muted)', textTransform: 'uppercase',
                letterSpacing: '0.06em', fontSize: '0.6875rem' }}>Abstract</h2>
              <p style={{ lineHeight: 1.8, fontSize: '0.9375rem', color: 'var(--text)' }}>
                {paper.abstract}
              </p>
            </section>

            <div className="divider" />

            <section className="fade-up fade-up-3">
              <h2 style={{ fontSize: '0.6875rem', fontWeight: 600, marginBottom: 10,
                color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Keywords
              </h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {keywords.map(k => (
                  <Link key={k} to={`/search?q=${encodeURIComponent(k)}`}
                    className="badge badge-accent" style={{ cursor: 'pointer', transition: 'opacity 0.1s' }}>
                    {k}
                  </Link>
                ))}
              </div>
            </section>
          </div>

          {/* Sidebar */}
          <aside className="fade-up fade-up-2">
            {/* Metrics card */}
            <div className="card" style={{ padding: '20px', marginBottom: 20 }}>
              <div style={{ fontSize: '0.6875rem', fontWeight: 600, color: 'var(--text-muted)',
                textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 14 }}>
                Paper Metrics
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                {[
                  { label: 'Year',       value: String(paper.year) },
                  { label: 'Citations',  value: paper.citations.toLocaleString() },
                  { label: 'Category',   value: paper.category },
                  { label: 'Journal',    value: paper.journal },
                ].map(m => (
                  <div key={m.label} className="sidebar-stat">
                    <div className="sidebar-stat-label">{m.label}</div>
                    <div className="sidebar-stat-value">{m.value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Related papers */}
            {related.length > 0 && (
              <div className="card" style={{ padding: '20px' }}>
                <div style={{ fontSize: '0.6875rem', fontWeight: 600, color: 'var(--text-muted)',
                  textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 14 }}>
                  Related Papers
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {related.map(r => (
                    <Link key={r.id} to={`/paper/${r.id}`} className="related-paper">
                      <div style={{ fontSize: '0.8125rem', fontWeight: 500, marginBottom: 4,
                        lineHeight: 1.4, color: 'var(--text)' }}>{r.title}</div>
                      <div style={{ fontSize: '0.6875rem', color: 'var(--text-muted)' }}>
                        {r.year} · {r.citations.toLocaleString()} citations
                      </div>
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </aside>
        </div>
      </div>
    </div>
  )
}
