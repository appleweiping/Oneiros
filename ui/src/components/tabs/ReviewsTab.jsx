import { api, useApi } from '../../api.js'
import { fmtNum, fmtScore, fmtSigned, isNum, rubricLabel } from '../../format.js'
import {
  Callout,
  EmptyPanel,
  ErrorPanel,
  LinearBar,
  LoadingPanel,
  Section,
  StatusWord,
} from '../common.jsx'

export default function ReviewsTab({ runId, reloadKey, onRetry }) {
  const revRes = useApi(api.reviews(runId), reloadKey)

  if (revRes.loading && !revRes.data) {
    return <LoadingPanel label="Loading Stage 2 (W3) Stateless Cold-Thread Adversarial Review History..." />
  }
  if (revRes.error) return <ErrorPanel error={revRes.error} onRetry={onRetry} />

  const data = revRes.data || {}
  const rounds = data.rounds || []
  const delta =
    isNum(data.initial_score) && isNum(data.final_score)
      ? data.final_score - data.initial_score
      : null

  return (
    <div>
      <div className="stat-strip">
        <div className="stat-cell">
          <div className="stat-label">Initial Score</div>
          <div className="stat-value">{fmtScore(data.initial_score)} / 10</div>
          <div className="stat-sub">Round 1 cold-thread baseline</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Final Score</div>
          <div className="stat-value">{fmtScore(data.final_score)} / 10</div>
          <div className="stat-sub">Net delta: {fmtSigned(delta, 2)}</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Loop Convergence</div>
          <div className="stat-value">
            <StatusWord value={data.converged ? 'converged' : rounds.length ? 'max_rounds_reached' : 'pending'} />
          </div>
          <div className="stat-sub">{rounds.length} round(s) executed</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Cross-Family Reviewer</div>
          <div className="stat-value">{data.reviewer_model || '--'}</div>
          <div className="stat-sub">Family: {data.reviewer_family || '--'}</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Cold-Thread Protocol</div>
          <div className="stat-value">
            <StatusWord value={data.cold_thread_protocol ? 'enforced' : 'standard'} />
          </div>
          <div className="stat-sub">Stateless context per round</div>
        </div>
      </div>

      {data.refinement_notes?.length ? (
        <Section title="Cross-Round Refinement Summary" aside={`${data.refinement_notes.length} note(s)`}>
          <ul className="plain-list">
            {data.refinement_notes.map((note, idx) => (
              <li key={idx}>{note}</li>
            ))}
          </ul>
        </Section>
      ) : null}

      {rounds.length === 0 ? (
        <EmptyPanel title="No Adversarial Review Rounds Recorded">
          Stage 2 (<code>W3</code>) cold-thread cross-family review has not executed for this run yet.
        </EmptyPanel>
      ) : (
        rounds.map((rnd) => {
          const scoreEntries = Object.entries(rnd.scores || {})
          const weaknesses = rnd.weaknesses || []
          const actions = rnd.actions_taken || []

          return (
            <article key={rnd.round_index} className="round-card">
              <div className="round-card-head">
                <div>
                  <strong>Round {rnd.round_index}</strong>
                  <span className="muted"> · Reviewer: </span>
                  <code>{rnd.reviewer_model}</code>
                  <span className="mono muted"> ({rnd.reviewer_family})</span>
                </div>
                <div className="section-aside">
                  <span>
                    cold_thread_nonce: <code>{rnd.cold_thread_nonce}</code>
                  </span>
                  <span>
                    Overall: <strong className="mono">{fmtScore(rnd.overall_score)} / 10</strong>
                  </span>
                  <span>
                    Decision: <StatusWord value={rnd.decision} />
                  </span>
                  <span>
                    State: <StatusWord value={rnd.converged ? 'converged' : 'refining'} />
                  </span>
                </div>
              </div>

              <div className="round-card-body">
                <Callout tone="warn" title="Senior Area Chair Kill Memo">
                  <p>{rnd.kill_memo || 'No kill memo text recorded.'}</p>
                </Callout>

                <div>
                  <h3 style={{ marginBottom: 8 }}>
                    Seven-Dimension Adversarial Rubric ({scoreEntries.length} dimensions)
                  </h3>
                  <div className="table-wrap">
                    <table className="table">
                      <thead>
                        <tr>
                          <th>Rubric Dimension</th>
                          <th className="r">Score (0-10)</th>
                          <th>Profile</th>
                        </tr>
                      </thead>
                      <tbody>
                        {scoreEntries.map(([dim, val]) => (
                          <tr key={dim}>
                            <td className="cell-title">{rubricLabel(dim)}</td>
                            <td className="r num">{fmtNum(val, 2)} / 10</td>
                            <td>
                              <LinearBar value={val} max={10} />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                <div>
                  <h3 style={{ marginBottom: 8 }}>Identified Weaknesses ({weaknesses.length})</h3>
                  {weaknesses.length === 0 ? (
                    <p className="muted">Zero blocking weaknesses raised in this round.</p>
                  ) : (
                    <div className="table-wrap">
                      <table className="table">
                        <thead>
                          <tr>
                            <th>ID</th>
                            <th>Severity</th>
                            <th>Fix Type</th>
                            <th className="r">Est. GPU Hours</th>
                            <th>Weakness Description</th>
                            <th>Actionable Remediation</th>
                          </tr>
                        </thead>
                        <tbody>
                          {weaknesses.map((w, i) => (
                            <tr key={w.id || i}>
                              <td>
                                <code>{w.id || `W${i + 1}`}</code>
                              </td>
                              <td>
                                <StatusWord value={w.severity} />
                              </td>
                              <td className="mono">{w.fix_type || '--'}</td>
                              <td className="r num">{fmtNum(w.estimated_gpu_hours, 2)}</td>
                              <td>{w.description}</td>
                              <td>{w.actionable_fix}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>

                <div>
                  <h3 style={{ marginBottom: 6 }}>Budget-Bounded Actions Executed</h3>
                  {actions.length === 0 ? (
                    <p className="muted">Score target satisfied; loop converged without additional mutations.</p>
                  ) : (
                    <ul className="plain-list">
                      {actions.map((act, idx) => (
                        <li key={idx}>{act}</li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </article>
          )
        })
      )}
    </div>
  )
}
