// Formatting helpers. Numbers are displayed, never re-derived: the ledger is the source.

export function isNum(value) {
  return typeof value === 'number' && Number.isFinite(value)
}

export function fmtNum(value, digits = 4) {
  if (!isNum(value)) return '—'
  if (value === 0) return '0'
  const abs = Math.abs(value)
  if (abs >= 1e5 || abs < 1e-3) return value.toExponential(2)
  return Number(value.toPrecision(digits)).toString()
}

export function fmtP(value) {
  if (!isNum(value)) return '—'
  if (value === 0) return '0'
  if (value < 1e-3) return value.toExponential(2)
  return value.toFixed(3)
}

export function fmtPct(value) {
  if (!isNum(value)) return '—'
  return `${Math.round(value * 100)}%`
}

export function fmtDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleString(undefined, {
    year: 'numeric',
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  })
}

export function shortDigest(digest, length = 12) {
  if (!digest) return '—'
  const text = String(digest)
  const [algo, hex] = text.includes(':') ? text.split(':', 2) : ['', text]
  if (hex.length <= length) return text
  return `${algo ? `${algo}:` : ''}${hex.slice(0, length)}…`
}

export function label(value) {
  if (value === null || value === undefined || value === '') return '—'
  return String(value).replace(/_/g, ' ')
}

export const DIRECTION_SYMBOL = { greater: '>', less: '<' }

export function directionText(item) {
  const symbol = DIRECTION_SYMBOL[item?.direction] ?? item?.direction ?? '?'
  return `${item?.treatment ?? '?'} ${symbol} ${item?.comparator ?? '?'}`
}

export function killRule(criterion) {
  if (criterion?.rule) return criterion.rule
  if (criterion?.prediction_id) return `${criterion.prediction_id} is refuted`
  if (criterion?.arm && criterion?.metric && criterion?.op) {
    return `mean(${criterion.arm}, ${criterion.metric}) ${criterion.op} ${criterion.value}`
  }
  return '—'
}

export function prettyJson(value) {
  try {
    return JSON.stringify(value, null, 2)
  } catch {
    return String(value)
  }
}
