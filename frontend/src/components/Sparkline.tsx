interface SparklineProps {
  data: number[]
  width?: number
  height?: number
  className?: string
  stroke?: string
}

export function Sparkline({ data, width = 120, height = 32, className, stroke = 'var(--accent)' }: SparklineProps) {
  if (!data.length) return null
  const min = Math.min(...data)
  const max = Math.max(...data)
  const range = max - min || 1
  const pad = 2
  const w = width - pad * 2
  const h = height - pad * 2
  const step = data.length > 1 ? w / (data.length - 1) : 0
  const points = data.map((v, i) => {
    const x = pad + i * step
    const y = pad + h - ((v - min) / range) * h
    return `${x},${y}`
  }).join(' ')
  return (
    <svg width={width} height={height} className={className} aria-hidden>
      <polyline
        fill="none"
        stroke={stroke}
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={points}
      />
    </svg>
  )
}
