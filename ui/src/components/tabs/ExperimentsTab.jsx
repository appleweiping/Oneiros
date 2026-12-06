import { api, useApi } from '../../api.js'
import { fmtNum, fmtP, fmtSigned } from '../../format.js'
import CiBar from '../CiBar.jsx'
import {
  Callout,
  CopyButton,
  Digest,
  EmptyPanel,
  ErrorPanel,
  LoadingPanel,
  Section,
  StatusWord,
} from '../common.jsx'

export default function ExperimentsTab({ runId, reloadKey, onRetry }) {
  const expRes = useApi(api.experiments(runId), reloadKey)

  if (expRes.loading && !expRes.data) {
    return <LoadingPanel label="Loading Stage 2 (W2) experiment plan, debugger trace, and statistical ledger..." />
  }
  if (expRes.error) return <ErrorPanel error={expRes.error} onRetry={onRetry} />

  const data = expRes.data || {}
  const plan = data.plan || {}
  const ledger = data.ledger || null
  const repairs = data.repairs || []
  const evalAudit = data.eval_audit || null
  const scriptCode = data.script_code || ''

  const comparisons = ledger?.comparisons || []
  const armSummaries = ledger?.arm_summaries ? Object.values(ledger.arm_summaries) : []
  const metricNames = ledger
    ? [ledger.primary_metric, ...(ledger.secondary_metrics || [])].filter(Boolean)
    : []
  const scriptLines = scriptCode ? scriptCode.split('\n').length : 0

  return (
    <div>
      {evalAudit ? (
        <Callout
          tone={evalAudit.passed ? 'pos' : 'neg'}
          title={`Layer 1 Static & Cold-Thread Experiment Audit (${evalAudit.name || 'experiment-audit'})`}
        >
          <p>
            Status: <StatusWord value={evalAudit.passed ? 'passed' : 'failed'} /> — {evalAudit.summary}
          </p>
        </Callout>
      ) : null}

      <Section
        title="Experiment Plan &amp; Provenance Metadata (stage2/plan.json)"
        aside={plan.idea_id ? `Hypothesis ${plan.idea_id}` : 'Stage 2 Plan'}
      >
        {!plan.primary_metric && !ledger ? (
          <EmptyPanel title="Stage 2 Not Reached">
            Experiment synthesis and execution have not been recorded for this run yet.
          </EmptyPanel>
        ) : (
          <div className="kv-table">
            <div className="kv-row">
              <div className="kv-key">Experiment Title</div>
              <div className="kv-val">{plan.title || ledger?.title || '--'}</div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Primary Metric</div>
              <div className="kv-val">
                <code>{plan.primary_metric || ledger?.primary_metric}</code> (
                {(plan.higher_is_better ?? ledger?.higher_is_better) ? 'higher is better' : 'lower is better'}, min
                improvement {fmtNum(plan.min_improvement, 4)})
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Secondary Metrics</div>
              <div className="kv-val mono">
                {(plan.secondary_metrics || ledger?.secondary_metrics || []).join(', ') || '--'}
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Treatment Arm</div>
              <div className="kv-val">
                <code>{plan.treatment_arm || '--'}</code>
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Baseline Arms</div>
              <div className="kv-val mono">{(plan.baseline_arms || []).join(', ') || '--'}</div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Ablation Arms</div>
              <div className="kv-val mono">{(plan.ablation_arms || []).join(', ') || '--'}</div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Datasets / Regimes</div>
              <div className="kv-val">
                <div className="mono">{(plan.datasets || ledger?.datasets || []).join(', ') || '--'}</div>
                {ledger?.dataset_summary ? <div className="cell-sub">{ledger.dataset_summary}</div> : null}
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Execution &amp; Seeds</div>
              <div className="kv-val mono">
                {ledger ? (
                  <>
                    {ledger.n_seeds} seeds · backend={ledger.backend} · runtime={fmtNum(ledger.runtime_s, 3)}s ·
                    ratchet=<StatusWord value={ledger.ratchet_accepted ? 'accepted' : 'rejected'} />
                  </>
                ) : (
                  `${plan.seeds || '--'} planned seeds`
                )}
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Script SHA-256</div>
              <div className="kv-val">
                <Digest value={ledger?.script_sha256} />
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Raw Results SHA-256</div>
              <div className="kv-val">
                {ledger?.result_file ? <code style={{ marginRight: 6 }}>{ledger.result_file}</code> : null}
                <Digest value={ledger?.result_sha256} />
              </div>
            </div>
          </div>
        )}
      </Section>

      <Section
        title="Self-Healing Debugger Trace (stage2/repairs.json)"
        aside={`${repairs.length} repair attempt(s)`}
      >
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Attempt</th>
                <th>Error Class</th>
                <th>Applied Remediation &amp; Traceback</th>
                <th>Status</th>
                <th>Repaired Script Digest</th>
              </tr>
            </thead>
            <tbody>
              {repairs.length === 0 ? (
                <tr>
                  <td colSpan={5} className="muted">
                    Zero runtime repairs required (clean first-pass M0 sanity check execution).
                  </td>
                </tr>
              ) : (
                repairs.map((r) => (
                  <tr key={r.attempt}>
                    <td className="mono">Attempt {r.attempt}</td>
                    <td>
                      <code>{r.error_class}</code>
                    </td>
                    <td>
                      <div className="cell-title">{r.fix_summary}</div>
                      {r.error_excerpt ? (
                        <details style={{ marginTop: 6 }}>
                          <summary className="mono muted" style={{ cursor: 'pointer' }}>
                            Inspect M0 traceback excerpt
                          </summary>
                          <pre className="code-block" style={{ marginTop: 6 }}>
                            {r.error_excerpt}
                          </pre>
                        </details>
                      ) : null}
                    </td>
                    <td>
                      <StatusWord value={r.succeeded ? 'succeeded' : 'failed'} />
                    </td>
                    <td>
                      <Digest value={r.repaired_sha256} chars={14} />
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Section>

      <Section
        title="Recomputed Multi-Seed Statistical Ledger (stage2/ledger.json)"
        aside={
          ledger
            ? `${comparisons.length} pairwise comparison(s) across ${ledger.n_seeds} seeds`
            : 'No ledger recorded yet'
        }
      >
        {!ledger ? (
          <EmptyPanel title="No Statistical Ledger">
            Run Stage 2 experiments to compute multi-seed bootstrap intervals and Holm-Bonferroni adjusted p-values.
          </EmptyPanel>
        ) : (
          <>
            <div className="table-wrap" style={{ marginBottom: armSummaries.length > 0 ? 16 : 0 }}>
              <table className="table">
                <thead>
                  <tr>
                    <th>Claim</th>
                    <th>Comparison</th>
                    <th className="r">Means</th>
                    <th className="r">Gain</th>
                    <th className="r">95% CI</th>
                    <th>Interval Plot</th>
                    <th className="r">Holm p</th>
                    <th className="r">Hedges g</th>
                    <th>Verdict</th>
                  </tr>
                </thead>
                <tbody>
                  {comparisons.map((c) => (
                    <tr key={c.claim_id}>
                      <td>
                        <code>{c.claim_id}</code>
                      </td>
                      <td>
                        <div>
                          <code>{c.treatment}</code> <span className="muted">vs</span> <code>{c.comparator}</code>
                        </div>
                        <div className="cell-sub mono">
                          {c.comparison_type} · metric: {c.metric}
                        </div>
                      </td>
                      <td className="r num" style={{ whiteSpace: 'nowrap' }}>
                        {fmtNum(c.treatment_mean, 4)} vs {fmtNum(c.comparator_mean, 4)}
                      </td>
                      <td className="r num" style={{ whiteSpace: 'nowrap' }}>
                        <strong>{fmtSigned(c.directed_gain, 4)}</strong>
                      </td>
                      <td className="r num" style={{ whiteSpace: 'nowrap' }}>
                        [{fmtSigned(c.ci_95?.[0], 4)}, {fmtSigned(c.ci_95?.[1], 4)}]
                      </td>
                      <td>
                        <CiBar
                          ci={c.ci_95}
                          estimate={c.directed_gain}
                          minEffect={plan.min_improvement}
                          verdict={c.verdict}
                        />
                      </td>
                      <td className="r num">{fmtP(c.p_holm)}</td>
                      <td className="r num">{fmtNum(c.hedges_g, 2)}</td>
                      <td>
                        <StatusWord value={c.verdict} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {armSummaries.length > 0 ? (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Experiment Arm</th>
                      <th>Role</th>
                      <th className="r">Seeds</th>
                      {metricNames.map((mName) => (
                        <th key={mName} className="r">
                          {mName} (mean +/- sd)
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {armSummaries.map((armObj) => (
                      <tr
                        key={armObj.arm}
                        className={armObj.role === 'treatment' ? 'row-selected' : ''}
                      >
                        <td>
                          <code>{armObj.arm}</code>
                        </td>
                        <td className="mono">{armObj.role}</td>
                        <td className="r num">{armObj.n_seeds}</td>
                        {metricNames.map((mName) => {
                          const stat = armObj.metrics?.[mName]
                          return (
                            <td key={mName} className="r num">
                              {stat ? `${fmtNum(stat.mean, 4)} +/- ${fmtNum(stat.sd, 4)}` : '--'}
                            </td>
                          )
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}
          </>
        )}
      </Section>

      <details className="details-box">
        <summary className="details-summary">
          <span>
            Executed Experiment Source (<code>{plan.script_relpath || 'stage2/workspace/run_experiment.py'}</code>,{' '}
            {scriptLines} lines)
          </span>
          <span className="mono muted">Toggle Source</span>
        </summary>
        <div className="details-content">
          {scriptCode ? (
            <>
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 8 }}>
                <CopyButton text={scriptCode} label="Copy Python Script" />
              </div>
              <pre className="code-block code-scroll">{scriptCode}</pre>
            </>
          ) : (
            <p className="muted">No experiment script file found on disk.</p>
          )}
        </div>
      </details>
    </div>
  )
}
