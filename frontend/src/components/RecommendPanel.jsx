import { useState } from 'react'
import { api } from '../api'

export default function RecommendPanel({ runId }) {
  const [item, setItem] = useState('')
  const [results, setResults] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const lookup = async (e) => {
    e.preventDefault()
    if (!item.trim() || !runId) return
    setLoading(true)
    setError('')
    setResults(null)
    try {
      const recs = await api.recommend(runId, item.trim(), 5)
      setResults(recs)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-paper2 border border-ink/10 rounded-sm p-4 perf-edge pb-6">
      <h2 className="font-display font-semibold text-sm uppercase tracking-widest text-ink">
        03 — Recommend Cross-Sell
      </h2>
      <p className="text-xs font-mono text-inksoft mt-1">
        Look up what to bundle or shelf next to a given product.
      </p>
      <form onSubmit={lookup} className="flex gap-2 mt-3">
        <input
          value={item}
          onChange={(e) => setItem(e.target.value)}
          placeholder="e.g. bread"
          disabled={!runId}
          className="flex-1 font-mono text-sm border border-ink/20 rounded-sm px-2 py-1.5 bg-paper disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!runId || loading}
          className="font-mono text-xs uppercase tracking-wide bg-ink text-paper px-3 py-2 rounded-sm disabled:opacity-40"
        >
          {loading ? '…' : 'Look Up'}
        </button>
      </form>

      {!runId && (
        <div className="text-[11px] font-mono text-inksoft mt-3">Run an analysis first to enable lookups.</div>
      )}
      {error && <div className="text-[11px] font-mono text-amber mt-3">{error}</div>}

      {results && (
        <ul className="mt-3 space-y-2">
          {results.map((r, i) => (
            <li key={i} className="flex items-center justify-between border-b border-dashed border-rule pb-1.5 font-mono text-xs">
              <span className="text-ink">{r.recommended_with.join(' + ')}</span>
              <span className="text-inksoft">
                conf {(r.confidence * 100).toFixed(0)}% · lift {r.lift.toFixed(2)}x
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
