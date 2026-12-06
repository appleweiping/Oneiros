import { api, useApi } from '../../api.js'
import { fmtNum, fmtSigned, shortDigest } from '../../format.js'
import {
  Callout,
  CopyButton,
  EmptyPanel,
  ErrorPanel,
  LinearBar,
  LoadingPanel,
  Section,
  StatusWord,
} from '../common.jsx'

export default function DiscoveryTab({ runId, reloadKey, onRetry }) {
  const gapsRes = useApi(api.gapGraph(runId), reloadKey)
  const hypsRes = useApi(api.hypotheses(runId), reloadKey)

  if ((gapsRes.loading && !gapsRes.data) || (hypsRes.loading && !hypsRes.data)) {
    return <LoadingPanel label="Loading Stage 1 (W1) Epistemic Gap Graph and Hypotheses..." />
  }
  if (gapsRes.error) return <ErrorPanel error={gapsRes.error} onRetry={onRetry} />
  if (hypsRes.error) return <ErrorPanel error={hypsRes.error} onRetry={onRetry} />

  const gapData = gapsRes.data || {}
  const hypData = hypsRes.data || {}
  const gaps = gapData.gaps || []
  const claims = gapData.claims || []
  const mermaid = gapData.mermaid || ''
  const hypotheses = hypData.hypotheses || []
  const corpus = hypData.corpus || []
  const selectedId = hypData.selected_idea_id || ''

  return (
    <div>
      <Section
        title="Epistemic Gaps in Literature (stage1/gap_graph.json)"
        aside={`${gaps.length} gap(s) synthesized from ${claims.length} verbatim claim span(s)`}
      >
        {gaps.length === 0 ? (
          <EmptyPanel title="No Epistemic Gaps Recorded">
            Stage 1 discovery has not produced a gap graph for this run yet.
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Gap ID</th>
                  <th>Topic</th>
                  <th>Gap Type</th>
                  <th>Metric</th>
                  <th className="r">Severity</th>
                  <th>Claim &amp; Paper Lineage</th>
                  <th>Contradiction / Gap Summary</th>
                </tr>
              </thead>
              <tbody>
                {gaps.map((g) => (
                  <tr key={g.id}>
                    <td>
                      <code>{g.id}</code>
                    </td>
                    <td className="cell-title">{g.topic}</td>
                    <td>
                      <span className="mono">{g.gap_type}</span>
                    </td>
                    <td>
                      <code>{g.metric}</code>
                    </td>
                    <td className="r num">
                      {fmtNum(g.severity, 2)}
                      <LinearBar value={g.severity} max={1} />
                    </td>
                    <td className="mono muted">
                      <div>pro: {(g.pro_claim_ids || []).join(', ') || '--'}</div>
                      <div>con: {(g.con_claim_ids || []).join(', ') || '--'}</div>
                      <div>papers: {(g.paper_ids || []).join(', ') || '--'}</div>
                    </td>
                    <td>{g.summary}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      <Section
        title="Candidate Hypotheses, Cold-Thread Critique &amp; Micro-Pilot Ratchet"
        aside={selectedId ? `Selected hypothesis: ${selectedId}` : `${hypotheses.length} candidate(s)`}
      >
        {hypotheses.length === 0 ? (
          <EmptyPanel title="No Candidate Hypotheses">
            No Stage 1 hypotheses have been generated for this run yet.
          </EmptyPanel>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Idea</th>
                  <th>Hypothesis, Mechanism &amp; Falsification</th>
                  <th>Disposition</th>
                  <th>Cross-Family Critic &amp; Nonce</th>
                  <th>Micro-Pilot Gain &amp; Utility</th>
                </tr>
              </thead>
              <tbody>
                {hypotheses.map((h) => {
                  const isSelected = h.id === selectedId || h.status === 'selected'
                  const cv = h.critic_verdict || {}
                  const pilot = h.pilot || {}
                  const hasPilot = pilot && typeof pilot.pilot_gain === 'number'
                  const hasCritic = Boolean(cv.critic_model || cv.verdict)

                  return (
                    <tr
                      key={h.id}
                      className={isSelected ? 'row-selected' : h.status !== 'proposed' ? 'row-dim' : ''}
                    >
                      <td>
                        <code>{h.id}</code>
                        {h.gap_ids?.length ? (
                          <div className="cell-sub mono">gaps: {h.gap_ids.join(', ')}</div>
                        ) : null}
                      </td>
                      <td>
                        <div className="cell-title">{h.title}</div>
                        <div className="cell-sub">{h.mechanism}</div>
                        {h.key_equations ? (
                          <div className="cell-sub">
                            <span className="muted">Formulation: </span>
                            <code>{h.key_equations}</code>
                          </div>
                        ) : null}
                        {h.falsification_test ? (
                          <div className="cell-sub">
                            <span className="muted">Falsification: </span>
                            {h.falsification_test}
                          </div>
                        ) : null}
                        {h.ablation_plan?.length ? (
                          <div className="cell-sub">
                            <span className="muted">Planned ablations: </span>
                            {h.ablation_plan.join(' | ')}
                          </div>
                        ) : null}
                        {h.wiki_conflict ? (
                          <div style={{ marginTop: 6 }}>
                            <Callout tone="warn" title="Research Wiki Dead-End Collision">
                              <span style={{ fontSize: 12 }}>{h.wiki_conflict}</span>
                            </Callout>
                          </div>
                        ) : null}
                      </td>
                      <td>
                        <StatusWord value={h.status} />
                        <div className="cell-sub mono">nov_sim={fmtNum(h.novelty_similarity, 3)}</div>
                      </td>
                      <td>
                        {hasCritic ? (
                          <div>
                            <div>
                              <code>{cv.critic_model}</code>
                            </div>
                            <div className="cell-sub mono">
                              family={cv.critic_family || '--'} · nonce={cv.cold_thread_nonce || '--'}
                            </div>
                            <div className="cell-sub">
                              verdict: <StatusWord value={cv.verdict} /> · nov={fmtNum(cv.novelty_score, 2)} · feas=
                              {fmtNum(cv.feasibility_score, 2)}
                            </div>
                            {cv.critique ? <div className="cell-sub">{cv.critique}</div> : null}
                          </div>
                        ) : (
                          <span className="mono muted">
                            {h.wiki_conflict ? 'blocked_pre_critic' : 'not_evaluated'}
                          </span>
                        )}
                      </td>
                      <td>
                        {hasPilot ? (
                          <div className="num">
                            <div>
                              <strong>gain {fmtSigned(pilot.pilot_gain, 4)}</strong>
                            </div>
                            <div className="cell-sub mono">
                              utility U={fmtSigned(pilot.utility_score, 2)} · sd={fmtNum(pilot.pilot_sd, 4)}
                            </div>
                            <div className="cell-sub mono">
                              {fmtNum(pilot.baseline_mean, 4)} -&gt; {fmtNum(pilot.treatment_mean, 4)} (
                              {fmtNum(pilot.runtime_s, 2)}s)
                            </div>
                            {pilot.script_sha256 ? (
                              <div className="cell-sub mono" title={pilot.script_sha256}>
                                {shortDigest(pilot.script_sha256, 12)}
                              </div>
                            ) : null}
                          </div>
                        ) : (
                          <span className="mono muted">filtered_pre_pilot</span>
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      <Section
        title="Epistemic Gap Graph — Mermaid Source"
        aside={mermaid ? <CopyButton text={mermaid} label="Copy Mermaid" /> : null}
      >
        {mermaid ? (
          <pre className="code-block">{mermaid}</pre>
        ) : (
          <p className="muted">No Mermaid source recorded for this run.</p>
        )}
      </Section>

      {claims.length > 0 || corpus.length > 0 ? (
        <details className="details-box">
          <summary className="details-summary">
            <span>
              Extracted Verbatim Claims ({claims.length}) &amp; Literature Corpus ({corpus.length} papers)
            </span>
            <span className="mono muted">Toggle</span>
          </summary>
          <div className="details-content">
            {claims.length > 0 ? (
              <div className="table-wrap" style={{ marginBottom: corpus.length > 0 ? 14 : 0 }}>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Claim ID</th>
                      <th>Paper</th>
                      <th>Method &amp; Setting</th>
                      <th>Polarity</th>
                      <th>Verbatim Evidence Span</th>
                    </tr>
                  </thead>
                  <tbody>
                    {claims.map((c) => (
                      <tr key={c.id}>
                        <td>
                          <code>{c.id}</code>
                        </td>
                        <td>
                          <code>{c.paper_id}</code>
                        </td>
                        <td>
                          <div className="cell-title">{c.method}</div>
                          <div className="cell-sub">
                            {c.setting} · metric: <code>{c.metric}</code>
                          </div>
                        </td>
                        <td className="mono">{c.polarity}</td>
                        <td>&ldquo;{c.evidence_span}&rdquo;</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}

            {corpus.length > 0 ? (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Paper ID</th>
                      <th>Title &amp; Authors</th>
                      <th>Venue / Year</th>
                      <th>BibTeX Key</th>
                    </tr>
                  </thead>
                  <tbody>
                    {corpus.map((p) => (
                      <tr key={p.id}>
                        <td>
                          {p.url ? (
                            <a className="mono" href={p.url} target="_blank" rel="noreferrer">
                              {p.id}
                            </a>
                          ) : (
                            <code>{p.id}</code>
                          )}
                        </td>
                        <td>
                          <div className="cell-title">{p.title}</div>
                          <div className="cell-sub">{(p.authors || []).join(', ')}</div>
                        </td>
                        <td className="mono">
                          {p.venue} ({p.year})
                        </td>
                        <td>
                          <code>{p.bibtex_key || '--'}</code>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}
          </div>
        </details>
      ) : null}
    </div>
  )
}
