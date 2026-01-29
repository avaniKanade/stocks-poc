import type { StockInfo } from '../api'

function fmtCap(n: number | null | undefined) {
  if (n == null) return '—'
  if (n >= 1e12) return `$${(n / 1e12).toFixed(2)}T`
  if (n >= 1e9) return `$${(n / 1e9).toFixed(2)}B`
  if (n >= 1e6) return `$${(n / 1e6).toFixed(2)}M`
  return `$${n.toLocaleString()}`
}

export function InfoCard({ data }: { data: StockInfo }) {
  return (
    <div className="card info-card">
      <div className="card-head">
        <span className="symbol mono">{data.symbol}</span>
      </div>
      <h3 className="name">{data.name ?? '—'}</h3>
      <div className="info-meta">
        <div><span className="muted">Sector</span> {data.sector ?? '—'}</div>
        <div><span className="muted">Industry</span> {data.industry ?? '—'}</div>
        <div><span className="muted">Market cap</span> <span className="mono">{fmtCap(data.market_cap)}</span></div>
      </div>
    </div>
  )
}
