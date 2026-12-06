import { fmtNum, fmtUtc } from '../format.js'
import { runHref } from '../route.js'
import { Callout, EmptyPanel, ErrorPanel, LoadingPanel, Section, StatusWord } from './common.jsx'

export default function WikiView({ wiki, runs, onRefresh }) {
  if (wiki.loading && !wiki.data) {
    return <LoadingPanel label="Loading persistent Research Wiki snapshot..." />
  }
  if (wiki.error) {
    return <ErrorPanel error={wiki.error} onRetry={onRefresh} />
  }

  const snap = wiki.data?.snapshot || {}
  const diag = wiki.data?.diagnostics || {}
  const counts = snap.counts || {}
  const deadEnds = snap.dead_ends || []
  const experiments = snap.experiments || []
  const claims = snap.claims || []
  const knownRunIds = new Set((runs.data || []).map((r) => r.run_id))

  const stagePairs = Object.entries(diag.dead_ends_by_stage || {})

  return (
    <div>
      <div className="page-header">
        <div className="page-header-copy">
          <h1>Persistent Research Wiki</h1>
          <p className="page-header-sub">
            Cross-run institutional memory indexing literature papers, candidate hypotheses, anti-repetition dead ends,
            recomputed experiment summaries, and outer-loop meta-diagnostics.
          </p>
        </div>
        <div className="page-header-actions">
          <button type="button" className="btn" onClick={onRefresh}>
            Refresh Wiki
          </button>
        </div>
      </div>

      <div className="stat-strip">
        <div className="stat-cell">
          <div className="stat-label">Papers Indexed</div>
          <div className="stat-value">{counts.papers ?? 0}</div>
          <div className="stat-sub">Verified literature corpus</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Hypotheses Logged</div>
          <div className="stat-value">{counts.ideas ?? 0}</div>
          <div className="stat-sub">Across W1 discovery runs</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Documented Dead Ends</div>
          <div className="stat-value">{counts.dead_ends ?? 0}</div>
          <div className="stat-sub">Active TF-IDF collision guard</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Tracked Experiments</div>
          <div className="stat-value">{counts.experiments ?? 0}</div>
          <div className="stat-sub">{diag.total_self_healing_repairs ?? 0} total debugger repairs</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Audited Claims</div>
          <div className="stat-value">{counts.claims ?? 0}</div>
          <div className="stat-sub">Lineage-verified findings</div>
        </div>
      </div>

      <Section
        title="Outer-Loop Meta-Diagnostics (/meta-optimize)"
        aside={
          stagePairs.length > 0
            ? `Dead ends by stage: ${stagePairs.map(([k, v]) => `${k}=${v}`).join(', ')}`
            : 'Zero stage failures recorded'
        }
      >
        <Callout tone="pos" title="Harness Recommendations">
          <ul className="plain-list">
            {(diag.recommendations || []).map((rec, i) => (
              <li key={i}>{rec}</li>
            ))}
          </ul>
        </Callout>
      </Section>

      <Section
        title="Documented Dead Ends (Anti-Repetition Memory)"
        aside={`${deadEnds.length} entry(ies) shown`}
      >
        {deadEnds.length === 0 ? (
          <EmptyPanel title="No Dead Ends Recorded">
            Dead ends pruned by micro-pilots or prior runs are stored here to prevent repeat exploration.
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Dead-End ID</th>
                  <th>Hypothesis &amp; Method Attempted</th>
                  <th>Stage</th>
                  <th>Empirical Failure Reason</th>
                  <th>Source Run</th>
                  <th>Recorded</th>
                </tr>
              </thead>
              <tbody>
                {deadEnds.map((d) => (
                  <tr key={d.id}>
                    <td>
                      <code>{d.id}</code>
                    </td>
                    <td>
                      <div className="cell-title">{d.title}</div>
                      <div className="cell-sub">{d.method_summary}</div>
                    </td>
                    <td>
                      <StatusWord value={d.stage} />
                    </td>
                    <td>{d.failure_reason}</td>
                    <td className="mono">
                      {d.run_id && knownRunIds.has(d.run_id) ? (
                        <a href={runHref(d.run_id, 'discovery')}>{d.run_id}</a>
                      ) : (
                        <span className="muted">{d.run_id || '--'}</span>
                      )}
                    </td>
                    <td className="mono muted">{fmtUtc(d.recorded_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      <Section title="Tracked Multi-Seed Experiments" aside={`${experiments.length} experiment suite(s)`}>
        {experiments.length === 0 ? (
          <EmptyPanel title="No Experiments Recorded">
            Completed Stage 2 (<code>W2</code>) experiment ledgers are automatically indexed into the Research Wiki.
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>Experiment Title</th>
                  <th>Primary Metric</th>
                  <th className="r">Seeds</th>
                  <th className="r">Treatment Mean</th>
                  <th className="r">Best Baseline Mean</th>
                  <th className="r">Debugger Repairs</th>
                  <th>Ratchet</th>
                  <th>Recorded</th>
                </tr>
              </thead>
              <tbody>
                {experiments.map((ex, i) => (
                  <tr key={`${ex.run_id || 'exp'}-${i}`}>
                    <td className="mono">
                      {ex.run_id && knownRunIds.has(ex.run_id) ? (
                        <a href={runHref(ex.run_id, 'experiments')}>{ex.run_id}</a>
                      ) : (
                        ex.run_id || '--'
                      )}
                    </td>
                    <td className="cell-title">{ex.title}</td>
                    <td>
                      <code>{ex.primary_metric}</code>
                    </td>
                    <td className="r num">{ex.n_seeds}</td>
                    <td className="r num">{fmtNum(ex.treatment_mean, 4)}</td>
                    <td className="r num">{fmtNum(ex.best_baseline_mean, 4)}</td>
                    <td className="r num">{ex.repair_attempts ?? 0}</td>
                    <td>
                      <StatusWord value={ex.ratchet_accepted ? 'accepted' : 'rejected'} />
                    </td>
                    <td className="mono muted">{fmtUtc(ex.recorded_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      {claims.length > 0 ? (
        <Section title="Recent Audited Cross-Run Claims" aside={`${claims.length} claim record(s)`}>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Claim</th>
                  <th>Run ID</th>
                  <th>Scope</th>
                  <th>Statement</th>
                  <th>Verdict</th>
                </tr>
              </thead>
              <tbody>
                {claims.slice(0, 15).map((c, idx) => (
                  <tr key={`${c.run_id || 'r'}-${c.claim_id}-${idx}`}>
                    <td>
                      <code>{c.claim_id}</code>
                    </td>
                    <td className="mono">
                      {c.run_id && knownRunIds.has(c.run_id) ? (
                        <a href={runHref(c.run_id, 'assurance')}>{c.run_id}</a>
                      ) : (
                        c.run_id || '--'
                      )}
                    </td>
                    <td className="mono muted">{c.scope}</td>
                    <td>{c.statement}</td>
                    <td>
                      <StatusWord value={c.verdict} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      ) : null}
    </div>
  )
}
