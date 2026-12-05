import { useState } from 'react'
import { api, useApi } from '../../api.js'
import { fmtDate, prettyJson, shortDigest } from '../../format.js'
import { CopyButton, EmptyState, Resource, Section } from '../common.jsx'

export default function JournalTab({ runId, reload, onRefresh }) {
  const res = useApi(api.part(runId, 'journal'), reload)
  return (
    <Resource res={res} onRetry={onRefresh} notReached="This run has no journal.">
      {(data) => <Journal entries={Array.isArray(data) ? data : []} />}
    </Resource>
  )
}

function Journal({ entries }) {
  const [open, setOpen] = useState(() => new Set())
  if (entries.length === 0) return <EmptyState title="Empty journal">No events have been recorded.</EmptyState>
  const allOpen = open.size === entries.length
  const toggle = (seq) =>
    setOpen((prev) => {
      const next = new Set(prev)
      if (next.has(seq)) next.delete(seq)
      else next.add(seq)
      return next
    })
  return (
    <Section
      title="Hash-chained journal"
      id="journal"
      aside={
        <button
          type="button"
          className="btn btn-small"
          onClick={() => setOpen(allOpen ? new Set() : new Set(entries.map((e) => e.seq)))}
        >
          {allOpen ? 'Collapse all' : 'Expand all'}
        </button>
      }
    >
      <p className="muted note">
        Each entry stores the hash of its predecessor. The link column only compares adjacent <code>prev</code> and{' '}
        <code>hash</code> fields as displayed; the Verify tab recomputes every hash on the server.
      </p>
      <ol className="timeline">
        {entries.map((e, i) => {
          const linked = i === 0 ? /^sha256:0+$/.test(e.prev ?? '') : entries[i - 1].hash === e.prev
          const isOpen = open.has(e.seq)
          return (
            <li key={e.seq} className={`tl-item${linked ? '' : ' tl-broken'}`}>
              <div className="tl-row">
                <span className="tl-seq num">#{e.seq}</span>
                <span className="tl-event">
                  <code>{e.event}</code>
                </span>
                <span className="tl-ts">{fmtDate(e.ts)}</span>
                <span className="tl-hash">
                  <code title={e.hash}>{shortDigest(e.hash, 10)}</code>
                  <CopyButton text={e.hash} label={`Copy hash of entry ${e.seq}`} />
                </span>
                <span className="tl-prev">
                  <span className="muted">prev</span> <code title={e.prev}>{shortDigest(e.prev, 10)}</code>
                  <span className={linked ? 'yesno yes' : 'yesno no'}>{linked ? 'linked' : 'break'}</span>
                </span>
                <button
                  type="button"
                  className="btn btn-small"
                  aria-expanded={isOpen}
                  aria-controls={`payload-${e.seq}`}
                  onClick={() => toggle(e.seq)}
                >
                  {isOpen ? 'Hide payload' : 'Payload'}
                </button>
              </div>
              {isOpen && (
                <pre className="payload" id={`payload-${e.seq}`}>
                  {prettyJson(e.payload)}
                </pre>
              )}
            </li>
          )
        })}
      </ol>
    </Section>
  )
}
