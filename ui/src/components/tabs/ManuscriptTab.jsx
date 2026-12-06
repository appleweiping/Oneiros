import { useState } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { api, useApi } from '../../api.js'
import {
  CopyButton,
  Digest,
  EmptyPanel,
  ErrorPanel,
  LoadingPanel,
  Section,
  StatusWord,
} from '../common.jsx'

function sanitizeSvg(raw) {
  if (!raw || typeof raw !== 'string') return ''
  return raw.replace(/<script[\s\S]*?>[\s\S]*?<\/script>/gi, '')
}

function matchFigureBySrc(figures, src) {
  if (!src || !Array.isArray(figures)) return null
  const leaf = String(src).split('/').pop() || ''
  const stem = leaf.replace(/\.(png|svg|pdf)$/i, '')
  return (
    figures.find((f) => {
      const svgStem = (String(f.svg || '').split('/').pop() || '').replace(/\.svg$/i, '')
      const pngStem = (String(f.png || '').split('/').pop() || '').replace(/\.png$/i, '')
      return f.id === stem || svgStem === stem || pngStem === stem
    }) || null
  )
}

export default function ManuscriptTab({ runId, reloadKey, onRetry }) {
  const [sourceMode, setSourceMode] = useState('rendered')
  const msRes = useApi(api.manuscript(runId), reloadKey)

  if (msRes.loading && !msRes.data) {
    return <LoadingPanel label="Loading Stage 3 (W4) vector figures, manuscript, LaTeX, and BibTeX..." />
  }
  if (msRes.error) return <ErrorPanel error={msRes.error} onRetry={onRetry} />

  const data = msRes.data || {}
  const figures = data.figures || []
  const markdown = data.markdown || ''
  const latex = data.latex || ''
  const bibtex = data.bibtex || ''
  const lineage = data.claim_lineage || []

  const markdownComponents = {
    img: ({ src, alt }) => {
      const matched = matchFigureBySrc(figures, src)
      if (matched && matched.svg_markup) {
        return (
          <span className="figure-frame" style={{ display: 'block', margin: '14px 0' }}>
            <span className="figure-caption" style={{ display: 'flex', fontFamily: 'var(--font)' }}>
              <span>
                <code>{matched.id}</code> — <strong>{alt || matched.title}</strong>
              </span>
              <span className="mono muted">{matched.svg}</span>
            </span>
            <span
              className="figure-svg-container"
              style={{ display: 'block' }}
              dangerouslySetInnerHTML={{ __html: sanitizeSvg(matched.svg_markup) }}
            />
          </span>
        )
      }
      return (
        <span className="mono muted" style={{ display: 'block', margin: '8px 0' }}>
          [Figure reference: {alt || src}]
        </span>
      )
    },
  }

  return (
    <div>
      <Section
        title="Deterministic Vector Figures (stage3/manuscript/figures)"
        aside={`${figures.length} inline SVG chart(s) rendered from raw ledger numbers`}
      >
        {figures.length === 0 ? (
          <EmptyPanel title="No Figures Compiled">
            Stage 3 manuscript compilation (<code>W4</code>) has not generated vector figures yet.
          </EmptyPanel>
        ) : (
          <div className="figures-grid">
            {figures.map((fig) => (
              <div key={fig.id} className="figure-frame">
                <div className="figure-caption">
                  <span>
                    <code>{fig.id}</code> — <strong>{fig.title}</strong>
                  </span>
                  <span className="mono muted">{fig.svg}</span>
                </div>
                {fig.svg_markup ? (
                  <div
                    className="figure-svg-container"
                    dangerouslySetInnerHTML={{ __html: sanitizeSvg(fig.svg_markup) }}
                  />
                ) : (
                  <p className="muted">SVG markup empty.</p>
                )}
              </div>
            ))}
          </div>
        )}
      </Section>

      <Section
        title="Compiled Manuscript &amp; Frozen Bibliography"
        aside={
          sourceMode === 'rendered' || sourceMode === 'markdown' ? (
            <CopyButton text={markdown} label="Copy paper.md" />
          ) : sourceMode === 'latex' ? (
            <CopyButton text={latex} label="Copy paper.tex" />
          ) : sourceMode === 'bibtex' ? (
            <CopyButton text={bibtex} label="Copy references.bib" />
          ) : null
        }
      >
        <div className="subtabs-bar" role="tablist" aria-label="Manuscript Format">
          <button
            type="button"
            role="tab"
            aria-selected={sourceMode === 'rendered'}
            className={`tab-link ${sourceMode === 'rendered' ? 'active' : ''}`}
            onClick={() => setSourceMode('rendered')}
          >
            Rendered Paper (paper.md)
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sourceMode === 'latex'}
            className={`tab-link ${sourceMode === 'latex' ? 'active' : ''}`}
            onClick={() => setSourceMode('latex')}
          >
            LaTeX Source (paper.tex)
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sourceMode === 'bibtex'}
            className={`tab-link ${sourceMode === 'bibtex' ? 'active' : ''}`}
            onClick={() => setSourceMode('bibtex')}
          >
            Bibliography (references.bib)
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sourceMode === 'markdown'}
            className={`tab-link ${sourceMode === 'markdown' ? 'active' : ''}`}
            onClick={() => setSourceMode('markdown')}
          >
            Raw Markdown
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sourceMode === 'lineage'}
            className={`tab-link ${sourceMode === 'lineage' ? 'active' : ''}`}
            onClick={() => setSourceMode('lineage')}
          >
            Claim Lineage ({lineage.length})
          </button>
        </div>

        {sourceMode === 'rendered' ? (
          markdown ? (
            <div className="markdown-paper">
              <Markdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
                {markdown}
              </Markdown>
            </div>
          ) : (
            <EmptyPanel title="Manuscript Not Compiled">
              No <code>paper.md</code> found for this run yet.
            </EmptyPanel>
          )
        ) : null}

        {sourceMode === 'latex' ? (
          latex ? (
            <pre className="code-block code-scroll">{latex}</pre>
          ) : (
            <EmptyPanel title="LaTeX Source Not Compiled">
              No <code>paper.tex</code> found for this run yet.
            </EmptyPanel>
          )
        ) : null}

        {sourceMode === 'bibtex' ? (
          bibtex ? (
            <pre className="code-block code-scroll">{bibtex}</pre>
          ) : (
            <EmptyPanel title="Bibliography Not Compiled">
              No <code>references.bib</code> found for this run yet.
            </EmptyPanel>
          )
        ) : null}

        {sourceMode === 'markdown' ? (
          markdown ? (
            <pre className="code-block code-scroll">{markdown}</pre>
          ) : (
            <EmptyPanel title="Markdown Source Empty">
              No <code>paper.md</code> found for this run yet.
            </EmptyPanel>
          )
        ) : null}

        {sourceMode === 'lineage' ? (
          lineage.length === 0 ? (
            <EmptyPanel title="No Claim Lineage Entries">
              Claim-to-result lineage entries are generated during Stage 3 compilation.
            </EmptyPanel>
          ) : (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Claim ID</th>
                    <th>Scope</th>
                    <th>Audited Empirical Statement</th>
                    <th>Verdict</th>
                    <th>Result SHA-256</th>
                  </tr>
                </thead>
                <tbody>
                  {lineage.map((item) => (
                    <tr key={item.claim_id}>
                      <td>
                        <code>{item.claim_id}</code>
                      </td>
                      <td className="mono">{item.scope}</td>
                      <td>{item.statement}</td>
                      <td>
                        <StatusWord value={item.verdict} />
                      </td>
                      <td>
                        <Digest value={item.result_sha256} chars={14} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )
        ) : null}
      </Section>
    </div>
  )
}
