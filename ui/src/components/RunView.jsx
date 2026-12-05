import { api, useApi } from '../api.js'
import { TABS, runHref } from '../route.js'
import { fmtDate, label } from '../format.js'
import { Digest, ErrorState, Loading, OutcomeChip, SyntheticBadge } from './common.jsx'
import ConjectureTab from './tabs/ConjectureTab.jsx'
import PreregTab from './tabs/PreregTab.jsx'
import LedgerTab from './tabs/LedgerTab.jsx'
import ReportTab from './tabs/ReportTab.jsx'
import JournalTab from './tabs/JournalTab.jsx'
import VerifyTab from './tabs/VerifyTab.jsx'

const TAB_COMPONENTS = {
  conjecture: ConjectureTab,
  prereg: PreregTab,
  ledger: LedgerTab,
  report: ReportTab,
  journal: JournalTab,
  verify: VerifyTab,
}

function defaultTab(stages) {
  if (stages?.ledger) return 'ledger'
  if (stages?.locked || stages?.draft) return 'prereg'
  return 'conjecture'
}

export default function RunView({ runId, tab, reload, onRefresh }) {
  const detail = useApi(api.run(runId), reload)

  if (detail.loading) return <Loading what="Loading run" />
  if (detail.notFound) {
    return (
      <ErrorState
        error={{ status: 404, message: `Run "${runId}" was not found in this workspace.` }}
        onRetry={onRefresh}
      />
    )
  }
  if (detail.error) return <ErrorState error={detail.error} onRetry={onRefresh} />

  const { meta = {}, lock, stages = {}, journal_head: head } = detail.data ?? {}
  const active = tab ?? defaultTab(stages)
  const Tab = TAB_COMPONENTS[active]

  return (
    <div className="page run">
      {meta.synthetic_demo && (
        <div className="banner-synthetic" role="note">
          <strong>SYNTHETIC DEMO.</strong> Every paper, number and verdict in this run comes from generated data. It
          illustrates ExAnte&apos;s mechanics and is not a scientific finding.
        </div>
      )}

      <header className="run-head">
        <div className="run-head-main">
          <h1>{meta.title || runId}</h1>
          <div className="run-head-meta">
            <code className="run-id">{runId}</code>
            <span>{label(meta.mode)}</span>
            <span>status: {label(meta.status)}</span>
            {meta.parent_run && (
              <span>
                parent: <a href={runHref(meta.parent_run)}>{meta.parent_run}</a>
              </span>
            )}
            <span>updated {fmtDate(meta.updated_at)}</span>
          </div>
        </div>
        <div className="run-head-side">
          <div className="run-head-outcome">
            {meta.outcome ? <OutcomeChip outcome={meta.outcome} /> : <span className="muted">no outcome yet</span>}
            {meta.synthetic_demo && <SyntheticBadge />}
          </div>
          <div className="run-head-digest">
            <span className="muted">journal head</span>
            <Digest value={head} />
          </div>
        </div>
      </header>

      <StageStrip stages={stages} lock={lock} meta={meta} runId={runId} />

      <nav className="tabs" aria-label="Run views">
        {TABS.map((t) => (
          <a
            key={t.id}
            href={runHref(runId, t.id)}
            className={`tab${t.id === active ? ' active' : ''}`}
            aria-current={t.id === active ? 'page' : undefined}
          >
            {t.label}
          </a>
        ))}
      </nav>

      <div className="tab-body">
        <Tab runId={runId} reload={reload} onRefresh={onRefresh} meta={meta} stages={stages} head={head} />
      </div>
    </div>
  )
}

function StageStrip({ stages, lock, meta, runId }) {
  const versions = lock?.versions ?? []
  const current = versions.find((v) => v.version === lock?.current) ?? versions[versions.length - 1]
  const items = [
    {
      n: 1,
      title: 'Conjecture',
      tab: 'conjecture',
      state: stages.conjecture ? 'done' : 'todo',
      detail: stages.conjecture
        ? meta.selected_hypothesis
          ? `selected ${meta.selected_hypothesis}`
          : label(meta.status)
        : 'not reached',
    },
    {
      n: 2,
      title: 'Ex-Ante Lock',
      tab: 'prereg',
      state: stages.locked ? 'done' : stages.draft ? 'active' : 'todo',
      detail: stages.locked
        ? `v${current?.version ?? '?'} locked`
        : stages.draft
          ? 'draft, not locked'
          : 'not reached',
    },
    {
      n: 3,
      title: 'Evidence Ledger',
      tab: 'ledger',
      state: stages.ledger ? 'done' : stages.locked ? 'active' : 'todo',
      detail: stages.ledger
        ? stages.report
          ? 'scored · report compiled'
          : 'scored · no report'
        : stages.locked
          ? 'awaiting results'
          : 'not reached',
    },
  ]
  const stateText = { done: 'complete', active: 'in progress', todo: 'not reached' }
  return (
    <ol className="stages" aria-label="Run lifecycle">
      {items.map((s) => (
        <li key={s.n} className={`stage stage-${s.state}`}>
          <a href={runHref(runId, s.tab)} className="stage-link" aria-label={`Stage ${s.n} ${s.title}: ${stateText[s.state]}`}>
            <span className="stage-num" aria-hidden="true">
              {s.state === 'done' ? '\u2713' : s.n}
            </span>
            <span className="stage-text">
              <span className="stage-title">
                Stage {s.n} · {s.title}
              </span>
              <span className="stage-detail">{s.detail}</span>
            </span>
          </a>
        </li>
      ))}
    </ol>
  )
}
