import { useState } from 'react'
import { api, useApi } from './api.js'
import { useRoute } from './route.js'
import Sidebar from './components/Sidebar.jsx'
import SettingsView from './components/SettingsView.jsx'
import RunView from './components/RunView.jsx'
import { EmptyState } from './components/common.jsx'

export default function App() {
  const route = useRoute()
  const [reload, setReload] = useState(0)
  const runs = useApi(api.runs(), reload)
  const status = useApi(api.status(), reload)
  const refresh = () => setReload((n) => n + 1)

  return (
    <div className="app">
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <Sidebar route={route} runs={runs} status={status} onRefresh={refresh} />
      <main id="main" className="main" tabIndex={-1}>
        {route.view === 'settings' && <SettingsView status={status} onRetry={refresh} />}
        {route.view === 'run' && (
          <RunView key={route.runId} runId={route.runId} tab={route.tab} reload={reload} onRefresh={refresh} />
        )}
        {route.view === 'home' && <Home runs={runs} />}
      </main>
    </div>
  )
}

function Home({ runs }) {
  const count = runs.data?.length ?? 0
  return (
    <div className="home">
      <h1>Ledger Console</h1>
      <p className="lede">
        A read-only view of ExAnte runs. Predictions are hash-locked before evidence exists, results are recomputed
        into an evidence ledger, and claim strength in reports is capped by evidence level L0–L4.
      </p>
      <ol className="home-stages">
        <li>
          <strong>Stage 1 · Conjecture.</strong> Anomalies in the literature, adversarially kill-tested hypotheses,
          and a position-swapped tournament.
        </li>
        <li>
          <strong>Stage 2 · Ex-ante lock.</strong> Predictions, kill criteria and a power analysis are hashed and
          journaled before any result exists.
        </li>
        <li>
          <strong>Stage 3 · Evidence ledger.</strong> Results are re-scored against the locked plan; every report
          sentence is capped by the level its evidence licenses.
        </li>
      </ol>
      {runs.loading ? null : count === 0 ? (
        <EmptyState title="No runs in this workspace">
          Create one with <code>exante demo</code> (synthetic) or <code>exante discover</code>, then refresh.
        </EmptyState>
      ) : (
        <p className="muted">Select a run from the sidebar to inspect it.</p>
      )}
    </div>
  )
}
