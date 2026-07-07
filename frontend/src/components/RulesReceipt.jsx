import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import Barcode from './Barcode'

function RuleSlip({ rule, index }) {
  const strong = rule.lift >= 2
  return (
    <div className="relative bg-paper border border-ink/15 rounded-sm shadow-sm perf-edge pb-3">
      <div className="px-4 pt-3 pb-2 border-b border-dashed border-rule">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[10px] uppercase tracking-widest text-inksoft">
            Rule #{String(index + 1).padStart(3, '0')}
          </span>
          {strong && (
            <span className="font-mono text-[10px] uppercase tracking-widest bg-ambersoft text-amber px-1.5 py-0.5 rounded-sm">
              High Lift
            </span>
          )}
        </div>
        <div className="font-display text-base font-semibold text-ink mt-1 leading-snug">
          {rule.antecedents.join(' + ')}
          <span className="text-inksoft mx-1.5">→</span>
          {rule.consequents.join(' + ')}
        </div>
      </div>

      <div className="px-4 pt-2 grid grid-cols-3 gap-2 font-mono text-xs">
        <div>
          <div className="text-inksoft uppercase tracking-wide text-[10px]">Support</div>
          <div className="text-ink font-semibold">{(rule.support * 100).toFixed(1)}%</div>
        </div>
        <div>
          <div className="text-inksoft uppercase tracking-wide text-[10px]">Confidence</div>
          <div className="text-ink font-semibold">{(rule.confidence * 100).toFixed(1)}%</div>
        </div>
        <div>
          <div className="text-inksoft uppercase tracking-wide text-[10px]">Lift</div>
          <div className={`font-semibold ${strong ? 'text-amber' : 'text-register'}`}>{rule.lift.toFixed(2)}x</div>
        </div>
      </div>

      <div className="px-4 mt-2">
        <Barcode seed={index * 17 + rule.antecedents.length} />
      </div>
    </div>
  )
}

export default function RulesReceipt({ rules }) {
  if (!rules || rules.length === 0) {
    return (
      <div className="bg-paper2 border border-ink/10 rounded-sm p-8 text-center font-mono text-sm text-inksoft">
        No rules yet — load baskets and run analysis to print the ledger.
      </div>
    )
  }

  const chartData = rules
    .slice(0, 10)
    .map((r) => ({
      name: `${r.antecedents.join('+')}→${r.consequents.join('+')}`,
      lift: Number(r.lift.toFixed(2)),
    }))

  return (
    <div className="space-y-6">
      <div className="bg-paper2 border border-ink/10 rounded-sm p-4">
        <h3 className="font-display font-semibold text-sm uppercase tracking-widest text-ink mb-2">
          Top Rules by Lift
        </h3>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={chartData} layout="vertical" margin={{ left: 10, right: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#C9C4B4" horizontal={false} />
            <XAxis type="number" tick={{ fontFamily: 'IBM Plex Mono', fontSize: 11 }} stroke="#5B5848" />
            <YAxis
              type="category"
              dataKey="name"
              width={170}
              tick={{ fontFamily: 'IBM Plex Mono', fontSize: 10 }}
              stroke="#5B5848"
            />
            <Tooltip
              contentStyle={{ fontFamily: 'IBM Plex Mono', fontSize: 12, background: '#EDEAE0', border: '1px solid #1E1E1A22' }}
            />
            <Bar dataKey="lift" fill="#2F6F4E" radius={[0, 3, 3, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {rules.map((rule, i) => (
          <RuleSlip key={i} rule={rule} index={i} />
        ))}
      </div>
    </div>
  )
}
