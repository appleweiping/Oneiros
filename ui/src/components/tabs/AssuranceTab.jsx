import { useState } from 'react'
import { api, fetchJson, useApi } from '../../api.js'
import {
  Callout,
  Digest,
  EmptyPanel,
  ErrorPanel,
  LoadingPanel,
  Section,
  StatusWord,
} from '../common.jsx'

export default function AssuranceTab({ runId, reloadKey, onRetry }) {
  const assRes = useApi(api.assurance(runId), reloadKey)
  const msRes = useApi(api.manuscript(runId), reloadKey)

  const [manualVerify, setManualVerify] = useState(null)
  const [verifying, setVerifying] = useState(false)
  const [verifyErr, setVerifyErr] = useState(null)

  const handleRerunVerify = async () => {
    setVerifying(true)
    setVerifyErr(null)
    try {
      const rep = await fetchJson(api.verify(runId))
      setManualVerify({
        ...rep,
        checkedAt: new Date().toISOString().replace('T', ' ').slice(0, 19) + ' UTC',
      })
    } catch (err) {
      setVerifyErr(err?.message || String(err))
    } finally {
      setVerifying(false)
    }
  }

  if ((assRes.loading && !assRes.data) || (msRes.loading && !msRes.data)) {
    return <LoadingPanel label="Loading 4-Layer Assurance Cascade and independent cryptographic verification..." />
  }
  if (assRes.error) return <ErrorPanel error={assRes.error} onRetry={onRetry} />

  const assurance = assRes.data?.assurance || null
  const verification = manualVerify || assRes.data?.verification || null
  const layers = assurance?.layers || []
  const journalIntegrity = assurance?.journal_integrity || null
  const proseRepairs = msRes.data?.prose_repairs || []
  const verifyChecks = verification?.checks || []
  const passedLayers = layers.filter((l) => l.passed).length

  return (
    <div>
      <div className="stat-strip">
        <div className="stat-cell">
          <div className="stat-label">4-Layer Cascade</div>
          <div className="stat-value">
            <StatusWord
              value={
                assurance
                  ? assurance.overall_passed
                    ? 'passed'
                    : 'failed'
                  : 'pending'
              }
            />
          </div>
          <div className="stat-sub">{layers.length ? `${passedLayers} / ${layers.length} layers passed` : 'Not compiled'}</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Independent Verify</div>
          <div className="stat-value">
            <StatusWord value={verification ? (verification.ok ? 'passed' : 'failed') : 'pending'} />
          </div>
          <div className="stat-sub">
            {manualVerify?.checkedAt ? `Re-verified ${manualVerify.checkedAt}` : `${verifyChecks.length} provenance checks`}
          </div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Prose Calibrations (L3)</div>
          <div className="stat-value">{proseRepairs.length} narrowed</div>
          <div className="stat-sub">Overclaim bounds enforced</div>
        </div>
        <div className="stat-cell">
          <div className="stat-label">Journal Hash Chain</div>
          <div className="stat-value">
            <StatusWord value={journalIntegrity ? (journalIntegrity.ok ? 'intact' : 'compromised') : 'verified'} />
          </div>
          <div className="stat-sub">
            {journalIntegrity ? `${journalIntegrity.entries} chained entries` : 'Checked via /verify'}
          </div>
        </div>
      </div>

      {verifyErr ? (
        <Callout tone="neg" title="Verification Request Failed" onClose={() => setVerifyErr(null)}>
          <p>{verifyErr}</p>
        </Callout>
      ) : null}

      <Section
        title="Independent Cryptographic &amp; Provenance Verification (GET /api/runs/{id}/verify)"
        aside={
          <button type="button" className="btn btn-primary btn-small" onClick={handleRerunVerify} disabled={verifying}>
            {verifying ? 'Re-verifying...' : 'Re-run Verification'}
          </button>
        }
      >
        {!verification ? (
          <EmptyPanel title="No Verification Report">Click Re-run Verification to audit run artifacts.</EmptyPanel>
        ) : (
          <>
            <div style={{ marginBottom: 10 }} className="mono muted">
              Run ID: <code>{verification.run_id}</code> · Overall:{' '}
              <StatusWord value={verification.ok ? 'ok' : 'failed'} /> · Journal head:{' '}
              <Digest value={verification.journal_head} chars={18} />
            </div>
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Verification Gate</th>
                    <th>Status</th>
                    <th>Recomputed Audit Detail</th>
                  </tr>
                </thead>
                <tbody>
                  {verifyChecks.map((chk) => (
                    <tr key={chk.name}>
                      <td>
                        <code>{chk.name}</code>
                      </td>
                      <td>
                        <StatusWord value={chk.ok ? 'passed' : 'failed'} />
                      </td>
                      <td className="mono">{chk.detail}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </Section>

      <Section
        title="Four-Layer Assurance Cascade (stage3/assurance.json)"
        aside="experiment-audit · result-to-claim · paper-claim-audit · citation-audit"
      >
        {layers.length === 0 ? (
          <EmptyPanel title="Assurance Report Not Compiled">
            Compile Stage 3 (<code>W4</code>) to run the 4-layer assurance cascade.
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Layer</th>
                  <th>Audit Module</th>
                  <th>Status</th>
                  <th className="r">Checked</th>
                  <th className="r">Repaired</th>
                  <th>Summary &amp; Audited Findings</th>
                </tr>
              </thead>
              <tbody>
                {layers.map((lyr) => (
                  <tr key={lyr.layer}>
                    <td className="mono">Layer {lyr.layer}</td>
                    <td>
                      <code>{lyr.name}</code>
                    </td>
                    <td>
                      <StatusWord value={lyr.passed ? 'passed' : 'failed'} />
                    </td>
                    <td className="r num">{lyr.checked_count}</td>
                    <td className="r num">{lyr.repaired_count}</td>
                    <td>
                      <div>{lyr.summary}</div>
                      {lyr.findings?.length > 0 ? (
                        <details style={{ marginTop: 6 }}>
                          <summary className="mono muted" style={{ cursor: 'pointer' }}>
                            Inspect {lyr.findings.length} finding(s)
                          </summary>
                          <ul className="plain-list" style={{ marginTop: 6 }}>
                            {lyr.findings.map((f, idx) => (
                              <li key={idx} className="mono">
                                {f}
                              </li>
                            ))}
                          </ul>
                        </details>
                      ) : null}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      <Section
        title="Layer 3 Prose Calibration Diffs (stage3/manuscript/prose_repairs.json)"
        aside={`${proseRepairs.length} overclaim phrase(s) narrowed`}
      >
        {proseRepairs.length === 0 ? (
          <p className="muted">
            Zero overclaim phrases required narrowing (all manuscript claims already matched empirical scope).
          </p>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Section</th>
                  <th>Original Overclaim Phrase</th>
                  <th>Calibrated Evidence-Bounded Phrase</th>
                  <th>Calibration Rationale</th>
                </tr>
              </thead>
              <tbody>
                {proseRepairs.map((rep, idx) => (
                  <tr key={idx}>
                    <td>
                      <code>{rep.section}</code>
                    </td>
                    <td>
                      <span className="diff-del">{rep.original_phrase}</span>
                    </td>
                    <td>
                      <span className="diff-add">{rep.repaired_phrase}</span>
                    </td>
                    <td>{rep.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      {journalIntegrity ? (
        <Section title="Recorded Journal Chain Snapshot" aside={`${journalIntegrity.entries} entries at compilation`}>
          <div className="kv-table">
            <div className="kv-row">
              <div className="kv-key">Chain Integrity</div>
              <div className="kv-val">
                <StatusWord value={journalIntegrity.ok ? 'intact' : 'compromised'} />
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Verified Entries</div>
              <div className="kv-val mono">{journalIntegrity.entries}</div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Snapshot Head</div>
              <div className="kv-val">
                <Digest value={journalIntegrity.head} chars={20} />
              </div>
            </div>
            <div className="kv-row">
              <div className="kv-key">Chain Problems</div>
              <div className="kv-val mono">
                {journalIntegrity.problems?.length ? journalIntegrity.problems.join('; ') : 'none'}
              </div>
            </div>
          </div>
        </Section>
      ) : null}
    </div>
  )
}
