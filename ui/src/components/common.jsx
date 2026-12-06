import { useState } from 'react'
import { shortDigest, toneForWord } from '../format.js'

export function StatusWord({ value, fallback = '--' }) {
  const text = value === undefined || value === null || value === '' ? fallback : String(value)
  const tone = toneForWord(text)
  return <span className={`status-word tone-${tone}`}>{text}</span>
}

export function Section({ title, aside, children }) {
  return (
    <section className="section">
      <div className="section-head">
        <h2>{title}</h2>
        {aside ? <div className="section-aside">{aside}</div> : null}
      </div>
      <div className="section-body">{children}</div>
    </section>
  )
}

export function Callout({ tone = 'neutral', title, children, onClose }) {
  const cls =
    tone === 'pos'
      ? 'callout callout-pos'
      : tone === 'neg'
        ? 'callout callout-neg'
        : tone === 'warn'
          ? 'callout callout-warn'
          : 'callout'
  return (
    <div className={cls}>
      {(title || onClose) && (
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 12 }}>
          {title ? <div className="callout-title">{title}</div> : <span />}
          {onClose ? (
            <button type="button" className="btn-inline" onClick={onClose}>
              Close
            </button>
          ) : null}
        </div>
      )}
      <div>{children}</div>
    </div>
  )
}

export function CopyButton({ text, label = 'Copy' }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    if (!text) return
    try {
      await navigator.clipboard.writeText(String(text))
      setCopied(true)
      setTimeout(() => setCopied(false), 1600)
    } catch {
      // Clipboard may be unavailable in restricted contexts.
    }
  }

  return (
    <button type="button" className="btn-inline" onClick={handleCopy} disabled={!text}>
      {copied ? 'Copied' : label}
    </button>
  )
}

export function Digest({ value, chars = 18 }) {
  if (!value) return <span className="mono muted">--</span>
  return (
    <span className="digest-inline" title={value}>
      <code>{shortDigest(value, chars)}</code>
      <CopyButton text={value} label="Copy" />
    </span>
  )
}

export function LoadingPanel({ label = 'Loading resource from Oneiros backend...' }) {
  return (
    <div className="callout">
      <span className="mono muted">{label}</span>
    </div>
  )
}

export function ErrorPanel({ error, onRetry }) {
  return (
    <Callout tone="neg" title="Backend Request Error">
      <p>{error?.message || String(error || 'Unknown error')}</p>
      {onRetry ? (
        <div style={{ marginTop: 8 }}>
          <button type="button" className="btn btn-small" onClick={onRetry}>
            Retry
          </button>
        </div>
      ) : null}
    </Callout>
  )
}

export function EmptyPanel({ title, children }) {
  return (
    <div className="callout">
      {title ? <div className="callout-title">{title}</div> : null}
      <div className="muted">{children}</div>
    </div>
  )
}

export function LinearBar({ value, max = 10 }) {
  const v = typeof value === 'number' && Number.isFinite(value) ? value : 0
  const pct = Math.max(0, Math.min(100, (v / (max || 1)) * 100))
  return (
    <span className="linear-bar" aria-hidden="true">
      <span className="linear-bar-fill" style={{ width: `${pct.toFixed(1)}%` }} />
    </span>
  )
}
