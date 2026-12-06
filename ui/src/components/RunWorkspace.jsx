import { api, useApi } from '../api.js'
import { WORKFLOW_STAGE_KEYS, fmtScore, fmtUtc, stageRatio } from '../format.js'
import { RUN_TABS, runHref } from '../route.js'
import { CopyButton, Digest, ErrorPanel, LoadingPanel, StatusWord } from './common.jsx'
import DiscoveryTab from './tabs/DiscoveryTab.jsx'
import ExperimentsTab from './tabs/ExperimentsTab.jsx'
import ReviewsTab from './tabs/ReviewsTab.jsx'
import ManuscriptTab from './tabs/ManuscriptTab.jsx'
import AssuranceTab from './tabs/AssuranceTab.jsx'
import LifecycleTab from './tabs/LifecycleTab.jsx'
import JournalTab from './tabs/JournalTab.jsx'

export default function RunWorkspace({ runId, tab, reloadKey, onRefresh }) {
  const runRes = useApi(api.run(runId), reloadKey)

  if (runRes.loading && !runRes.data) {
    return <LoadingPanel label={`Loading run workspace ${runId}...`} />
  }
  if (runRes.error) {
    return <ErrorPanel error={runRes.error} onRetry={onRefresh} />
  }

  const meta = runRes.data?.meta || {}
  const stages = runRes.data?.stages || {}
  const journalHead = runRes.data?.journal_head || ''
  const ratio = stageRatio(stages)

  return (
    <div>
      <div className="page-header">
        <div className="page-header-copy">
          <h1>{meta.title || runId}</h1>
          <div className="page-header-sub">
            <span className="mono">run_id: </span>
            <code>{runId}</code> <CopyButton text={runId} label="Copy ID" />
            <span className="muted"> · status: </span>
            <StatusWord value={meta.status || 'initialized'} />
            <span className="muted"> · mode: </span>
            <code>{meta.execution_mode || meta.mode || 'live'}</code>
            <span className="muted"> · progress: </span>
            <span className="mono">{ratio.text}</span>
            {meta.latest_review_score !== null && meta.latest_review_score !== undefined ? (
              <>
                <span className="muted"> · review: </span>
                <span className="mono">{fmtScore(meta.latest_review_score)} / 10</span>
              </>
            ) : null}
          </div>
          <div className="mono faint" style={{ marginTop: 4 }}>
            Updated {fmtUtc(meta.updated_at)} · Journal head: <Digest value={journalHead} chars={16} />
          </div>
        </div>

        <div className="page-header-actions">
          <button type="button" className="btn btn-small" onClick={onRefresh}>
            Refresh Run
          </button>
          <a
            className="btn btn-primary btn-small"
            href={api.showcaseHref(runId)}
            target="_blank"
            rel="noreferrer"
          >
            Open SHOWCASE.html
          </a>
        </div>
      </div>

      <div className="stage-strip" aria-label="Workflow Stage Completion">
        {WORKFLOW_STAGE_KEYS.map(([key, label]) => {
          const done = Boolean(stages[key])
          return (
            <div key={key} className="stage-cell">
              <div className="stage-cell-name">{label}</div>
              <div className="stage-cell-state">
                <StatusWord value={done ? 'recorded' : 'pending'} />
              </div>
            </div>
          )
        })}
      </div>

      <nav className="tabs-bar" aria-label="Run Workspace Tabs">
        {RUN_TABS.map((t) => {
          const active = tab === t.id
          return (
            <a
              key={t.id}
              href={runHref(runId, t.id)}
              className={`tab-link ${active ? 'active' : ''}`}
              aria-current={active ? 'page' : undefined}
            >
              {t.label}
            </a>
          )
        })}
      </nav>

      {tab === 'discovery' ? <DiscoveryTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
      {tab === 'experiments' ? <ExperimentsTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
      {tab === 'reviews' ? <ReviewsTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
      {tab === 'manuscript' ? <ManuscriptTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
      {tab === 'assurance' ? <AssuranceTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
      {tab === 'lifecycle' ? <LifecycleTab runId={runId} reloadKey={reloadKey} onRefresh={onRefresh} /> : null}
      {tab === 'journal' ? <JournalTab runId={runId} reloadKey={reloadKey} onRetry={onRefresh} /> : null}
    </div>
  )
}
