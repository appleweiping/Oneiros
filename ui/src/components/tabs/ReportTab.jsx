import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { api, useApi } from '../../api.js'
import { label } from '../../format.js'
import { Resource, Section } from '../common.jsx'

const MD_COMPONENTS = {
  a: ({ href, children }) => {
    const external = typeof href === 'string' && /^https?:\/\//.test(href)
    return (
      <a href={href} {...(external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}>
        {children}
      </a>
    )
  },
  table: ({ children }) => (
    <div className="table-wrap" role="region" aria-label="Report table" tabIndex={0}>
      <table className="table">{children}</table>
    </div>
  ),
}

export default function ReportTab({ runId, reload, onRefresh }) {
  const res = useApi(api.part(runId, 'report'), reload)
  return (
    <Resource
      res={res}
      onRetry={onRefresh}
      notReached={
        <>
          No report has been compiled. After scoring, run <code>exante report</code>.
        </>
      }
    >
      {(data) => <Report data={data} />}
    </Resource>
  )
}

function Report({ data }) {
  const lint = data.lint ?? {}
  const violations = lint.violations ?? []
  return (
    <div className="report-layout">
      <article className="report markdown" aria-label="Compiled report">
        <ReactMarkdown remarkPlugins={[remarkGfm]} components={MD_COMPONENTS}>
          {data.markdown ?? ''}
        </ReactMarkdown>
      </article>
      <aside className="report-lint" aria-label="Claim calibration lint">
        <Section
          title="Claim calibration"
          id="lint"
          aside={<span className="muted">{violations.length} rewritten</span>}
        >
          <p className="muted note">
            Narrative source: <code>{lint.narrative_source || '—'}</code>. Sentences whose wording exceeds the
            evidence level of their citations are replaced before the report is written.
          </p>
          {violations.length === 0 ? (
            <p className="muted">No violations.</p>
          ) : (
            <ol className="violations">
              {violations.map((v, i) => (
                <li key={i} className="violation">
                  <div className="violation-section">{label(v.section)}</div>
                  <div className="violation-original">
                    <span className="sr-only">Original sentence (removed): </span>
                    <del>{v.sentence}</del>
                  </div>
                  <div className="violation-replacement">
                    <span className="violation-arrow" aria-hidden="true">
                      →
                    </span>
                    <span className="sr-only">Replacement: </span>
                    {v.replacement || <em className="muted">sentence dropped</em>}
                  </div>
                  <div className="violation-reason">{v.reason}</div>
                </li>
              ))}
            </ol>
          )}
        </Section>
      </aside>
    </div>
  )
}
