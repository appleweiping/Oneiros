import { useState } from 'react'
import { api } from '../api.js'
import { fmtScore, fmtUtc, stageRatio } from '../format.js'
import { navigateTo, runHref } from '../route.js'
import { Callout, Section, StatusWord } from './common.jsx'

const SAMPLE_TOPIC = 'Selective classification and uncertainty calibration under covariate shift'

export default function LaunchView({ runs, status, demoState, onRunDemo, onRefresh }) {
  const [topic, setTopic] = useState('')
  const [title, setTitle] = useState('')
  const [venue, setVenue] = useState('ICLR')
  const [resubmitVenue, setResubmitVenue] = useState('NeurIPS')
  const [offline, setOffline] = useState(true)
  const [sleepBusy, setSleepBusy] = useState(false)
  const [sleepFeedback, setSleepFeedback] = useState(null)

  const rolesObj = status.data?.roles || {}
  const allRolesReady =
    Object.keys(rolesObj).length > 0 && Object.values(rolesObj).every((r) => Boolean(r.ready))
  const runItems = runs.data || []

  const handleSleepSubmit = async (e) => {
    e.preventDefault()
    const cleanTopic = topic.trim()
    if (cleanTopic.length < 4) {
      setSleepFeedback({
        tone: 'warn',
        title: 'Topic Too Short',
        text: 'Enter a research topic of at least 4 characters before launching an autonomous run.',
      })
      return
    }
    setSleepBusy(true)
    setSleepFeedback(null)
    try {
      const res = await api.launchSleep({
        topic: cleanTopic,
        title: title.trim(),
        venue,
        resubmit_venue: resubmitVenue,
        offline,
      })
      setSleepFeedback({
        tone: 'pos',
        title: 'Autonomous Sleep Pipeline Accepted',
        text: `Background run dispatched for "${res.topic}" in mode ${res.mode}. Watch the SSE stream bar above as stages W1 through W7 execute.`,
      })
      onRefresh()
    } catch (err) {
      setSleepFeedback({
        tone: 'neg',
        title: 'Sleep Launch Rejected',
        text: err?.message || String(err),
      })
    } finally {
      setSleepBusy(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <div className="page-header-copy">
          <h1>Oneiros Autonomous Overnight Research Harness</h1>
          <p className="page-header-sub">
            End-to-end epistemic gap discovery, Research Wiki dead-end blocking, self-healing multi-seed Python
            experiments, cold-thread cross-family adversarial review, and 4-layer assurance compilation.
          </p>
        </div>
        <div className="page-header-actions">
          <button type="button" className="btn btn-primary" onClick={onRunDemo} disabled={demoState.busy}>
            {demoState.busy ? 'Executing Showcase Demo...' : 'Run Showcase Demo'}
          </button>
        </div>
      </div>

      {demoState.error ? (
        <Callout tone="neg" title="Deterministic Showcase Failed" onClose={demoState.clear}>
          <p>{demoState.error}</p>
        </Callout>
      ) : null}

      {demoState.result ? (
        <Callout tone="pos" title="Deterministic Showcase Completed" onClose={demoState.clear}>
          <p>
            Run <code>{demoState.result.run_id}</code> finished in{' '}
            <code>{demoState.result.execution_mode}</code> mode: selected{' '}
            <code>{demoState.result.stage1?.selected_idea_id}</code> ({demoState.result.stage2?.n_seeds} seeds,
            review trajectory {fmtScore(demoState.result.stage2?.initial_review_score)} to{' '}
            {fmtScore(demoState.result.stage2?.final_review_score)} / 10, integrity{' '}
            <StatusWord value={demoState.result.verification?.ok ? 'passed' : 'failed'} />
            ).
          </p>
          <div className="form-actions" style={{ marginTop: 8 }}>
            <button
              type="button"
              className="btn btn-primary btn-small"
              onClick={() => navigateTo(runHref(demoState.result.run_id, 'discovery'))}
            >
              Inspect Run Workspace
            </button>
            <a
              className="btn btn-small"
              href={api.showcaseHref(demoState.result.run_id)}
              target="_blank"
              rel="noreferrer"
            >
              Open SHOWCASE.html
            </a>
          </div>
        </Callout>
      ) : null}

      {sleepFeedback ? (
        <Callout
          tone={sleepFeedback.tone}
          title={sleepFeedback.title}
          onClose={() => setSleepFeedback(null)}
        >
          <p>{sleepFeedback.text}</p>
        </Callout>
      ) : null}

      <Section
        title="Launch Autonomous Sleep Run (POST /api/sleep)"
        aside={
          <span>
            Live role keys:{' '}
            <StatusWord value={allRolesReady ? 'ready' : 'missing_key'} />
          </span>
        }
      >
        <form onSubmit={handleSleepSubmit}>
          <div className="form-grid">
            <div className="form-field form-field-full">
              <label className="form-label" htmlFor="sleep-topic">
                Research Topic (4 to 300 characters)
              </label>
              <input
                id="sleep-topic"
                className="input"
                type="text"
                required
                minLength={4}
                maxLength={300}
                placeholder="e.g., Selective classification and uncertainty calibration under covariate shift"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
              />
              <div className="form-hint">
                Specify the empirical phenomenon, distribution shift regime, or literature contradiction to investigate.
              </div>
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="sleep-title">
                Working Manuscript Title (optional)
              </label>
              <input
                id="sleep-title"
                className="input"
                type="text"
                maxLength={160}
                placeholder="Defaults to research topic if left blank"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </div>

            <div className="form-field" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <div>
                <label className="form-label" htmlFor="sleep-venue">
                  Primary Target Venue
                </label>
                <select
                  id="sleep-venue"
                  className="select"
                  value={venue}
                  onChange={(e) => setVenue(e.target.value)}
                >
                  <option value="ICLR">ICLR</option>
                  <option value="NeurIPS">NeurIPS</option>
                  <option value="ICML">ICML</option>
                  <option value="ACL">ACL</option>
                  <option value="CVPR">CVPR</option>
                </select>
              </div>
              <div>
                <label className="form-label" htmlFor="sleep-resubmit-venue">
                  Resubmit Target Venue (W6)
                </label>
                <select
                  id="sleep-resubmit-venue"
                  className="select"
                  value={resubmitVenue}
                  onChange={(e) => setResubmitVenue(e.target.value)}
                >
                  <option value="NeurIPS">NeurIPS</option>
                  <option value="ICLR">ICLR</option>
                  <option value="ICML">ICML</option>
                  <option value="AAAI">AAAI</option>
                </select>
              </div>
            </div>

            <div className="form-field form-field-full">
              <label className="form-label" htmlFor="sleep-offline">
                Execution Engine Mode
              </label>
              <select
                id="sleep-offline"
                className="select"
                value={offline ? 'offline' : 'live'}
                onChange={(e) => setOffline(e.target.value === 'offline')}
              >
                <option value="offline">
                  Offline Deterministic Mode (curated real literature + local multi-seed Python execution, no API keys)
                </option>
                <option value="live">
                  Live Multi-Model API Mode (configured cross-family LLM providers + live OpenAlex/arXiv/S2 search)
                </option>
              </select>
            </div>
          </div>

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={sleepBusy}>
              {sleepBusy ? 'Submitting Sleep Run...' : 'Launch Autonomous Sleep Run'}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => {
                setTopic(SAMPLE_TOPIC)
                if (!title) setTitle('Selective Calibration Under Covariate Shift')
              }}
            >
              Prefill Sample Topic
            </button>
            <button type="button" className="btn" onClick={onRunDemo} disabled={demoState.busy}>
              {demoState.busy ? 'Running Showcase...' : '1-Click Deterministic Showcase'}
            </button>
          </div>
        </form>
      </Section>

      <Section title="Three-Stage Autonomous Research Architecture" aside="Workflows W1 through W7">
        <div className="arch-grid">
          <div className="arch-card">
            <div className="arch-step">Stage 1 · Workflow W1</div>
            <div className="arch-title">Epistemic Discovery &amp; Micro-Pilot Ratchet</div>
            <ul className="arch-list">
              <li>Extracts verbatim literature claims and builds a typed Epistemic Gap Graph.</li>
              <li>Blocks repeated failures against persistent Research Wiki dead-end memory (TF-IDF collision guard).</li>
              <li>Runs stateless cross-family cold-thread critique plus a multi-seed micro-pilot utility ratchet.</li>
            </ul>
          </div>

          <div className="arch-card">
            <div className="arch-step">Stage 2 · Workflows W2 and W3</div>
            <div className="arch-title">Self-Healing Execution &amp; Cold-Thread Review</div>
            <ul className="arch-list">
              <li>Synthesizes standalone Python experiments verified by static AST hygiene checks.</li>
              <li>Executes M0 sanity checks with bounded self-healing debugger repairs before multi-seed runs.</li>
              <li>Recomputes 95% bootstrap CIs, Holm-adjusted p-values, and Hedges g; iterates cold-thread AC review.</li>
            </ul>
          </div>

          <div className="arch-card">
            <div className="arch-step">Stage 3 · Workflows W4 through W7</div>
            <div className="arch-title">4-Layer Assurance &amp; Post-Submission Lifecycle</div>
            <ul className="arch-list">
              <li>Renders deterministic vector SVG figures, Markdown/LaTeX manuscripts, and frozen BibTeX.</li>
              <li>
                Enforces 4-layer assurance (<code>experiment-audit</code>, <code>result-to-claim</code>,{' '}
                <code>paper-claim-audit</code>, <code>citation-audit</code>).
              </li>
              <li>
                Compiles W5 Safe Rebuttal, W6 5-layer Double-Blind Resubmit, W7 Talk Slides, and{' '}
                <code>SHOWCASE.html</code>.
              </li>
            </ul>
          </div>
        </div>
      </Section>

      <Section title="Recorded Research Runs" aside={`${runItems.length} workspace run(s)`}>
        {runItems.length === 0 ? (
          <p className="muted">
            No runs exist in <code>ONEIROS_HOME</code> yet. Click <strong>Run Showcase Demo</strong> above to execute
            the complete deterministic W1-W7 benchmark in ~6 seconds.
          </p>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>Title &amp; Topic</th>
                  <th>Status</th>
                  <th>Mode</th>
                  <th>Progress</th>
                  <th className="r">Review Score</th>
                  <th>Assurance</th>
                  <th>Updated</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {runItems.map((r) => {
                  const ratio = stageRatio(r.stages)
                  return (
                    <tr key={r.run_id}>
                      <td>
                        <a className="mono" href={runHref(r.run_id, 'discovery')}>
                          {r.run_id}
                        </a>
                      </td>
                      <td>
                        <div className="cell-title">{r.title || r.run_id}</div>
                        {r.topic && r.topic !== r.title ? <div className="cell-sub">{r.topic}</div> : null}
                      </td>
                      <td>
                        <StatusWord value={r.status || 'initialized'} />
                      </td>
                      <td className="mono muted">{r.execution_mode || r.mode}</td>
                      <td className="mono">{ratio.text}</td>
                      <td className="r num">
                        {r.latest_review_score !== null && r.latest_review_score !== undefined
                          ? `${fmtScore(r.latest_review_score)} / 10`
                          : '--'}
                      </td>
                      <td>
                        <StatusWord
                          value={
                            r.assurance_passed === true
                              ? 'passed'
                              : r.assurance_passed === false
                                ? 'failed'
                                : 'pending'
                          }
                        />
                      </td>
                      <td className="mono muted">{fmtUtc(r.updated_at)}</td>
                      <td style={{ whiteSpace: 'nowrap' }}>
                        <a href={runHref(r.run_id, 'discovery')}>Workspace</a>
                        <span className="muted"> · </span>
                        <a href={api.showcaseHref(r.run_id)} target="_blank" rel="noreferrer">
                          SHOWCASE.html
                        </a>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </Section>
    </div>
  )
}
