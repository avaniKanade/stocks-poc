import { useState, useCallback } from 'react'
import {
  stockPrice,
  stockInfo,
  stockHistory,
  stockDividends,
  type StockPrice as P,
  type StockInfo as I,
  type StockHistory as H,
  type StockDividends as D,
} from './api'
import { SearchBar } from './components/SearchBar'
import { PriceCard } from './components/PriceCard'
import { InfoCard } from './components/InfoCard'
import { HistoryTable } from './components/HistoryTable'
import { DividendsList } from './components/DividendsList'
import './App.css'

export default function App() {
  const [symbol, setSymbol] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [price, setPrice] = useState<P | null>(null)
  const [info, setInfo] = useState<I | null>(null)
  const [history, setHistory] = useState<H | null>(null)
  const [dividends, setDividends] = useState<D | null>(null)
  const [period, setPeriod] = useState('1mo')

  const fetchAll = useCallback(async (sym: string) => {
    const s = sym.trim().toUpperCase()
    if (!s) return
    setLoading(true)
    setError(null)
    setPrice(null)
    setInfo(null)
    setHistory(null)
    setDividends(null)
    setSymbol(s)
    try {
      const [p, i, h, d] = await Promise.all([
        stockPrice(s),
        stockInfo(s),
        stockHistory(s, period),
        stockDividends(s, '1y'),
      ])
      setPrice(p)
      setInfo(i)
      setHistory(h)
      setDividends(d)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }, [period])

  const handleSearch = useCallback((sym: string) => {
    fetchAll(sym)
  }, [fetchAll])

  const historyCloses = history?.data?.map((r) => r.Close) ?? []

  return (
    <div className="app">
      <h1>Stocks</h1>
      <SearchBar onSearch={handleSearch} loading={loading} />
      {error && <div className="error-banner">{error}</div>}
      <div className="period-row">
        <label htmlFor="period">History period</label>
        <select
          id="period"
          value={period}
          onChange={(e) => { setPeriod(e.target.value); if (symbol) fetchAll(symbol); }}
          disabled={loading}
        >
          <option value="5d">5d</option>
          <option value="1mo">1mo</option>
          <option value="3mo">3mo</option>
          <option value="6mo">6mo</option>
          <option value="1y">1y</option>
          <option value="2y">2y</option>
        </select>
      </div>
      {price && (
        <div className="grid-top">
          <PriceCard data={price} historyCloses={historyCloses} />
          {info && <InfoCard data={info} />}
        </div>
      )}
      {history && <HistoryTable data={history} />}
      {dividends && <DividendsList data={dividends} />}
    </div>
  )
}
