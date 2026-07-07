import { useState } from 'react'
import { api } from './api'
import ControlPanel from './components/ControlPanel'
import KpiStrip from './components/KpiStrip'
import RulesReceipt from './components/RulesReceipt'
import RecommendPanel from './components/RecommendPanel'

export default function App() {
  const [dataset, setDataset] = useState(null)
  const [run, setRun] = useState(null)
  const [rules, setRules] = useState([])
  const [algorithm, setAlgorithm] = useState('apriori')
  const [minSupport, setMinSupport] = useState(0.05)
  const [minConfidence, setMinConfidence] = useState(0.3)
  const [minLift, setMinLift] = useState(1)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSeedDemo = async () => {
    setError('')
    try {
      const ds = await api.seedDemo(500)
      setDataset(ds)
      setRun(null)
      setRules([])
    } catch (err) {
      setError(err.message)
    }
  }

  const handleUploadCsv = async (name, transactions) => {
    setError('')
    if (transactions.length === 0) {
      setError('No valid rows found in that file.')
      return
    }
    try {
      const ds = await api.uploadDataset(name, transactions)
      setDataset(ds)
      setRun(null)
      setRules([])
    } catch (err) {
      setError(err.message)
    }
  }

  const handleRunAnalysis = async () => {
    if (!dataset) return
    setLoading(true)
    setError('')
    try {
      const result = await api.analyze({
        datasetId: dataset.dataset_id,
        algorithm,
        minSupport,
        minConfidence,
        minLift,
      })
      setRun(result)
      setRules(result.top_rules)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper text-ink font-mono">
      <header className="border-b border-ink/10 px-6 py-5">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div>
            <div className="font-mono text-[11px] uppercase tracking-[0.25em] text-inksoft">
              Retail Analytics — No. 001
            </div>
            <h1 className="font-display text-2xl sm:text-3xl font-bold text-ink mt-0.5">
              Basket / Ledger
            </h1>
          </div>
          <div className="text-right hidden sm:block">
            <div className="font-mono text-[11px] text-inksoft uppercase tracking-widest">Engine</div>
            <div className="font-mono text-sm text-ink">Apriori · FP-Growth</div>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-6 space-y-6">
        <KpiStrip dataset={dataset} run={run} />

        {error && (
          <div className="bg-ambersoft border border-amber/30 text-amber font-mono text-xs px-4 py-3 rounded-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6 items-start">
          <div className="space-y-6">
            <ControlPanel
              onSeedDemo={handleSeedDemo}
              onUploadCsv={handleUploadCsv}
              algorithm={algorithm}
              setAlgorithm={setAlgorithm}
              minSupport={minSupport}
              setMinSupport={setMinSupport}
              minConfidence={minConfidence}
              setMinConfidence={setMinConfidence}
              minLift={minLift}
              setMinLift={setMinLift}
              onRunAnalysis={handleRunAnalysis}
              loading={loading}
              datasetLoaded={!!dataset}
            />
            <RecommendPanel runId={run?.run_id} />
          </div>

          <RulesReceipt rules={rules} />
        </div>
      </main>

      <footer className="max-w-6xl mx-auto px-6 py-8 text-[11px] font-mono text-inksoft/70">
        Market Basket Analysis · FastAPI + Apriori/FP-Growth (mlxtend) · PostgreSQL · Redis · MLflow
      </footer>
    </div>
  )
}
