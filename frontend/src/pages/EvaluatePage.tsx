import { useState, useEffect } from 'react'
import { fetchEvaluation } from '../api'
import type { EvalResponse, QueryMetrics } from '../types'

function MetricGauge({ value, label, color = 'var(--accent)' }: {
  value: number; label: string; color?: string
}) {
  return (
    <div className="card metric-box">
      <div className="metric-value" style={{ color }}>{(value * 100).toFixed(1)}%</div>
      <div className="metric-label">{label}</div>
      <div className="progress-bar" style={{ marginTop: 10 }}>
        <div className="progress-fill" style={{ width: `${value * 100}%`, background: color }} />
      </div>
    </div>
  )
}

const METRIC_DEFS = [
  { key: 'map',          label: 'MAP',       title: 'Mean Average Precision',
    desc: 'Average of Average Precision across all benchmark queries. Higher = better overall ranking quality.' },
  { key: 'mean_p_at_5', label: 'P@5',       title: 'Mean Precision@5',
    desc: 'On average, what fraction of the top-5 results are relevant.' },
  { key: 'mean_p10',    label: 'P@10',       title: 'Mean Precision@10',
    desc: 'On average, what fraction of the top-10 results are relevant.' },
  { key: 'mean_recall', label: 'Recall',     title: 'Mean Recall',
    desc: 'On average, what fraction of all relevant papers are returned in top-20 results.' },
  { key: 'mean_f1',     label: 'F1',         title: 'Mean F1',
    desc: 'Harmonic mean of P@10 and Recall — balances precision and recall.' },
  { key: 'mean_ndcg_at_10', label: 'nDCG@10', title: 'Mean nDCG@10',
    desc: 'Normalized Discounted Cumulative Gain: rewards relevant results appearing earlier in ranking.' },
]

/* Notion-style muted palette for gauge colors */
const GAUGE_COLORS = [
  'rgb(35, 131, 226)',   /* blue */
  'rgb(144, 101, 176)',  /* purple */
  'rgb(15, 123, 108)',   /* green */
  'rgb(203, 145, 47)',   /* amber */
  'rgb(212, 76, 71)',    /* red */
  'rgb(68, 131, 97)',    /* dark green */
]

export default function EvaluatePage() {
  const [data,    setData]    = useState<EvalResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState<string | null>(null)

  useEffect(() => {
    fetchEvaluation()
      .then(setData)
      .catch(e => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  function metricVal(key: string): number {
    if (!data) return 0
    return (data.summary as unknown as Record<string, number>)[key] ?? 0
  }

  return (
    <div className="page">
      <div className="container">
        <div className="fade-up" style={{ marginBottom: 32 }}>
          <h1 style={{ fontSize: '1.5rem', fontWeight: 700, letterSpacing: '-0.02em', marginBottom: 6,
            color: 'var(--text)' }}>
            📊 IR Evaluation
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', lineHeight: 1.7 }}>
            Live metrics computed over 5 benchmark queries with ground-truth relevance judgements.
          </p>
        </div>

        {loading && (
          <div className="loading-center"><div className="spinner" /><span>Running evaluation…</span></div>
        )}
        {error && <div className="error-banner">{error}</div>}

        {data && (
          <>
            {/* Summary gauges */}
            <div className="fade-up fade-up-1" style={{ display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(140px, 1fr))', gap: 10, marginBottom: 40 }}>
              {METRIC_DEFS.map((m, i) => (
                <MetricGauge key={m.key} value={metricVal(m.key)}
                  label={m.label} color={GAUGE_COLORS[i % GAUGE_COLORS.length]} />
              ))}
            </div>

            {/* Per-query table */}
            <h2 className="section-title fade-up fade-up-2">
              Per-Query Results
            </h2>
            <div className="table-wrap fade-up fade-up-3" style={{ marginBottom: 40 }}>
              <table>
                <thead>
                  <tr>
                    <th>Query</th>
                    <th>Retrieved</th>
                    <th>Relevant</th>
                    <th>P@5</th>
                    <th>P@10</th>
                    <th>Recall</th>
                    <th>F1</th>
                    <th>AP</th>
                    <th>nDCG@10</th>
                  </tr>
                </thead>
                <tbody>
                  {data.queries.map(q => (
                    <QueryRow key={q.query_id} q={q} />
                  ))}
                </tbody>
              </table>
            </div>

            {/* Metric explanations */}
            <h2 className="section-title fade-up fade-up-4">
              Metric Explanations
            </h2>
            <div className="grid-3 fade-up fade-up-4" style={{ marginBottom: 32 }}>
              {METRIC_DEFS.map(m => (
                <div key={m.key} className="card info-card">
                  <div style={{ display: 'flex', justifyContent: 'space-between',
                    alignItems: 'center', marginBottom: 6 }}>
                    <span style={{ fontWeight: 600, fontSize: '0.8125rem' }}>{m.title}</span>
                    <span className="badge badge-accent mono">{m.label}</span>
                  </div>
                  <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', lineHeight: 1.7 }}>
                    {m.desc}
                  </p>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  )
}

function fmt(v: number) { return (v * 100).toFixed(1) + '%' }

function QueryRow({ q }: { q: QueryMetrics }) {
  return (
    <tr>
      <td style={{ maxWidth: 200 }}>
        <div style={{ fontWeight: 500, marginBottom: 2, fontSize: '0.8125rem' }}>#{q.query_id}</div>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{q.query_text}</div>
      </td>
      <td className="mono">{q.retrieved}</td>
      <td className="mono">{q.relevant}</td>
      <td className="mono">{fmt(q.p_at_5)}</td>
      <td className="mono">{fmt(q.p_at_10)}</td>
      <td className="mono">{fmt(q.recall)}</td>
      <td className="mono">{fmt(q.f1)}</td>
      <td className="mono">{fmt(q.ap)}</td>
      <td className="mono">{fmt(q.ndcg_at_10)}</td>
    </tr>
  )
}
