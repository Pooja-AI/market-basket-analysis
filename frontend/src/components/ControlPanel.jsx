import { useRef, useState } from 'react'

function Slider({ label, value, onChange, min, max, step, hint }) {
  return (
    <label className="block">
      <div className="flex items-baseline justify-between font-mono text-xs text-inksoft">
        <span className="uppercase tracking-wider">{label}</span>
        <span className="text-ink font-semibold">{value}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="w-full accent-register mt-1"
      />
      {hint && <div className="text-[10px] text-inksoft/70 font-mono mt-0.5">{hint}</div>}
    </label>
  )
}

export default function ControlPanel({
  onSeedDemo,
  onUploadCsv,
  algorithm,
  setAlgorithm,
  minSupport,
  setMinSupport,
  minConfidence,
  setMinConfidence,
  minLift,
  setMinLift,
  onRunAnalysis,
  loading,
  datasetLoaded,
}) {
  const fileInputRef = useRef(null)
  const [fileName, setFileName] = useState('')

  const handleFile = (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setFileName(file.name)
    const reader = new FileReader()
    reader.onload = (evt) => {
      const text = evt.target.result
      const lines = text.split('\n').map((l) => l.trim()).filter(Boolean)
      const transactions = lines.map((line) => ({
        items: line.split(',').map((i) => i.trim()).filter(Boolean),
      })).filter((t) => t.items.length > 0)
      onUploadCsv(file.name.replace(/\.csv$/i, ''), transactions)
    }
    reader.readAsText(file)
  }

  return (
    <div className="bg-paper2 border border-ink/10 rounded-sm p-4 space-y-5 perf-edge pb-6">
      <div>
        <h2 className="font-display font-semibold text-sm uppercase tracking-widest text-ink">
          01 — Load Baskets
        </h2>
        <p className="text-xs font-mono text-inksoft mt-1">
          One row per transaction, items comma-separated. Or load the synthetic grocery demo.
        </p>
        <div className="flex flex-wrap gap-2 mt-3">
          <button
            onClick={onSeedDemo}
            className="font-mono text-xs uppercase tracking-wide bg-register text-paper px-3 py-2 rounded-sm hover:bg-register/90 transition-colors"
          >
            Load Demo Data
          </button>
          <button
            onClick={() => fileInputRef.current?.click()}
            className="font-mono text-xs uppercase tracking-wide border border-ink/30 text-ink px-3 py-2 rounded-sm hover:bg-ink/5 transition-colors"
          >
            Upload CSV
          </button>
          <input ref={fileInputRef} type="file" accept=".csv,.txt" className="hidden" onChange={handleFile} />
        </div>
        {fileName && <div className="text-[11px] font-mono text-inksoft mt-2">Loaded file: {fileName}</div>}
      </div>

      <div className="border-t border-dashed border-rule pt-4">
        <h2 className="font-display font-semibold text-sm uppercase tracking-widest text-ink">
          02 — Mining Parameters
        </h2>
        <div className="mt-3 space-y-4">
          <label className="block">
            <div className="font-mono text-xs uppercase tracking-wider text-inksoft mb-1">Algorithm</div>
            <select
              value={algorithm}
              onChange={(e) => setAlgorithm(e.target.value)}
              className="w-full font-mono text-sm border border-ink/20 rounded-sm px-2 py-1.5 bg-paper"
            >
              <option value="apriori">Apriori</option>
              <option value="fpgrowth">FP-Growth</option>
            </select>
          </label>

          <Slider
            label="Min Support"
            value={minSupport}
            onChange={setMinSupport}
            min={0.01}
            max={0.5}
            step={0.01}
            hint="Share of baskets containing the itemset"
          />
          <Slider
            label="Min Confidence"
            value={minConfidence}
            onChange={setMinConfidence}
            min={0.05}
            max={1}
            step={0.05}
            hint="P(consequent | antecedent)"
          />
          <Slider
            label="Min Lift"
            value={minLift}
            onChange={setMinLift}
            min={0}
            max={5}
            step={0.1}
            hint="1.0 = no association, higher = stronger"
          />
        </div>

        <button
          onClick={onRunAnalysis}
          disabled={!datasetLoaded || loading}
          className="w-full mt-4 font-mono text-xs uppercase tracking-wide bg-ink text-paper px-3 py-2.5 rounded-sm disabled:opacity-40 disabled:cursor-not-allowed hover:bg-ink/90 transition-colors"
        >
          {loading ? 'Mining Rules…' : 'Run Analysis'}
        </button>
      </div>
    </div>
  )
}
