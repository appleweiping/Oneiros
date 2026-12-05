import { Fragment, useState } from 'react'
import { api, useApi } from '../../api.js'
import { fmtNum, fmtPct, label } from '../../format.js'
import { Bar, Chip, EmptyState, Ids, KeyValues, Resource, Section, TableWrap, YesNo } from '../common.jsx'

export default function ConjectureTab({ runId, reload, onRefresh }) {
  const graph = useApi(api.part(runId, 'graph'), reload)
  const hyps = useApi(api.part(runId, 'hypotheses'), reload)
  return (
    <>
      <Resource res={graph} onRetry={onRefresh} notReached="No anomaly graph has been built for this run.">
        {(data) => <Anomalies data={data} />}
      </Resource>
      <Resource res={hyps} onRetry={onRefresh} notReached="No hypotheses have been generated for this run.">
        {(data) => <Hypotheses data={data} />}
      </Resource>
    </>
  )
}

function Anomalies({ data }) {
  if (!Array.isArray(data.anomalies)) {
    return (
      <Section title="Anomalies" id="anomalies">
        <EmptyState title="Not reached yet">No anomaly graph has been built for this run.</EmptyState>
      </Section>
    )
  }
  const anomalies = data.anomalies
  const nodes = data.graph?.nodes ?? []
  const papers = nodes.filter((n) => n.type === 'paper').length
  const claims = nodes.filter((n) => n.type === 'claim').length
  const maxSeverity = Math.max(1e-9, ...anomalies.map((a) => a.severity ?? 0))
  return (
    <Section
      title="Anomalies"
      id="anomalies"
      aside={
        nodes.length > 0 && (
          <span className="muted">
            {papers} papers · {claims} claims · {anomalies.length} anomalies
          </span>
        )
      }
    >
      {anomalies.length === 0 ? (
        <EmptyState title="No anomalies detected">
          Stage 1 found no conflicting claims in the retrieved literature.
        </EmptyState>
      ) : (
        <ul className="anomalies">
          {anomalies.map((a) => (
            <li key={a.id} className="anomaly">
              <div className="anomaly-head">
                <code className="id">{a.id}</code>
                <span className="anomaly-title">
                  {a.method} <span className="muted">on</span> {a.metric}
                </span>
                <span className="anomaly-severity">
                  <span className="muted">severity</span>
                  <Bar value={a.severity} max={maxSeverity} label={`severity ${fmtNum(a.severity)}`} />
                  <span className="num">{fmtNum(a.severity, 3)}</span>
                </span>
              </div>
              <p className="anomaly-summary">{a.summary}</p>
              <div className="anomaly-meta">
                <span>
                  <span className="muted">supporting claims</span> <strong>{a.pro_claims?.length ?? 0}</strong>{' '}
                  <Ids ids={a.pro_claims} />
                </span>
                <span>
                  <span className="muted">contradicting claims</span> <strong>{a.con_claims?.length ?? 0}</strong>{' '}
                  <Ids ids={a.con_claims} />
                </span>
                <span>
                  <span className="muted">papers</span> <Ids ids={a.papers} />
                </span>
              </div>
              {a.settings?.length > 0 && (
                <div className="anomaly-settings">
                  <span className="muted">settings:</span> {a.settings.join(' · ')}
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </Section>
  )
}

function Hypotheses({ data }) {
  const hypotheses = data.hypotheses ?? []
  const rejected = data.rejected ?? []
  const tournament = data.tournament ?? {}
  if (hypotheses.length === 0 && rejected.length === 0) {
    return (
      <Section title="Hypotheses" id="hypotheses">
        <EmptyState title="Not reached yet">No hypotheses have been generated for this run.</EmptyState>
      </Section>
    )
  }
  const counts = hypotheses.reduce((acc, h) => ({ ...acc, [h.status]: (acc[h.status] ?? 0) + 1 }), {})
  return (
    <>
      <Section
        title="Hypotheses"
        id="hypotheses"
        aside={
          <span className="muted">
            {Object.entries(counts)
              .map(([k, v]) => `${v} ${label(k)}`)
              .join(' · ')}
          </span>
        }
      >
        <HypothesisTable hypotheses={hypotheses} />
      </Section>
      {rejected.length > 0 && (
        <Section title="Rejected before kill-testing" id="rejected">
          <ul className="plain-list">
            {rejected.map((r, i) => (
              <li key={r.id ?? i}>
                {r.id && <code className="id">{r.id}</code>} {r.title ?? r.statement ?? ''}{' '}
                {(r.reason || r.discarded_reason) && <span className="muted">— {r.reason || r.discarded_reason}</span>}
              </li>
            ))}
          </ul>
        </Section>
      )}
      <Tournament tournament={tournament} hypotheses={hypotheses} />
    </>
  )
}

const STATUS_CLASS = { survived: 'status-survived', killed: 'status-killed', duplicate: 'status-duplicate' }

function HypothesisTable({ hypotheses }) {
  const [open, setOpen] = useState(() => new Set())
  const toggle = (id) =>
    setOpen((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  const sorted = [...hypotheses].sort((a, b) => (a.rank || 99) - (b.rank || 99) || String(a.id).localeCompare(b.id))
  return (
    <TableWrap label="Hypotheses">
      <table className="table">
        <thead>
          <tr>
            <th scope="col">ID</th>
            <th scope="col">Hypothesis</th>
            <th scope="col">Anomalies</th>
            <th scope="col">Status</th>
            <th scope="col" className="r">
              Max sim.
            </th>
            <th scope="col" className="r">
              Rank
            </th>
            <th scope="col">
              <span className="sr-only">Details</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((h) => {
            const isOpen = open.has(h.id)
            const kill = h.kill ?? {}
            const nov = h.novelty ?? {}
            return (
              <Fragment key={h.id}>
                <tr className={h.status === 'killed' || h.status === 'duplicate' ? 'row-dim' : ''}>
                  <td>
                    <code className="id">{h.id}</code>
                  </td>
                  <td className="cell-wide">
                    <div className="cell-title">{h.title}</div>
                    {h.status === 'killed' && (
                      <div className="cell-sub">
                        <span className="muted">Adversary ({label(kill.flaw_type)}):</span> {kill.argument}{' '}
                        {kill.cited_ids?.length > 0 && <Ids ids={kill.cited_ids} />}
                      </div>
                    )}
                    {h.status === 'duplicate' && (
                      <div className="cell-sub">
                        Similarity {fmtNum(nov.max_similarity, 3)} to <code>{nov.most_similar}</code> ≥ threshold{' '}
                        {fmtNum(nov.threshold, 3)}
                      </div>
                    )}
                  </td>
                  <td>
                    <Ids ids={h.anomaly_ids} />
                  </td>
                  <td>
                    <span className={`status ${STATUS_CLASS[h.status] ?? ''}`}>{label(h.status)}</span>
                  </td>
                  <td className="r num">{fmtNum(nov.max_similarity, 3)}</td>
                  <td className="r num">{h.rank ? h.rank : '—'}</td>
                  <td className="r">
                    <button
                      type="button"
                      className="btn btn-small"
                      aria-expanded={isOpen}
                      aria-controls={`hyp-${h.id}`}
                      onClick={() => toggle(h.id)}
                    >
                      {isOpen ? 'Hide' : 'Details'}
                    </button>
                  </td>
                </tr>
                {isOpen && (
                  <tr className="row-detail" id={`hyp-${h.id}`}>
                    <td colSpan={7}>
                      <KeyValues
                        items={[
                          ['Statement', h.statement],
                          ['Mechanism', h.mechanism],
                          ['Predicted observation', h.predicted_observation],
                          ['Method sketch', h.method_sketch],
                          [
                            'Kill test',
                            <span key="k">
                              {label(kill.verdict)}
                              {kill.flaw_type && kill.flaw_type !== 'none' ? ` · ${label(kill.flaw_type)}` : ''}
                              {' · verified '}
                              <YesNo value={kill.verified} />
                              {kill.adversary ? <span className="muted"> · {kill.adversary}</span> : null}
                            </span>,
                          ],
                          ['Adversary argument', kill.argument || '—'],
                          ['Cited ids', <Ids key="c" ids={kill.cited_ids} />],
                          kill.discarded_reason && ['Kill discarded', kill.discarded_reason],
                          [
                            'Novelty',
                            <span key="n">
                              max similarity {fmtNum(nov.max_similarity, 3)} (threshold {fmtNum(nov.threshold, 3)}) to{' '}
                              <code>{nov.most_similar || '—'}</code>; duplicate <YesNo value={nov.duplicate} />
                            </span>,
                          ],
                          ['Closest prior work', <Ids key="cl" ids={nov.closest} />],
                        ]}
                      />
                    </td>
                  </tr>
                )}
              </Fragment>
            )
          })}
        </tbody>
      </table>
    </TableWrap>
  )
}

function Tournament({ tournament, hypotheses }) {
  const ranking = tournament.ranking ?? []
  const strengths = tournament.strengths ?? {}
  const matches = tournament.matches ?? []
  if (ranking.length === 0 && matches.length === 0) {
    return (
      <Section title="Tournament" id="tournament">
        <EmptyState title="No tournament">Fewer than two hypotheses survived kill-testing, or ranking has not run.</EmptyState>
      </Section>
    )
  }
  const titles = Object.fromEntries(hypotheses.map((h) => [h.id, h.title]))
  const maxStrength = Math.max(1e-9, ...Object.values(strengths).filter(Number.isFinite))
  return (
    <Section
      title="Tournament"
      id="tournament"
      aside={
        <span className="muted">
          judge {tournament.judge || '—'} · position consistency {fmtPct(tournament.position_consistency)}
        </span>
      }
    >
      <p className="muted note">
        Bradley–Terry strengths from pairwise judgements; each pair is judged in both orders and counts as
        position-consistent only if the winner does not change.
      </p>
      <TableWrap label="Tournament ranking">
        <table className="table">
          <thead>
            <tr>
              <th scope="col" className="r">
                Rank
              </th>
              <th scope="col">ID</th>
              <th scope="col">Hypothesis</th>
              <th scope="col">BT strength</th>
            </tr>
          </thead>
          <tbody>
            {ranking.map((id, i) => (
              <tr key={id}>
                <td className="r num">{i + 1}</td>
                <td>
                  <code className="id">{id}</code>
                </td>
                <td className="cell-wide">{titles[id] ?? '—'}</td>
                <td>
                  <span className="strength">
                    <Bar value={strengths[id]} max={maxStrength} label={`strength ${fmtNum(strengths[id])}`} />
                    <span className="num">{fmtNum(strengths[id], 4)}</span>
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
      {matches.length > 0 && (
        <TableWrap label="Tournament matches">
          <table className="table table-compact">
            <thead>
              <tr>
                <th scope="col">Pair</th>
                <th scope="col">A first</th>
                <th scope="col">B first</th>
                <th scope="col">Outcome</th>
                <th scope="col">Position-consistent</th>
                <th scope="col">Reasons</th>
              </tr>
            </thead>
            <tbody>
              {matches.map((m, i) => (
                <tr key={`${m.a}-${m.b}-${i}`}>
                  <td>
                    <code>{m.a}</code> vs <code>{m.b}</code>
                  </td>
                  <td>
                    <code>{m.order_ab}</code>
                  </td>
                  <td>
                    <code>{m.order_ba}</code>
                  </td>
                  <td>{m.outcome === 'tie' ? <Chip>tie</Chip> : <code>{m.outcome}</code>}</td>
                  <td>
                    <YesNo value={m.position_consistent} />
                  </td>
                  <td className="cell-wide cell-sub">{[...new Set(m.reasons ?? [])].join('; ') || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
      )}
    </Section>
  )
}
