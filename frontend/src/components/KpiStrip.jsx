function Kpi({ label, value, suffix = '' }) {
  return (
    <div className="flex-1 min-w-[140px] border-r border-dashed border-rule last:border-r-0 px-4 py-3">
      <div className="text-[11px] uppercase tracking-widest text-inksoft font-mono">{label}</div>
      <div className="font-display text-2xl font-semibold text-ink mt-1">
        {value}
        <span className="text-sm font-mono text-inksoft ml-1">{suffix}</span>
      </div>
    </div>
  )
}

export default function KpiStrip({ dataset, run }) {
  return (
    <div className="relative bg-paper2 border border-ink/10 rounded-sm overflow-hidden">
      <div className="absolute top-0 left-0 right-0 h-[2px] bg-register/60 overflow-hidden">
        <div className="w-1/3 h-full bg-register scan-line" />
      </div>
      <div className="flex flex-wrap divide-y sm:divide-y-0">
        <Kpi label="Transactions" value={dataset ? dataset.n_transactions.toLocaleString() : '—'} />
        <Kpi label="Unique SKUs" value={dataset ? dataset.n_unique_items.toLocaleString() : '—'} />
        <Kpi label="Frequent Itemsets" value={run ? run.n_frequent_itemsets.toLocaleString() : '—'} />
        <Kpi label="Rules Found" value={run ? run.n_rules.toLocaleString() : '—'} />
        <Kpi label="Mining Time" value={run ? run.duration_ms.toFixed(0) : '—'} suffix="ms" />
      </div>
    </div>
  )
}
