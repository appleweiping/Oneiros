// Minimal hash router: #/settings, #/runs/<id>, #/runs/<id>/<tab>.

import { useSyncExternalStore } from 'react'

export const TABS = [
  { id: 'conjecture', label: 'Conjecture' },
  { id: 'prereg', label: 'Pre-registration' },
  { id: 'ledger', label: 'Ledger' },
  { id: 'report', label: 'Report' },
  { id: 'journal', label: 'Journal' },
  { id: 'verify', label: 'Verify' },
]

const TAB_IDS = new Set(TABS.map((t) => t.id))

function subscribe(callback) {
  window.addEventListener('hashchange', callback)
  return () => window.removeEventListener('hashchange', callback)
}

function getHash() {
  return window.location.hash
}

export function parseRoute(hash) {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean).map(decodeURIComponent)
  if (parts[0] === 'settings') return { view: 'settings' }
  if (parts[0] === 'runs' && parts[1]) {
    return { view: 'run', runId: parts[1], tab: TAB_IDS.has(parts[2]) ? parts[2] : null }
  }
  return { view: 'home' }
}

export function useRoute() {
  return parseRoute(useSyncExternalStore(subscribe, getHash, () => ''))
}

export function runHref(runId, tab) {
  return `#/runs/${encodeURIComponent(runId)}${tab ? `/${tab}` : ''}`
}

export function navigate(href) {
  window.location.hash = href.replace(/^#/, '')
}
