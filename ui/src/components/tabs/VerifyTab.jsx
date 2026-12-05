import { useState } from 'react'
import { api, useApi } from '../../api.js'
import { label } from '../../format.js'
import { Digest, Resource, Section } from '../common.jsx'

export default function VerifyTab({ runId, reload, onRefresh }) {
  const [rerun, setRerun] = useState(0)
  const res = useApi(api.part(runId, 'verify'), `${reload}.${rerun}`)
  return (
    <Resource res={res} onRetry={onRefresh} notReached="This run cannot be verified.">
      {(data) => <Verify data={data} onRerun={() => setRerun((n) => n + 1)} />}
    </Resource>
  )
}

function checkState(c) {
  if (c.skipped) return 'skip'
  return c.ok ? 'ok' : 'fail'
}

function Verify({ data, onRerun }) {
  const checks = data.checks ?? []
  const failed = checks.filter((c) => !c.ok && !c.skipped).length
  return (
    <Section
      title="Verification"
      id="verify"
      aside={
        <button type="button" className="btn btn-small" onClick={onRerun}>
          Re-run checks
        </button>
      }
    >
      <div className={`verify-summary ${data.ok ? 'verify-ok' : 'verify-fail'}`} role="status">
        <strong>{data.ok ? 'All checks passed' : `${failed} check${failed === 1 ? '' : 's'} failed`}</strong>
        <span className="muted">
          journal head <Digest value={data.journal_head} length={16} />
        </span>
      </div>
      <p className="muted note">
        The server re-walks the journal hash chain, re-hashes each locked pre-registration version and result file, and
        recomputes the ledger from the raw results. Equivalent to <code>exante verify {data.run_id}</code>.
        {data.synthetic_demo && ' Passing checks show integrity of a synthetic demo, not scientific validity.'}
      </p>
      <ul className="checks">
        {checks.map((c) => {
          const state = checkState(c)
          return (
            <li key={c.name} className={`check check-${state}`}>
              <span className={`check-mark check-mark-${state}`}>{state}</span>
              <span className="check-name">{label(c.name)}</span>
              <span className="check-detail">{c.detail}</span>
            </li>
          )
        })}
      </ul>
    </Section>
  )
}
