import { fmtPct, label } from '../format.js'
import { ErrorState, KeyValues, Loading, Section, TableWrap, YesNo } from './common.jsx'

const ROLE_ORDER = ['proposer', 'adversary', 'judge', 'writer']

const ROLE_HELP = {
  proposer: 'drafts hypotheses and the pre-registration',
  adversary: 'tries to kill each hypothesis with cited prior work',
  judge: 'ranks survivors in a position-swapped tournament',
  writer: 'drafts report prose; the calibrator caps every claim',
}

export default function SettingsView({ status, onRetry }) {
  if (status.loading) return <Loading what="Loading status" />
  if (status.error) return <ErrorState error={status.error} onRetry={onRetry} />
  const data = status.data ?? {}
  const roles = data.roles ?? {}
  const names = [...ROLE_ORDER.filter((r) => roles[r]), ...Object.keys(roles).filter((r) => !ROLE_ORDER.includes(r))]
  const t = data.thresholds ?? {}
  const lit = data.literature ?? {}
  const problems = data.cross_family_problems ?? []

  return (
    <div className="page">
      <header className="page-head">
        <h1>Settings &amp; status</h1>
        <p className="muted">
          Read from the API environment. Key values are never sent to the browser; only whether a key is configured.
        </p>
      </header>

      <Section title="Model roles" id="roles">
        <TableWrap label="Model roles">
          <table className="table">
            <thead>
              <tr>
                <th scope="col">Role</th>
                <th scope="col">Provider</th>
                <th scope="col">Model</th>
                <th scope="col">Family</th>
                <th scope="col">Endpoint host</th>
                <th scope="col">Key variable</th>
                <th scope="col">Key configured</th>
              </tr>
            </thead>
            <tbody>
              {names.map((name) => {
                const r = roles[name] ?? {}
                return (
                  <tr key={name}>
                    <th scope="row">
                      <div>{name}</div>
                      {ROLE_HELP[name] && <div className="cell-sub">{ROLE_HELP[name]}</div>}
                    </th>
                    <td>{r.provider ?? '—'}</td>
                    <td>
                      <code>{r.model ?? '—'}</code>
                    </td>
                    <td>{r.family ?? '—'}</td>
                    <td>
                      <code>{r.endpoint_host || '—'}</code>
                    </td>
                    <td>
                      <code>{r.key_env || '—'}</code>
                    </td>
                    <td>
                      <YesNo value={r.key_configured} />
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </TableWrap>
      </Section>

      <Section title="Cross-family rule" id="crossfamily">
        <p className="muted">
          The adversary and judge must come from a different model family than the proposer, so a model never grades
          its own work.
        </p>
        <KeyValues
          items={[
            ['State', data.cross_family_ok ? <span className="yesno yes">satisfied</span> : <span className="yesno no">violated</span>],
            ['Same-family override', <YesNo key="o" value={data.allow_same_family} yes="allowed" no="not allowed" />],
          ]}
        />
        {problems.length > 0 && (
          <ul className="problems">
            {problems.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        )}
      </Section>

      <Section title="Thresholds" id="thresholds">
        <KeyValues
          items={[
            ['α (family-wise)', t.alpha ?? '—'],
            ['Target power', t.power !== undefined ? fmtPct(t.power) : '—'],
            ['Seeds per arm', `${t.min_seeds ?? '—'} – ${t.max_seeds ?? '—'}`],
            ['Minimum baselines', t.min_baselines ?? '—'],
            ['Duplicate similarity threshold', t.duplicate_threshold ?? '—'],
          ]}
        />
      </Section>

      {Object.keys(lit).length > 0 && (
        <Section title="Literature sources" id="literature">
          <KeyValues
            items={Object.entries(lit).map(([k, v]) => [
              label(k),
              typeof v === 'boolean' ? <YesNo key={k} value={v} /> : String(v),
            ])}
          />
        </Section>
      )}
    </div>
  )
}
