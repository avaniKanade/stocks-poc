import type { StockDividends } from '../api'

function fmtDate(s: string) {
  try {
    const d = new Date(s)
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
  } catch {
    return s
  }
}

export function DividendsList({ data }: { data: StockDividends }) {
  const divs = data.dividends ?? []
  if (divs.length === 0) {
    return (
      <div className="card">
        <div className="card-head">
          <span className="symbol mono">{data.symbol}</span>
          <span className="muted">Dividends · {data.period}</span>
        </div>
        <p className="muted empty">No dividend data.</p>
      </div>
    )
  }

  return (
    <div className="card dividends-card">
      <div className="card-head">
        <span className="symbol mono">{data.symbol}</span>
        <span className="muted">Dividends · {data.period}</span>
      </div>
      <ul className="dividends-list">
        {divs.map((d, i) => (
          <li key={i}>
            <span className="date">{fmtDate(d.date)}</span>
            <span className="amount mono">${d.amount.toFixed(2)}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
