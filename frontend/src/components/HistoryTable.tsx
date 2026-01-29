import type { StockHistory } from '../api'

function fmtDate(s: string) {
  try {
    const d = new Date(s)
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
  } catch {
    return s
  }
}

function fmt(n: number) {
  return n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

export function HistoryTable({ data }: { data: StockHistory }) {
  const rows = data.data ?? []
  if (rows.length === 0) {
    return (
      <div className="card">
        <div className="card-head">
          <span className="symbol mono">{data.symbol}</span>
          <span className="muted">History · {data.period}</span>
        </div>
        <p className="muted empty">{data.error ?? 'No history data.'}</p>
      </div>
    )
  }

  return (
    <div className="card history-card">
      <div className="card-head">
        <span className="symbol mono">{data.symbol}</span>
        <span className="muted">History · {data.period}</span>
      </div>
      <div className="table-wrap">
        <table className="history-table">
          <thead>
            <tr>
              <th>Date</th>
              <th className="num">Open</th>
              <th className="num">High</th>
              <th className="num">Low</th>
              <th className="num">Close</th>
              <th className="num">Volume</th>
            </tr>
          </thead>
          <tbody>
            {[...rows].reverse().map((r, i) => (
              <tr key={i}>
                <td>{fmtDate(r.Date)}</td>
                <td className="num mono">{fmt(r.Open)}</td>
                <td className="num mono">{fmt(r.High)}</td>
                <td className="num mono">{fmt(r.Low)}</td>
                <td className="num mono">{fmt(r.Close)}</td>
                <td className="num mono">{r.Volume.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
