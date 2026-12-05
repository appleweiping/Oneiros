import { useState } from 'react'
import { fmtNum, label, shortDigest } from '../format.js'

const VERDICT_TONE = {
  corroborated: 'good',
  refuted: 'bad',
  inconclusive: 'warn',
  missing: 'muted',
}

const OUTCOME_TONE = {
  corroborated: 'good',
  partially_corroborated: 'warn',
  not_corroborated: 'warn',
  falsified: 'bad',
  no_results: 'muted',
}

const KILL_TONE = { tripped: 'bad', not_tripped: 'good', undetermined: 'muted' }

export function Chip({ tone = 'neutral', children, title }) {
  return (
    <span className={`chip chip-${tone}`} title={title}>
      {children}
    </span>
  )
}

export function VerdictChip({ verdict }) {
  return <Chip tone={VERDICT_TONE[verdict] ?? 'muted'}>{label(verdict)}</Chip>
}

export function OutcomeChip({ outcome }) {
  if (!outcome) return null
  return (
    <Chip tone={OUTCOME_TONE[outcome] ?? 'neutral'} title={`Run outcome: ${label(outcome)}`}>
      {label(outcome)}
    </Chip>
  )
}

export function KillChip({ status }) {
  return <Chip tone={KILL_TONE[status] ?? 'muted'}>{label(status)}</Chip>
}

export function SyntheticBadge() {
  return (
    <span className="badge-synthetic" title="Generated demo data; not a scientific finding">
      SYNTHETIC
    </span>
  )
}

// Mirrors LEVEL_NAMES in exante/ledger/calibrator.py.
const LEVEL_NAMES = ['no claim', 'exploratory', 'suggests', 'indicates', 'establishes']

export function LevelBadge({ level, reasons = [] }) {
  const n = Number.isInteger(level) ? level : null
  const name = n !== null ? LEVEL_NAMES[n] ?? '' : 'unknown'
  const text = n !== null ? `L${n}` : 'L?'
  const tip = [`${text}: ${name}`, ...reasons.map((r) => `cap: ${r}`)].join('\n')
  return (
    <span className={`level level-${n ?? 'x'}`} title={tip} aria-label={tip} tabIndex={0}>
      {text}
    </span>
  )
}

export function YesNo({ value, yes = 'yes', no = 'no' }) {
  if (value === null || value === undefined) return <span className="muted">—</span>
  return <span className={value ? 'yesno yes' : 'yesno no'}>{value ? yes : no}</span>
}

export function CopyButton({ text, label: aria = 'Copy to clipboard' }) {
  const [copied, setCopied] = useState(false)
  async function copy() {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1500)
    } catch {
      setCopied(false)
    }
  }
  return (
    <button type="button" className="btn-copy" onClick={copy} aria-label={aria} title={aria}>
      {copied ? 'copied' : 'copy'}
    </button>
  )
}

export function Digest({ value, length = 12, copy = true }) {
  if (!value) return <span className="muted">—</span>
  return (
    <span className="digest">
      <code title={value}>{shortDigest(value, length)}</code>
      {copy && <CopyButton text={value} label={`Copy digest ${value}`} />}
    </span>
  )
}

export function Section({ title, aside, children, id }) {
  return (
    <section className="section" aria-labelledby={id}>
      <header className="section-head">
        <h3 id={id}>{title}</h3>
        {aside && <div className="section-aside">{aside}</div>}
      </header>
      {children}
    </section>
  )
}

export function KeyValues({ items }) {
  return (
    <dl className="kv">
      {items
        .filter(Boolean)
        .map(([k, v]) => (
          <div key={k} className="kv-row">
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
    </dl>
  )
}

export function Loading({ what = 'Loading' }) {
  return (
    <div className="state state-loading" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      {what}…
    </div>
  )
}

export function EmptyState({ title, children }) {
  return (
    <div className="state state-empty" role="status">
      <strong>{title}</strong>
      {children && <div className="state-body">{children}</div>}
    </div>
  )
}

export function ErrorState({ error, onRetry }) {
  return (
    <div className="state state-error" role="alert">
      <strong>Could not load this view.</strong>
      <div className="state-body">
        {error?.status ? `HTTP ${error.status}: ` : ''}
        {error?.message || 'Unknown error'}
      </div>
      {onRetry && (
        <button type="button" className="btn" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  )
}

/** Standard wrapper for a fetched resource: loading / not reached / error / content. */
export function Resource({ res, notReached, onRetry, children }) {
  if (res.loading) return <Loading />
  if (res.notFound) {
    return <EmptyState title="Not reached yet">{notReached}</EmptyState>
  }
  if (res.error) return <ErrorState error={res.error} onRetry={onRetry} />
  if (!res.data) return <Loading />
  return children(res.data)
}

export function Bar({ value, max, tone = 'neutral', label: aria }) {
  const pct = max > 0 && Number.isFinite(value) ? Math.max(0, Math.min(1, value / max)) : 0
  return (
    <span className="bar" role="img" aria-label={aria ?? `${fmtNum(value)} of ${fmtNum(max)}`}>
      <span className={`bar-fill bar-${tone}`} style={{ width: `${pct * 100}%` }} />
    </span>
  )
}

export function Ids({ ids }) {
  if (!ids || ids.length === 0) return <span className="muted">—</span>
  return (
    <span className="ids">
      {ids.map((id) => (
        <code key={id} className="id">
          {id}
        </code>
      ))}
    </span>
  )
}

export function TableWrap({ children, label: aria }) {
  return (
    <div className="table-wrap" role="region" aria-label={aria} tabIndex={0}>
      {children}
    </div>
  )
}
