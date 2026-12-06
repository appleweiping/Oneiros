// Hash-based router for Oneiros Studio (#/, #/wiki, #/system, #/runs/<id>/<tab>).

import { useEffect, useState } from 'react'

export const RUN_TABS = [
  { id: 'discovery', label: 'Discovery (W1)' },
  { id: 'experiments', label: 'Experiments (W2)' },
  { id: 'reviews', label: 'Review Loop (W3)' },
  { id: 'manuscript', label: 'Manuscript & Figures (W4)' },
  { id: 'assurance', label: 'Assurance (4-Layer)' },
  { id: 'lifecycle', label: 'Lifecycle (W5-W7)' },
  { id: 'journal', label: 'Journal' },
]

const VALID_TAB_IDS = new Set(RUN_TABS.map((t) => t.id))

export function parseHash(rawHash) {
  const cleaned = String(rawHash || '')
    .replace(/^#\/?/, '')
    .trim()
  if (!cleaned) {
    return { view: 'launch', runId: null, tab: null }
  }
  const parts = cleaned.split('/').filter(Boolean)
  if (parts[0] === 'wiki') {
    return { view: 'wiki', runId: null, tab: null }
  }
  if (parts[0] === 'system') {
    return { view: 'system', runId: null, tab: null }
  }
  if (parts[0] === 'runs' && parts[1]) {
    const runId = decodeURIComponent(parts[1])
    const candidateTab = parts[2] ? decodeURIComponent(parts[2]) : 'discovery'
    const tab = VALID_TAB_IDS.has(candidateTab) ? candidateTab : 'discovery'
    return { view: 'run', runId, tab }
  }
  return { view: 'launch', runId: null, tab: null }
}

export function runHref(runId, tab = 'discovery') {
  return `#/runs/${encodeURIComponent(runId)}/${encodeURIComponent(tab)}`
}

export function navigateTo(hash) {
  window.location.hash = hash
}

export function useRoute() {
  const [route, setRoute] = useState(() => parseHash(window.location.hash))

  useEffect(() => {
    const onHash = () => setRoute(parseHash(window.location.hash))
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  return route
}
