const API = '/api'

async function check(r: Response) {
  if (!r.ok) {
    const j = await r.json().catch(() => ({}))
    throw new Error((j as { error?: string }).error || `HTTP ${r.status}`)
  }
  return r.json()
}

export async function stockPrice(symbol: string) {
  const r = await fetch(`${API}/stock/price?symbol=${encodeURIComponent(symbol)}`)
  return check(r) as Promise<StockPrice>
}

export async function stockInfo(symbol: string) {
  const r = await fetch(`${API}/stock/info?symbol=${encodeURIComponent(symbol)}`)
  return check(r) as Promise<StockInfo>
}

export async function stockHistory(symbol: string, period: string = '1mo') {
  const r = await fetch(`${API}/stock/history?symbol=${encodeURIComponent(symbol)}&period=${encodeURIComponent(period)}`)
  return check(r) as Promise<StockHistory>
}

export async function stockDividends(symbol: string, period: string = '1y') {
  const r = await fetch(`${API}/stock/dividends?symbol=${encodeURIComponent(symbol)}&period=${encodeURIComponent(period)}`)
  return check(r) as Promise<StockDividends>
}

export interface StockPrice {
  symbol: string
  price: number | null
  currency: string
  previous_close?: number | null
  open?: number | null
  day_high?: number | null
  day_low?: number | null
}

export interface StockInfo {
  symbol: string
  name: string | null
  sector: string | null
  industry: string | null
  market_cap: number | null
  currency: string
}

export interface StockHistory {
  symbol: string
  period: string
  data: Array<{
    Date: string
    Open: number
    High: number
    Low: number
    Close: number
    Volume: number
  }>
  error?: string
}

export interface StockDividends {
  symbol: string
  period: string
  dividends: Array< { date: string; amount: number } >
}
