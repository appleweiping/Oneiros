import { Fragment, useState } from 'react'
import { api, useApi } from '../../api.js'
import { fmtUtc, shortDigest } from '../../format.js'
import { CopyButton, Digest, EmptyPanel, ErrorPanel, LoadingPanel, Section } from '../common.jsx'

export default function JournalTab({ runId, reloadKey, onRetry }) {
  const eventsRes = useApi(api.events(runId), reloadKey)
  const [filterText, setFilterText] = useState('')
  const [expandedSeqs, setExpandedSeqs] = useState(() => new Set())

  if (eventsRes.loading && !eventsRes.data) {
    return <LoadingPanel label="Loading SHA-256 hash-chained events.jsonl..." />
  }
  if (eventsRes.error) return <ErrorPanel error={eventsRes.error} onRetry={onRetry} />

  const entries = eventsRes.data || []
  const q = filterText.trim().toLowerCase()
  const filtered = q
    ? entries.filter(
        (e) =>
          String(e.event || '').toLowerCase().includes(q) ||
          JSON.stringify(e.payload || {}).toLowerCase().includes(q),
      )
    : entries

  const headHash = entries.length > 0 ? entries[entries.length - 1].hash : null

  const toggleRow = (seq) => {
    setExpandedSeqs((prev) => {
      const next = new Set(prev)
      if (next.has(seq)) next.delete(seq)
      else next.add(seq)
      return next
    })
  }

  return (
    <div>
      <Section
        title="SHA-256 Hash-Chained Event Journal (events.jsonl)"
        aside={
          <span>
            {entries.length} chained event(s) · Head: <Digest value={headHash} chars={14} />
          </span>
        }
      >
        <div className="form-actions" style={{ marginTop: 0, marginBottom: 12 }}>
          <input
            className="input"
            type="text"
            style={{ maxWidth: 320 }}
            placeholder="Filter by event name or payload key..."
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
          />
          {filterText ? (
            <button type="button" className="btn btn-small" onClick={() => setFilterText('')}>
              Clear Filter
            </button>
          ) : null}
          <button
            type="button"
            className="btn btn-small"
            onClick={() => setExpandedSeqs(new Set(filtered.map((e) => e.seq)))}
          >
            Expand All
          </button>
          <button type="button" className="btn btn-small" onClick={() => setExpandedSeqs(new Set())}>
            Collapse All
          </button>
        </div>

        {filtered.length === 0 ? (
          <EmptyPanel title="No Matching Journal Events">
            {entries.length === 0
              ? 'No journal entries exist for this run yet.'
              : 'No journal entries matched your filter query.'}
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Seq</th>
                  <th>Timestamp (UTC)</th>
                  <th>Event</th>
                  <th>Prev Digest</th>
                  <th>Entry Digest</th>
                  <th>Payload JSON</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((entry) => {
                  const open = expandedSeqs.has(entry.seq)
                  const payloadJson = JSON.stringify(entry.payload || {}, null, 2)
                  const keys = Object.keys(entry.payload || {})

                  return (
                    <Fragment key={entry.seq}>
                      <tr>
                        <td className="mono num">#{entry.seq}</td>
                        <td className="mono muted">{fmtUtc(entry.ts)}</td>
                        <td>
                          <code>{entry.event}</code>
                        </td>
                        <td className="mono muted" title={entry.prev}>
                          {shortDigest(entry.prev, 12)}
                        </td>
                        <td>
                          <Digest value={entry.hash} chars={12} />
                        </td>
                        <td>
                          <button
                            type="button"
                            className="btn-inline"
                            onClick={() => toggleRow(entry.seq)}
                          >
                            {open ? 'Collapse' : `Expand (${keys.length} keys)`}
                          </button>
                        </td>
                      </tr>
                      {open ? (
                        <tr>
                          <td colSpan={6} style={{ background: 'var(--bg-subtle)' }}>
                            <div
                              style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                marginBottom: 6,
                              }}
                            >
                              <span className="mono muted">
                                Entry #{entry.seq} canonical payload ({entry.event})
                              </span>
                              <CopyButton text={payloadJson} label="Copy Payload JSON" />
                            </div>
                            <pre className="code-block">{payloadJson}</pre>
                          </td>
                        </tr>
                      ) : null}
                    </Fragment>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </Section>
    </div>
  )
}
