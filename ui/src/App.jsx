import { useCallback, useState } from 'react'
import { api, useApi, useEventStream } from './api.js'
import { navigateTo, runHref, useRoute } from './route.js'
import Sidebar from './components/Sidebar.jsx'
import StreamBar from './components/StreamBar.jsx'
import LaunchView from './components/LaunchView.jsx'
import WikiView from './components/WikiView.jsx'
import SystemView from './components/SystemView.jsx'
import RunWorkspace from './components/RunWorkspace.jsx'

export default function App() {
  const route = useRoute()
  const [reloadKey, setReloadKey] = useState(0)
  const [demoBusy, setDemoBusy] = useState(false)
  const [demoResult, setDemoResult] = useState(null)
  const [demoError, setDemoError] = useState(null)

  const bumpReload = useCallback(() => {
    setReloadKey((n) => n + 1)
  }, [])

  const stream = useEventStream(bumpReload)

  const runs = useApi(api.runs(), reloadKey)
  const status = useApi(api.status(), reloadKey)
  const doctor = useApi(api.doctor(), reloadKey)
  const wiki = useApi(api.wiki(), reloadKey)

  const handleRunDemo = async () => {
    setDemoBusy(true)
    setDemoError(null)
    setDemoResult(null)
    try {
      const res = await api.launchDemo(false)
      setDemoResult(res)
      bumpReload()
      if (res?.run_id && route.view !== 'launch') {
        navigateTo(runHref(res.run_id, 'discovery'))
      }
    } catch (err) {
      setDemoError(err?.message || String(err))
    } finally {
      setDemoBusy(false)
    }
  }

  const demoState = {
    busy: demoBusy,
    result: demoResult,
    error: demoError,
    clear: () => {
      setDemoResult(null)
      setDemoError(null)
    },
  }

  return (
    <div className="studio-shell">
      <a className="skip-link" href="#main-workspace">
        Skip to main content
      </a>

      <Sidebar route={route} runs={runs} wiki={wiki} doctor={doctor} onRefresh={bumpReload} />

      <div className="workspace-column">
        <StreamBar
          stream={stream}
          demoBusy={demoBusy}
          onRunDemo={handleRunDemo}
          onRefresh={bumpReload}
        />

        <main id="main-workspace" className="main-content" tabIndex={-1}>
          {route.view === 'launch' ? (
            <LaunchView
              runs={runs}
              status={status}
              demoState={demoState}
              onRunDemo={handleRunDemo}
              onRefresh={bumpReload}
            />
          ) : null}

          {route.view === 'wiki' ? (
            <WikiView wiki={wiki} runs={runs} onRefresh={bumpReload} />
          ) : null}

          {route.view === 'system' ? (
            <SystemView status={status} doctor={doctor} onRefresh={bumpReload} />
          ) : null}

          {route.view === 'run' && route.runId ? (
            <RunWorkspace
              key={route.runId}
              runId={route.runId}
              tab={route.tab || 'discovery'}
              reloadKey={reloadKey}
              onRefresh={bumpReload}
            />
          ) : null}
        </main>
      </div>
    </div>
  )
}
