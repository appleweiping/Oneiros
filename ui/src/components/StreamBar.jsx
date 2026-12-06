import { useState } from 'react'
import { fmtUtc } from '../format.js'
import { runHref } from '../route.js'
import { StatusWord } from './common.jsx'

export default function StreamBar({ stream, demoBusy, onRunDemo, onRefresh }) {
  const [drawerOpen, setDrawerOpen] = useState(false)
  const last = stream.lastEvent

  return (
    <header className="stream-bar" aria-label="Live Workflow Event Stream">
      <div className="stream-bar-inner">
        <div className="stream-bar-left">
          <span>
            <span className="muted">SSE Stream: </span>
            <StatusWord value={stream.connection} />
          </span>
          <span className="stream-sep">|</span>
          {last ? (
            <>
              <span>
                <span className="muted">Latest event: </span>
                <code>{last.event}</code>
              </span>
              {last.run_id ? (
                <span>
                  <span className="muted">run </span>
                  <a className="mono" href={runHref(last.run_id, 'discovery')}>
                    {last.run_id}
                  </a>
                </span>
              ) : null}
              {last.seq ? <span className="mono muted">seq #{last.seq}</span> : null}
              {last.ts ? <span className="mono faint">{fmtUtc(last.ts)}</span> : null}
            </>
          ) : (
            <span className="muted">Listening on /api/stream for live W1-W7 journal events</span>
          )}
        </div>

        <div className="stream-bar-right">
          {stream.events.length > 0 ? (
            <button type="button" className="btn btn-small" onClick={() => setDrawerOpen((v) => !v)}>
              {drawerOpen ? 'Close' : `Event Log (${stream.events.length})`}
            </button>
          ) : null}
          <button type="button" className="btn btn-small" onClick={onRefresh}>
            Refresh State
          </button>
          <button type="button" className="btn btn-primary btn-small" onClick={onRunDemo} disabled={demoBusy}>
            {demoBusy ? 'Running Showcase...' : 'Run Deterministic Showcase'}
          </button>
        </div>
      </div>

      {drawerOpen && stream.events.length > 0 ? (
        <div className="stream-drawer">
          <div className="stream-drawer-head">
            <span className="mono muted">Recent live events from /api/stream ({stream.events.length} buffered)</span>
            <button type="button" className="btn-inline" onClick={() => setDrawerOpen(false)}>
              Close
            </button>
          </div>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Seq</th>
                  <th>Timestamp</th>
                  <th>Run ID</th>
                  <th>Event</th>
                  <th>Payload Preview</th>
                </tr>
              </thead>
              <tbody>
                {stream.events.slice(0, 12).map((ev, idx) => (
                  <tr key={`${ev.run_id || 'r'}-${ev.seq || idx}-${ev.ts || idx}`}>
                    <td className="mono">#{ev.seq ?? '--'}</td>
                    <td className="mono muted">{fmtUtc(ev.ts)}</td>
                    <td>
                      {ev.run_id ? (
                        <a className="mono" href={runHref(ev.run_id, 'journal')}>
                          {ev.run_id}
                        </a>
                      ) : (
                        '--'
                      )}
                    </td>
                    <td>
                      <code>{ev.event}</code>
                    </td>
                    <td className="mono muted">{JSON.stringify(ev.payload || {})}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : null}
    </header>
  )
}
