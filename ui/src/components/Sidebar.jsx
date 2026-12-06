import { fmtScore, fmtShortUtc, stageRatio } from '../format.js'
import { runHref } from '../route.js'
import { StatusWord } from './common.jsx'

export default function Sidebar({ route, runs, wiki, doctor, onRefresh }) {
  const runItems = runs.data || []
  const wikiTotal = wiki.data?.snapshot?.counts
    ? Object.values(wiki.data.snapshot.counts).reduce((a, b) => a + b, 0)
    : null
  const systemState = doctor.data ? (doctor.data.ok ? 'ok' : 'attention_required') : null

  return (
    <aside className="sidebar" aria-label="Oneiros Studio Navigation">
      <div className="sidebar-brand">
        <a className="sidebar-brand-link" href="#/">
          <div className="sidebar-brand-title">Oneiros Studio v1.0.0</div>
          <div className="sidebar-brand-sub">Autonomous Research Workbench</div>
        </a>
      </div>

      <nav className="sidebar-nav" aria-label="Primary Views">
        <a className={`sidebar-nav-link ${route.view === 'launch' ? 'active' : ''}`} href="#/">
          <span>Launch &amp; Overview</span>
          <span className="mono faint">W1-W7</span>
        </a>
        <a className={`sidebar-nav-link ${route.view === 'wiki' ? 'active' : ''}`} href="#/wiki">
          <span>Research Wiki</span>
          {wikiTotal !== null ? <span className="mono muted">{wikiTotal} entries</span> : null}
        </a>
        <a className={`sidebar-nav-link ${route.view === 'system' ? 'active' : ''}`} href="#/system">
          <span>System &amp; Independence</span>
          {systemState ? <StatusWord value={systemState} /> : null}
        </a>
      </nav>

      <div className="sidebar-runs-section">
        <div className="sidebar-section-head">
          <span className="sidebar-section-title">Runs ({runItems.length})</span>
          <button type="button" className="btn-inline" onClick={onRefresh}>
            Refresh
          </button>
        </div>

        {runs.loading && runItems.length === 0 ? (
          <div className="mono muted" style={{ padding: '4px 6px' }}>
            Loading runs...
          </div>
        ) : null}

        {runs.error ? (
          <div className="mono tone-neg" style={{ padding: '4px 6px' }}>
            {runs.error.message}
          </div>
        ) : null}

        {!runs.loading && !runs.error && runItems.length === 0 ? (
          <div className="muted" style={{ padding: '4px 6px', fontSize: 12 }}>
            No runs recorded yet. Launch a deterministic showcase or sleep run.
          </div>
        ) : null}

        {runItems.length > 0 ? (
          <ul className="runs-list">
            {runItems.map((r) => {
              const active = route.view === 'run' && route.runId === r.run_id
              const ratio = stageRatio(r.stages)
              const scoreStr =
                r.latest_review_score !== null && r.latest_review_score !== undefined
                  ? `${fmtScore(r.latest_review_score)} / 10`
                  : 'score --'
              return (
                <li key={r.run_id}>
                  <a className={`run-entry ${active ? 'active' : ''}`} href={runHref(r.run_id, route.tab || 'discovery')}>
                    <div className="run-entry-title">{r.title || r.run_id}</div>
                    <div className="run-entry-meta">
                      <StatusWord value={r.status || 'initialized'} />
                      <span className="mono">{scoreStr}</span>
                      <span className="mono">{ratio.text}</span>
                    </div>
                    <div className="run-entry-sub">
                      <span className="mono">{r.execution_mode || r.mode || 'live'}</span>
                      <span className="mono">{fmtShortUtc(r.updated_at)}</span>
                    </div>
                  </a>
                </li>
              )
            })}
          </ul>
        ) : null}
      </div>
    </aside>
  )
}
