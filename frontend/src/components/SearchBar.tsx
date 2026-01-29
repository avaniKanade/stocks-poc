import { useState } from 'react'
import type { FormEvent } from 'react'

interface SearchBarProps {
  onSearch: (symbol: string) => void
  loading?: boolean
}

const POPULAR = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA']

export function SearchBar({ onSearch, loading }: SearchBarProps) {
  const [value, setValue] = useState('')

  const submit = (e: FormEvent) => {
    e.preventDefault()
    const s = value.trim().toUpperCase()
    if (s) onSearch(s)
  }

  return (
    <div className="search-bar">
      <form onSubmit={submit}>
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Symbol (e.g. AAPL)"
          className="search-input mono"
          disabled={loading}
          autoFocus
        />
        <button type="submit" className="btn" disabled={loading || !value.trim()}>
          {loading ? '…' : 'Fetch'}
        </button>
      </form>
      <div className="popular">
        {POPULAR.map((s) => (
          <button
            key={s}
            type="button"
            className="chip"
            onClick={() => { setValue(s); onSearch(s); }}
            disabled={loading}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  )
}
