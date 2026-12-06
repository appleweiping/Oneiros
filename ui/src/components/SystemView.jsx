import { Callout, ErrorPanel, LoadingPanel, Section, StatusWord } from './common.jsx'

export default function SystemView({ status, doctor, onRefresh }) {
  if ((status.loading && !status.data) || (doctor.loading && !doctor.data)) {
    return <LoadingPanel label="Querying /api/status and /api/doctor..." />
  }
  if (status.error) {
    return <ErrorPanel error={status.error} onRetry={onRefresh} />
  }
  if (doctor.error) {
    return <ErrorPanel error={doctor.error} onRetry={onRefresh} />
  }

  const st = status.data || {}
  const doc = doctor.data || {}
  const roles = st.roles || {}
  const indep = st.reviewer_independence || {}
  const budgets = st.budgets || {}
  const lit = st.literature || {}
  const checks = doc.checks || []
  const violations = indep.violations || []

  return (
    <div>
      <div className="page-header">
        <div className="page-header-copy">
          <h1>System Diagnostics &amp; Reviewer Independence</h1>
          <p className="page-header-sub">
            Environment-driven role routing, model-family separation enforcement, stateless cold-thread review
            guarantees, loop budgets, and runtime doctor verification.
          </p>
        </div>
        <div className="page-header-actions">
          <button type="button" className="btn" onClick={onRefresh}>
            Re-run Doctor
          </button>
        </div>
      </div>

      <div className="stat-strip">
        <div className="stat-cell">
          <div className="stat-label">Harness Version</div>
          <div className="stat-value">v{st.version || doc.version || '1.0.0'}</div>
          <div className="stat-sub">Effort preset: {st.effort || 'balanced'}</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Doctor Status</div>
          <div className="stat-value">
            <StatusWord value={doc.ok ? 'ok' : 'fail'} />
          </div>
          <div className="stat-sub">{checks.length} diagnostic checks</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Cross-Family Separation</div>
          <div className="stat-value">
            <StatusWord value={indep.cross_family_ok ? 'passed' : 'violation'} />
          </div>
          <div className="stat-sub">Executor vs Critic / Reviewer / Auditor</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Cold-Thread Protocol</div>
          <div className="stat-value">
            <StatusWord value={indep.cold_thread_enforced ? 'enforced' : 'disabled'} />
          </div>
          <div className="stat-sub">Fresh nonce per adversarial round</div>
        </div>
      </div>

      {violations.length > 0 ? (
        <Callout tone="warn" title="Cross-Family Independence Violations Detected">
          <ul className="plain-list">
            {violations.map((v, i) => (
              <li key={i}>{v}</li>
            ))}
          </ul>
        </Callout>
      ) : null}

      <Section
        title="Role-to-Model Routing Table"
        aside="Configured via ONEIROS_<ROLE>_MODEL environment variables"
      >
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Role</th>
                <th>Provider</th>
                <th>Model Identifier</th>
                <th>Inferred Model Family</th>
                <th>Credential Readiness</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(roles).map(([roleName, spec]) => (
                <tr key={roleName}>
                  <td>
                    <code>{roleName}</code>
                  </td>
                  <td className="mono">{spec.provider}</td>
                  <td>
                    <code>{spec.model}</code>
                  </td>
                  <td className="mono">{spec.family}</td>
                  <td>
                    <StatusWord value={spec.ready ? 'ready' : 'missing_key'} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section title="Reviewer Independence Rules" aside="Structural anti-sycophancy guarantees">
        <div className="kv-table">
          <div className="kv-row">
            <div className="kv-key">cross_family_ok</div>
            <div className="kv-val">
              <StatusWord value={String(Boolean(indep.cross_family_ok))} /> — Critic, Reviewer, and Auditor must not
              share inferred model lineage with Executor.
            </div>
          </div>
          <div className="kv-row">
            <div className="kv-key">cold_thread_enforced</div>
            <div className="kv-val">
              <StatusWord value={String(Boolean(indep.cold_thread_enforced))} /> — Each review round receives a fresh
              stateless context and cryptographic nonce.
            </div>
          </div>
          <div className="kv-row">
            <div className="kv-key">allow_same_family_override</div>
            <div className="kv-val">
              <code>{String(Boolean(indep.allow_same_family_override))}</code> (<code>ONEIROS_ALLOW_SAME_FAMILY</code>)
            </div>
          </div>
          <div className="kv-row">
            <div className="kv-key">active_violations</div>
            <div className="kv-val mono">{violations.length === 0 ? 'none (0 violations)' : violations.length}</div>
          </div>
        </div>
      </Section>

      <Section title="Loop Budgets &amp; External Capabilities" aside={`Effort profile: ${st.effort || 'balanced'}`}>
        <div className="kv-table">
          <div className="kv-row">
            <div className="kv-key">max_review_rounds</div>
            <div className="kv-val mono">{budgets.max_review_rounds ?? '--'}</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">target_score</div>
            <div className="kv-val mono">{budgets.target_score ?? '--'} / 10</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">max_repairs (Self-Healing)</div>
            <div className="kv-val mono">{budgets.max_repairs ?? '--'} attempts</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">seeds (Stage 2 Confirmatory)</div>
            <div className="kv-val mono">{budgets.seeds ?? '--'} seeds</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">pilot_seeds (Stage 1 Ratchet)</div>
            <div className="kv-val mono">{budgets.pilot_seeds ?? '--'} seeds</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">duplicate_threshold</div>
            <div className="kv-val mono">{budgets.duplicate_threshold ?? '--'}</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">ssh_configured</div>
            <div className="kv-val mono">{st.ssh_configured ? 'configured' : 'local_sandbox_only'}</div>
          </div>
          <div className="kv-row">
            <div className="kv-key">literature_apis</div>
            <div className="kv-val mono">
              openalex_polite={String(Boolean(lit.openalex_polite))}, semantic_scholar_key=
              {String(Boolean(lit.semantic_scholar_key))}
            </div>
          </div>
        </div>
      </Section>

      <Section title="Doctor Checks (/api/doctor)" aside={`${checks.filter((c) => c.status === 'ok').length} / ${checks.length} ok`}>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Check Name</th>
                <th>Status</th>
                <th>Diagnostic Detail</th>
              </tr>
            </thead>
            <tbody>
              {checks.map((c) => (
                <tr key={c.name}>
                  <td>
                    <code>{c.name}</code>
                  </td>
                  <td>
                    <StatusWord value={c.status} />
                  </td>
                  <td className="mono">{c.detail}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </div>
  )
}
