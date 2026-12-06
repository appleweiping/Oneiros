import { useState } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { api, useApi } from '../../api.js'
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

export default function LifecycleTab({ runId, reloadKey, onRefresh }) {
  const lifeRes = useApi(api.lifecycle(runId), reloadKey)

  const [rebVenue, setRebVenue] = useState('ICLR')
  const [rebLimit, setRebLimit] = useState(5000)
  const [resubVenue, setResubVenue] = useState('NeurIPS')
  const [talkVenue, setTalkVenue] = useState('ICLR')

  const [busyAction, setBusyAction] = useState('')
  const [feedback, setFeedback] = useState(null)

  const runAction = async (name, fn) => {
    setBusyAction(name)
    setFeedback(null)
    try {
      await fn()
      setFeedback({ tone: 'pos', title: `${name} Completed`, text: 'Lifecycle artifacts regenerated and SHOWCASE.html updated.' })
      onRefresh()
    } catch (err) {
      setFeedback({ tone: 'neg', title: `${name} Failed`, text: err?.message || String(err) })
    } finally {
      setBusyAction('')
    }
  }

  if (lifeRes.loading && !lifeRes.data) {
    return <LoadingPanel label="Loading Stage 3 post-submission lifecycle artifacts (W5-W7)..." />
  }
  if (lifeRes.error) return <ErrorPanel error={lifeRes.error} onRetry={onRefresh} />

  const data = lifeRes.data || {}
  const rebuttal = data.rebuttal || null
  const rebuttalMd = data.rebuttal_markdown || ''
  const openreviewPaste = data.openreview_paste || ''
  const resubmit = data.resubmit || null
  const talk = data.talk || null
  const speakerNotes = data.speaker_notes || ''

  const gates = rebuttal?.gates || null
  const anonymityLayers = resubmit?.anonymity_layers ? Object.entries(resubmit.anonymity_layers) : []
  const showcaseUrl = api.showcaseHref(runId)

  return (
    <div>
      <Callout tone="pos" title="Self-Contained HTML Research Trajectory Report (SHOWCASE.html)">
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
          <span>
            Single-file SHA-256 fingerprinted inspection bundle embedding vector SVG figures, statistical lineage,
            cold-thread reviews, 4-layer assurance, and compiled manuscript source.
          </span>
          <a className="btn btn-primary btn-small" href={showcaseUrl} target="_blank" rel="noreferrer">
            Open SHOWCASE.html ({showcaseUrl})
          </a>
        </div>
      </Callout>

      {feedback ? (
        <Callout tone={feedback.tone} title={feedback.title} onClose={() => setFeedback(null)}>
          <p>{feedback.text}</p>
        </Callout>
      ) : null}

      <Section
        title="Workflow 5 (W5): Safe Rebuttal Pipeline (REBUTTAL_RICH.md &amp; OPENREVIEW_PASTE.txt)"
        aside={
          gates ? (
            <span>
              Gates: <StatusWord value={gates.all_passed ? 'passed' : 'failed'} /> ({gates.char_count} /{' '}
              {gates.char_limit} chars)
            </span>
          ) : (
            'Coverage · Provenance · Commitment gates'
          )
        }
      >
        <div className="form-actions" style={{ marginTop: 0, marginBottom: 14 }}>
          <label className="mono muted" htmlFor="w5-venue">
            Venue:
          </label>
          <select
            id="w5-venue"
            className="select"
            style={{ width: 120 }}
            value={rebVenue}
            onChange={(e) => setRebVenue(e.target.value)}
          >
            <option value="ICLR">ICLR</option>
            <option value="NeurIPS">NeurIPS</option>
            <option value="ICML">ICML</option>
            <option value="ACL">ACL</option>
          </select>
          <label className="mono muted" htmlFor="w5-limit">
            Char limit:
          </label>
          <input
            id="w5-limit"
            className="input"
            type="number"
            min={600}
            max={15000}
            step={100}
            style={{ width: 110 }}
            value={rebLimit}
            onChange={(e) => setRebLimit(Number(e.target.value) || 5000)}
          />
          <button
            type="button"
            className="btn btn-small"
            disabled={Boolean(busyAction)}
            onClick={() => runAction('W5 Safe Rebuttal', () => api.triggerRebuttal(runId, rebVenue, rebLimit))}
          >
            {busyAction === 'W5 Safe Rebuttal' ? 'Generating Rebuttal...' : 'Generate / Re-run W5 Rebuttal'}
          </button>
        </div>

        {!rebuttal && !rebuttalMd ? (
          <EmptyPanel title="Safe Rebuttal Not Generated">
            Click Generate / Re-run W5 Rebuttal above to draft an evidence-bounded author response.
          </EmptyPanel>
        ) : (
          <>
            {gates ? (
              <div className="table-wrap" style={{ marginBottom: 14 }}>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Safety Gate</th>
                      <th>Status</th>
                      <th>Constraint Verified</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>
                        <code>coverage_passed</code>
                      </td>
                      <td>
                        <StatusWord value={gates.coverage_passed ? 'passed' : 'failed'} />
                      </td>
                      <td>Every extracted reviewer concern ID receives an explicit response entry.</td>
                    </tr>
                    <tr>
                      <td>
                        <code>provenance_passed</code>
                      </td>
                      <td>
                        <StatusWord value={gates.provenance_passed ? 'passed' : 'failed'} />
                      </td>
                      <td>All cited empirical claim IDs resolve to audited entries in claim_lineage.json.</td>
                    </tr>
                    <tr>
                      <td>
                        <code>commitment_passed</code>
                      </td>
                      <td>
                        <StatusWord value={gates.commitment_passed ? 'passed' : 'failed'} />
                      </td>
                      <td>Zero unexecuted future-experiment promises in rebuttal text.</td>
                    </tr>
                    <tr>
                      <td>
                        <code>char_budget_passed</code>
                      </td>
                      <td>
                        <StatusWord value={gates.char_budget_passed ? 'passed' : 'failed'} />
                      </td>
                      <td className="mono">
                        {gates.char_count} / {gates.char_limit} characters
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            ) : null}

            {openreviewPaste ? (
              <div style={{ marginBottom: 16 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                  <h3>Copyable OpenReview Paste Buffer (OPENREVIEW_PASTE.txt)</h3>
                  <CopyButton text={openreviewPaste} label="Copy OPENREVIEW_PASTE.txt" />
                </div>
                <pre className="code-block">{openreviewPaste}</pre>
              </div>
            ) : null}

            {rebuttalMd ? (
              <details className="details-box" open>
                <summary className="details-summary">
                  <span>Rendered Rich Rebuttal (REBUTTAL_RICH.md)</span>
                  <span className="mono muted">Toggle</span>
                </summary>
                <div className="details-content">
                  <div className="markdown-paper">
                    <Markdown remarkPlugins={[remarkGfm]}>{rebuttalMd}</Markdown>
                  </div>
                </div>
              </details>
            ) : null}
          </>
        )}
      </Section>

      <Section
        title="Workflow 6 (W6): Double-Blind Venue Resubmit (resubmit_report.json)"
        aside={
          resubmit ? (
            <span>
              Target: <code>{resubmit.target_venue}</code> · Overall:{' '}
              <StatusWord value={resubmit.all_passed ? 'passed' : 'failed'} />
            </span>
          ) : (
            '5-layer anonymity & frozen-bib verification'
          )
        }
      >
        <div className="form-actions" style={{ marginTop: 0, marginBottom: 14 }}>
          <label className="mono muted" htmlFor="w6-venue">
            Target Venue:
          </label>
          <select
            id="w6-venue"
            className="select"
            style={{ width: 130 }}
            value={resubVenue}
            onChange={(e) => setResubVenue(e.target.value)}
          >
            <option value="NeurIPS">NeurIPS</option>
            <option value="ICLR">ICLR</option>
            <option value="ICML">ICML</option>
            <option value="AAAI">AAAI</option>
          </select>
          <button
            type="button"
            className="btn btn-small"
            disabled={Boolean(busyAction)}
            onClick={() => runAction('W6 Venue Resubmit', () => api.triggerResubmit(runId, resubVenue))}
          >
            {busyAction === 'W6 Venue Resubmit' ? 'Running W6 Resubmit...' : 'Run / Re-run W6 Venue Resubmit'}
          </button>
        </div>

        {!resubmit ? (
          <EmptyPanel title="Venue Resubmit Report Not Generated">
            Click Run / Re-run W6 Venue Resubmit above to create an isolated double-blind submission bundle.
          </EmptyPanel>
        ) : (
          <>
            <div className="kv-table" style={{ marginBottom: 14 }}>
              <div className="kv-row">
                <div className="kv-key">Target Venue</div>
                <div className="kv-val mono">{resubmit.target_venue}</div>
              </div>
              <div className="kv-row">
                <div className="kv-key">Isolated Directory</div>
                <div className="kv-val">
                  <code>{resubmit.isolated_dir}</code>
                </div>
              </div>
              <div className="kv-row">
                <div className="kv-key">Original Untouched</div>
                <div className="kv-val">
                  <StatusWord value={String(Boolean(resubmit.original_untouched))} />
                </div>
              </div>
              <div className="kv-row">
                <div className="kv-key">Frozen BibTeX Intact</div>
                <div className="kv-val">
                  <StatusWord value={resubmit.frozen_bib_intact ? 'passed' : 'failed'} />{' '}
                  <Digest value={resubmit.frozen_bib_sha256} chars={14} />
                </div>
              </div>
            </div>

            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Layer</th>
                    <th>Double-Blind Anonymity Rule</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {anonymityLayers.map(([checkName, ok], idx) => (
                    <tr key={checkName}>
                      <td className="mono">Layer {idx + 1} / {anonymityLayers.length}</td>
                      <td>
                        <code>{checkName}</code>
                      </td>
                      <td>
                        <StatusWord value={ok ? 'passed' : 'failed'} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </Section>

      <Section
        title="Workflow 7 (W7): Conference Talk &amp; Speaker Notes (SPEAKER_NOTES.md)"
        aside={talk ? `${talk.slide_count} slides (${talk.venue})` : 'Beamer + HTML slides + Q&A prep'}
      >
        <div className="form-actions" style={{ marginTop: 0, marginBottom: 14 }}>
          <label className="mono muted" htmlFor="w7-venue">
            Talk Venue:
          </label>
          <select
            id="w7-venue"
            className="select"
            style={{ width: 130 }}
            value={talkVenue}
            onChange={(e) => setTalkVenue(e.target.value)}
          >
            <option value="ICLR">ICLR</option>
            <option value="NeurIPS">NeurIPS</option>
            <option value="ICML">ICML</option>
            <option value="ACL">ACL</option>
          </select>
          <button
            type="button"
            className="btn btn-small"
            disabled={Boolean(busyAction)}
            onClick={() => runAction('W7 Conference Talk', () => api.triggerTalk(runId, talkVenue))}
          >
            {busyAction === 'W7 Conference Talk' ? 'Generating Talk...' : 'Generate / Re-run W7 Talk'}
          </button>
          {speakerNotes ? <CopyButton text={speakerNotes} label="Copy SPEAKER_NOTES.md" /> : null}
        </div>

        {!talk && !speakerNotes ? (
          <EmptyPanel title="Conference Talk Not Generated">
            Click Generate / Re-run W7 Talk above to synthesize Beamer slides, HTML deck, and Q&amp;A notes.
          </EmptyPanel>
        ) : (
          <>
            {talk ? (
              <div className="kv-table" style={{ marginBottom: 14 }}>
                <div className="kv-row">
                  <div className="kv-key">Presentation Venue</div>
                  <div className="kv-val mono">{talk.venue}</div>
                </div>
                <div className="kv-row">
                  <div className="kv-key">Slide Count</div>
                  <div className="kv-val mono">{talk.slide_count} frames</div>
                </div>
                <div className="kv-row">
                  <div className="kv-key">Beamer Source</div>
                  <div className="kv-val">
                    <code>{talk.slides_tex}</code>
                  </div>
                </div>
                <div className="kv-row">
                  <div className="kv-key">Standalone HTML Deck</div>
                  <div className="kv-val">
                    <code>{talk.slides_html}</code>
                  </div>
                </div>
              </div>
            ) : null}

            {speakerNotes ? (
              <div className="markdown-paper">
                <Markdown remarkPlugins={[remarkGfm]}>{speakerNotes}</Markdown>
              </div>
            ) : null}
          </>
        )}
      </Section>
    </div>
  )
}
