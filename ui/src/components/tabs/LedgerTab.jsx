import { Fragment, useState } from 'react'
import { api, useApi } from '../../api.js'
import { directionText, fmtNum, fmtP, killRule, label } from '../../format.js'
import CiBar from '../CiBar.jsx'
import {
  Digest,
  KeyValues,
  KillChip,
  LevelBadge,
  OutcomeChip,
  Resource,
  Section,
  TableWrap,
  VerdictChip,
  YesNo,
} from '../common.jsx'

const VERDICTS = ['corroborated', 'refuted', 'inconclusive', 'missing']

export default function LedgerTab({ runId, reload, onRefresh }) {
  const res = useApi(api.part(runId, 'ledger'), reload)
  return (
    <Resource
      res={res}
      onRetry={onRefresh}
      notReached={
        <>
          The ledger is built after results exist for a locked pre-registration. Run <code>exante run</code> or{' '}
          <code>exante ingest</code>, then <code>exante score</code>.
        </>
      }
    >
      {(data) => <Ledger data={data} />}
    </Resource>
  )
}

function Ledger({ data }) {
  const counts = data.verdict_counts ?? {}
  const entries = data.entries ?? []
  return (
    <>
      <Section title="Summary" id="ledger-summary" aside={<OutcomeChip outcome={data.outcome} />}>
        <div className="verdict-counts">
          {VERDICTS.map((v) => (
            <div key={v} className={`vcount vcount-${v}`}>
              <span className="vcount-n">{counts[v] ?? 0}</span>
              <span className="vcount-label">{v}</span>
            </div>
          ))}
        </div>
        <KeyValues
          items={[
            ['Hypothesis', <span key="h">{data.hypothesis_id && <code className="id">{data.hypothesis_id}</code>} {data.hypothesis}</span>],
            ['Pre-registration', <span key="p">v{data.prereg_version} <Digest value={data.prereg_digest} /></span>],
            ['Schema', <code key="s">{data.schema}</code>],
            ['α', data.alpha ?? '—'],
            data.analysis && ['Test', data.analysis.test],
            data.analysis && ['Interval', `${data.analysis.interval}${data.analysis.bootstrap_resamples ? ` (${data.analysis.bootstrap_resamples} resamples)` : ''}`],
            data.analysis && ['Multiplicity', data.analysis.multiplicity],
          ]}
        />
        {data.ingest_problems?.length > 0 && (
          <div className="alert alert-warn" role="note">
            <strong>Ingest problems</strong>
            <ul className="plain-list">
              {data.ingest_problems.map((p) => (
                <li key={p}>{p}</li>
              ))}
            </ul>
          </div>
        )}
      </Section>
      <Entries entries={entries} />
      <Kills criteria={data.kill_criteria ?? []} />
      <ResultFiles files={data.result_files ?? []} />
    </>
  )
}

function Entries({ entries }) {
  const [open, setOpen] = useState(null)
  return (
    <Section
      title="Evidence entries"
      id="entries"
      aside={
        <span className="legend muted" aria-hidden="true">
          <span className="legend-zero" /> zero <span className="legend-min" /> min effect
        </span>
      }
    >
      <TableWrap label="Evidence entries">
        <table className="table">
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Prediction</th>
              <th scope="col">Verdict</th>
              <th scope="col">Level</th>
              <th scope="col" className="r">
                n (t/c)
              </th>
              <th scope="col" className="r">
                Δ directed
              </th>
              <th scope="col">CI</th>
              <th scope="col" className="r">
                adj. p
              </th>
              <th scope="col" className="r">
                g
              </th>
              <th scope="col">Attested</th>
              <th scope="col">
                <span className="sr-only">Details</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {entries.map((e) => {
              const s = e.stats ?? {}
              const n = e.observed_n ?? {}
              const isOpen = open === e.prediction_id
              return (
                <Fragment key={e.prediction_id}>
                  <tr>
                    <td>
                      <code className="id">{e.prediction_id}</code>
                      {!e.confirmatory && <div className="cell-sub">expl.</div>}
                    </td>
                    <td className="cell-wide">
                      <div>{e.statement}</div>
                      <div className="cell-sub">
                        <code>{directionText(e)}</code> on {e.metric} · min effect {fmtNum(s.min_effect)}
                      </div>
                    </td>
                    <td>
                      <VerdictChip verdict={e.verdict} />
                    </td>
                    <td>
                      <LevelBadge level={e.level} reasons={e.level_reasons ?? []} />
                    </td>
                    <td className="r num">
                      {n[e.treatment] ?? '—'}/{n[e.comparator] ?? '—'}
                      {e.planned_n ? <div className="cell-sub">planned {e.planned_n}</div> : null}
                    </td>
                    <td className="r num">{fmtNum(s.directed_diff)}</td>
                    <td className="ci-cell">
                      <CiBar ci={s.ci} estimate={s.directed_diff} minEffect={s.min_effect} verdict={e.verdict} />
                      <div className="cell-sub num">
                        {Array.isArray(s.ci) ? `[${fmtNum(s.ci[0])}, ${fmtNum(s.ci[1])}]` : '—'}
                        {s.ci_level ? ` · ${Math.round(s.ci_level * 100)}%` : ''}
                      </div>
                    </td>
                    <td className="r num">{fmtP(s.p_adjusted)}</td>
                    <td className="r num">{fmtNum(s.hedges_g, 3)}</td>
                    <td>
                      <YesNo value={e.attested} />
                    </td>
                    <td className="r">
                      <button
                        type="button"
                        className="btn btn-small"
                        aria-expanded={isOpen}
                        aria-controls={`entry-${e.prediction_id}`}
                        onClick={() => setOpen(isOpen ? null : e.prediction_id)}
                      >
                        {isOpen ? 'Hide' : 'Stats'}
                      </button>
                    </td>
                  </tr>
                  {isOpen && (
                    <tr className="row-detail" id={`entry-${e.prediction_id}`}>
                      <td colSpan={11}>
                        <div className="detail-grid">
                          <KeyValues
                            items={[
                              ['Mean treatment', `${fmtNum(s.mean_treatment)} (sd ${fmtNum(s.sd_treatment)})`],
                              ['Mean comparator', `${fmtNum(s.mean_comparator)} (sd ${fmtNum(s.sd_comparator)})`],
                              ['Welch t / df', `${fmtNum(s.welch_t)} / ${fmtNum(s.welch_df)}`],
                              ['p one-sided', fmtP(s.p_one_sided)],
                              ['p adjusted', `${fmtP(s.p_adjusted)} (${s.adjustment ?? '—'})`],
                              ['Hedges g', fmtNum(s.hedges_g)],
                              s.bootstrap_seed !== undefined && ['Bootstrap seed', <code key="b">{String(s.bootstrap_seed)}</code>],
                            ]}
                          />
                          <div>
                            <div className="lock-label">level caps</div>
                            <ul className="plain-list">
                              {(e.level_reasons ?? []).length === 0 ? (
                                <li className="muted">none</li>
                              ) : (
                                e.level_reasons.map((r) => <li key={r}>{r}</li>)
                              )}
                            </ul>
                            <div className="lock-label">sources</div>
                            <ul className="plain-list">
                              {(e.sources ?? []).map((src) => (
                                <li key={src}>
                                  <code>{src}</code>
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              )
            })}
          </tbody>
        </table>
      </TableWrap>
    </Section>
  )
}

function Kills({ criteria }) {
  return (
    <Section title="Kill criteria" id="ledger-kills">
      {criteria.length === 0 ? (
        <p className="muted">None registered.</p>
      ) : (
        <TableWrap label="Kill criteria">
          <table className="table table-compact">
            <thead>
              <tr>
                <th scope="col">ID</th>
                <th scope="col">Description</th>
                <th scope="col">Rule</th>
                <th scope="col" className="r">
                  Observed
                </th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {criteria.map((k) => (
                <tr key={k.id}>
                  <td>
                    <code className="id">{k.id}</code>
                  </td>
                  <td className="cell-wide">{k.description}</td>
                  <td>
                    <code>{killRule(k)}</code>
                  </td>
                  <td className="r num">{k.observed_mean !== undefined ? fmtNum(k.observed_mean) : '—'}</td>
                  <td>
                    <KillChip status={k.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
      )}
    </Section>
  )
}

function ResultFiles({ files }) {
  return (
    <Section title="Result files" id="result-files">
      {files.length === 0 ? (
        <p className="muted">No result files were ingested.</p>
      ) : (
        <TableWrap label="Result files">
          <table className="table table-compact">
            <thead>
              <tr>
                <th scope="col">File</th>
                <th scope="col">SHA-256</th>
                <th scope="col">Attested</th>
                <th scope="col">Prereg</th>
                <th scope="col">Provenance complete</th>
                <th scope="col" className="r">
                  Observations
                </th>
                <th scope="col">Warnings</th>
              </tr>
            </thead>
            <tbody>
              {files.map((f) => (
                <tr key={f.file}>
                  <td>
                    <code>{f.file}</code>
                  </td>
                  <td>
                    <Digest value={f.sha256} />
                  </td>
                  <td>
                    <YesNo value={f.attested} yes="attested" no="external" />
                  </td>
                  <td>{f.prereg_version ? `v${f.prereg_version}` : '—'}</td>
                  <td>
                    <YesNo value={f.provenance_complete} />
                  </td>
                  <td className="r num">{f.observations ?? '—'}</td>
                  <td className="cell-sub">{(f.warnings ?? []).map(label).join('; ') || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
      )}
    </Section>
  )
}
