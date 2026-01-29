import type { StockPrice } from '../api'
import { Sparkline } from './Sparkline'

interface PriceCardProps {
  data: StockPrice
  historyCloses?: number[]
}

function fmt(n: number | null | undefined, decimals = 2) {
  if (n == null) return '—'
  return n.toLocaleString(undefined, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
}

export function PriceCard({ data, historyCloses }: PriceCardProps) {
  const price = data.price ?? data.previous_close
  const prev = data.previous_close
  const pct = price != null && prev != null && prev > 0
    ? ((price - prev) / prev) * 100
    : null

  return (
    <div className="card price-card">
      <div className="card-head">
        <span className="symbol mono">{data.symbol}</span>
        <span className="currency muted">{data.currency}</span>
      </div>
      <div className="price-row">
        <span className="price mono">{fmt(price)}</span>
        {pct != null && (
          <span className={`pct mono ${pct >= 0 ? 'up' : 'down'}`}>
            {pct >= 0 ? '+' : ''}{pct.toFixed(2)}%
          </span>
        )}
      </div>
      {historyCloses && historyCloses.length > 0 && (
        <div className="spark-wrap">
          <Sparkline data={historyCloses} width={160} height={40} />
        </div>
      )}
      <div className="price-meta">
        <div><span className="muted">Open</span> <span className="mono">{fmt(data.open)}</span></div>
        <div><span className="muted">High</span> <span className="mono">{fmt(data.day_high)}</span></div>
        <div><span className="muted">Low</span> <span className="mono">{fmt(data.day_low)}</span></div>
        <div><span className="muted">Prev close</span> <span className="mono">{fmt(prev)}</span></div>
      </div>
    </div>
  )
}
