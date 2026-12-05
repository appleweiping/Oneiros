import { runHref } from '../route.js'
import { fmtDate, label } from '../format.js'
import { OutcomeChip, SyntheticBadge } from './common.jsx'

export default function Sidebar({ route, runs, status, onRefresh }) {
  const list = Array.isArray(runs.data) ? runs.data : []
  const sorted = [...list].sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)))
  return (
    <aside className="sidebar" aria-label="Runs and settings">
      <div className="brand">
        <a href="#/" className="brand-link">
          <span className="brand-name">ExAnte</span>
          <span className="brand-sub">Ledger Console</span>
        </a>
        {status.data?.version && <span className="brand-version">v{status.data.version}</span>}
      </div>

      <nav aria-label="Console">
        <a
          href="#/settings"
          className={`nav-item${route.view === 'settings' ? ' active' : ''}`}
          aria-current={route.view === 'settings' ? 'page' : undefined}
        >
          Settings &amp; status
          {status.data && !status.data.cross_family_ok && (
            <span className="dot dot-bad" aria-label="cross-family rule violated" />
          )}
        </a>
      </nav>

      <div className="runs-head">
        <h2>Runs</h2>
        <button type="button" className="btn btn-small" onClick={onRefresh} aria-label="Refresh runs">
          Refresh
        </button>
      </div>

      {runs.loading && <p className="sidebar-note">Loading runs…</p>}
      {runs.error && (
        <p className="sidebar-note error" role="alert">
          {runs.error.message}
        </p>
      )}
      {!runs.loading && !runs.error && sorted.length === 0 && (
        <p className="sidebar-note">
          No runs yet. Try <code>exante demo</code>.
        </p>
      )}

      <ul className="runs" aria-label="Runs">
        {sorted.map((run) => {
          const active = route.view === 'run' && route.runId === run.run_id
          return (
            <li key={run.run_id}>
              <a
                href={runHref(run.run_id, active ? route.tab : null)}
                className={`run-item${active ? ' active' : ''}`}
                aria-current={active ? 'page' : undefined}
              >
                <span className="run-title">{run.title || run.run_id}</span>
                <span className="run-meta">
                  <span className="run-status">{label(run.status)}</span>
                  <OutcomeChip outcome={run.outcome} />
                  {run.synthetic_demo && <SyntheticBadge />}
                </span>
                <span className="run-date">
                  {label(run.mode)} · {fmtDate(run.created_at)}
                </span>
              </a>
            </li>
          )
        })}
      </ul>
    </aside>
  )
}
