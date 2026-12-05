import { api, useApi } from '../../api.js'
import { directionText, fmtDate, fmtNum, killRule, label, prettyJson } from '../../format.js'
import { Chip, Digest, EmptyState, KeyValues, Resource, Section, TableWrap, YesNo } from '../common.jsx'

export default function PreregTab({ runId, reload, onRefresh }) {
  const res = useApi(api.part(runId, 'prereg'), reload)
  return (
    <Resource res={res} onRetry={onRefresh} notReached="No pre-registration has been drafted for this run.">
      {(data) => <Prereg data={data} />}
    </Resource>
  )
}

function Prereg({ data }) {
  const locked = data.locked
  const prereg = locked?.prereg ?? data.draft
  if (!prereg && !data.lock_error) {
    return (
      <EmptyState title="Not reached yet">
        No pre-registration has been drafted. Stage 2 starts after a hypothesis survives kill-testing.
      </EmptyState>
    )
  }
  return (
    <>
      {data.lock_error && (
        <div className="alert alert-bad" role="alert">
          <strong>Lock integrity failure.</strong> {data.lock_error}
        </div>
      )}
      {!locked && data.draft && (
        <div className="alert alert-warn" role="note">
          <strong>Draft only.</strong> This pre-registration has not been locked; nothing below is binding yet.
        </div>
      )}
      <LockCard lock={data.lock} locked={locked} />
      {prereg && <Plan prereg={prereg} />}
      {prereg && <Predictions predictions={prereg.predictions ?? []} />}
      {prereg && <KillCriteria criteria={prereg.kill_criteria ?? []} />}
      {prereg && <Power prereg={prereg} />}
      <Deviations deviations={data.deviations ?? []} />
    </>
  )
}

function LockCard({ lock, locked }) {
  const versions = lock?.versions ?? []
  return (
    <Section title="Ex-ante lock" id="lock">
      {versions.length === 0 ? (
        <p className="muted">Not locked.</p>
      ) : (
        <>
          <div className="lock-card">
            <div>
              <div className="lock-label">current version</div>
              <div className="lock-value">v{lock.current}</div>
            </div>
            <div>
              <div className="lock-label">digest</div>
              <Digest value={locked?.digest ?? versions.find((v) => v.version === lock.current)?.digest} length={16} />
            </div>
            <div>
              <div className="lock-label">locked at</div>
              <div className="lock-value-sm">{fmtDate(versions.find((v) => v.version === lock.current)?.locked_at)}</div>
            </div>
          </div>
          {versions.length > 0 && (
            <TableWrap label="Lock versions">
              <table className="table table-compact">
                <thead>
                  <tr>
                    <th scope="col">Version</th>
                    <th scope="col">Digest</th>
                    <th scope="col">Locked at</th>
                    <th scope="col" className="r">
                      Journal seq
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {versions.map((v) => (
                    <tr key={v.version}>
                      <td>
                        v{v.version} {v.version === lock.current && <Chip>current</Chip>}
                      </td>
                      <td>
                        <Digest value={v.digest} length={16} />
                      </td>
                      <td>{fmtDate(v.locked_at)}</td>
                      <td className="r num">{v.journal_seq}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </TableWrap>
          )}
        </>
      )}
    </Section>
  )
}

function Plan({ prereg }) {
  return (
    <Section title="Plan" id="plan">
      <KeyValues
        items={[
          ['Hypothesis', <span key="h">{prereg.hypothesis_id && <code className="id">{prereg.hypothesis_id}</code>} {prereg.hypothesis}</span>],
          prereg.rationale && ['Rationale', prereg.rationale],
          ['Treatment', <code key="t">{prereg.treatment}</code>],
          [
            'Baselines',
            <span key="b" className="ids">
              {(prereg.baselines ?? []).map((b) => (
                <code key={b}>{b}</code>
              ))}
            </span>,
          ],
          ['Metrics', (prereg.metrics ?? []).join(', ') || '—'],
          ['Datasets', (prereg.datasets ?? []).join(', ') || '—'],
          [
            'Commands',
            (prereg.commands ?? []).length === 0 ? (
              '—'
            ) : (
              <ul key="c" className="plain-list">
                {prereg.commands.map((c) => (
                  <li key={c.id}>
                    <code className="id">{c.id}</code> <code>{(c.argv ?? []).join(' ')}</code>
                    {c.timeout_s ? <span className="muted"> · timeout {c.timeout_s}s</span> : null}
                  </li>
                ))}
              </ul>
            ),
          ],
          prereg.parent_digest && ['Parent digest', <Digest key="p" value={prereg.parent_digest} />],
          ['Synthetic demo', <YesNo key="s" value={prereg.synthetic_demo} />],
        ]}
      />
    </Section>
  )
}

function Predictions({ predictions }) {
  return (
    <Section title="Predictions" id="predictions" aside={<span className="muted">{predictions.length} registered</span>}>
      <TableWrap label="Predictions">
        <table className="table">
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Statement</th>
              <th scope="col">Metric</th>
              <th scope="col">Direction</th>
              <th scope="col" className="r">
                Min effect
              </th>
              <th scope="col" className="r">
                Expected SD
              </th>
              <th scope="col">Confirmatory</th>
              <th scope="col">Added in</th>
            </tr>
          </thead>
          <tbody>
            {predictions.map((p) => (
              <tr key={p.id}>
                <td>
                  <code className="id">{p.id}</code>
                </td>
                <td className="cell-wide">{p.statement}</td>
                <td>{p.metric}</td>
                <td>
                  <code>{directionText(p)}</code>
                </td>
                <td className="r num">{fmtNum(p.min_effect)}</td>
                <td className="r num">{fmtNum(p.expected_sd)}</td>
                <td>
                  <YesNo value={p.confirmatory} yes="confirmatory" no="exploratory" />
                </td>
                <td>v{p.added_in_version ?? 1}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </TableWrap>
    </Section>
  )
}

function KillCriteria({ criteria }) {
  return (
    <Section title="Kill criteria" id="kill-criteria">
      {criteria.length === 0 ? (
        <p className="muted">None registered.</p>
      ) : (
        <ul className="kill-list">
          {criteria.map((k) => (
            <li key={k.id}>
              <code className="id">{k.id}</code> {k.description}
              <div className="cell-sub">
                rule: <code>{killRule(k)}</code>
              </div>
            </li>
          ))}
        </ul>
      )}
    </Section>
  )
}

function Power({ prereg }) {
  const pa = prereg.power_analysis ?? {}
  const per = pa.per_prediction ?? {}
  return (
    <Section
      title="Power analysis"
      id="power"
      aside={
        <span className="muted">
          α = {prereg.alpha ?? '—'} · power = {prereg.power ?? '—'} · feasible <YesNo value={pa.feasible} />
        </span>
      }
    >
      <div className="power-head">
        <div>
          <div className="lock-label">seeds per arm</div>
          <div className="lock-value">{prereg.seeds_per_arm ?? pa.seeds_per_arm ?? '—'}</div>
        </div>
        {pa.formula && (
          <div className="power-formula">
            <div className="lock-label">formula</div>
            <code>{pa.formula}</code>
          </div>
        )}
      </div>
      {Object.keys(per).length > 0 && (
        <TableWrap label="Per-prediction power">
          <table className="table table-compact">
            <thead>
              <tr>
                <th scope="col">Prediction</th>
                <th scope="col" className="r">
                  <span className="nocase">α</span> per test
                </th>
                <th scope="col" className="r">
                  d
                </th>
                <th scope="col" className="r">
                  n per arm
                </th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(per).map(([id, v]) => (
                <tr key={id}>
                  <td>
                    <code className="id">{id}</code>
                  </td>
                  <td className="r num">{fmtNum(v.alpha_per_test)}</td>
                  <td className="r num">{fmtNum(v.d)}</td>
                  <td className="r num">{v.n ?? '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableWrap>
      )}
      {pa.problems?.length > 0 && (
        <ul className="problems">
          {pa.problems.map((p) => (
            <li key={p}>{p}</li>
          ))}
        </ul>
      )}
    </Section>
  )
}

function deviationDetail(d) {
  const parts = []
  if (d.id) parts.push(d.id)
  if (d.field) parts.push(`${d.field}: ${prettyJson(d.old)} → ${prettyJson(d.new)}`)
  return parts.join(' · ')
}

function Deviations({ deviations }) {
  return (
    <Section title="Deviations" id="deviations">
      {deviations.length === 0 ? (
        <p className="muted">None. The plan has not been amended since it was locked.</p>
      ) : (
        <ol className="deviations">
          {deviations.map((rec) => (
            <li key={rec.version}>
              <div>
                <strong>v{rec.version}</strong> <span className="muted">reason:</span> {rec.reason}
              </div>
              <ul className="plain-list">
                {(rec.deviations ?? []).map((d, i) => (
                  <li key={i}>
                    <Chip>{label(d.kind)}</Chip> <span>{deviationDetail(d)}</span>
                    {d.post_result && <Chip tone="warn">after results</Chip>}
                    {d.demoted_to_exploratory && <Chip tone="warn">demoted to exploratory</Chip>}
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ol>
      )}
    </Section>
  )
}
