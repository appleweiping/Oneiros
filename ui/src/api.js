// FastAPI + SSE client for Oneiros Studio (`oneiros/api.py`).

import { useEffect, useRef, useState } from 'react'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export async function requestJson(path, options = {}) {
  const { method = 'GET', body, signal } = options
  const headers = { Accept: 'application/json' }
  const fetchOpts = { method, headers, signal }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    fetchOpts.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(path, fetchOpts)
  } catch (err) {
    if (err?.name === 'AbortError') throw err
    throw new ApiError('Oneiros Studio API is unreachable. Start `oneiros serve` and retry.', 0)
  }

  if (!response.ok) {
    let detail = response.statusText || 'Request failed'
    try {
      const parsed = await response.json()
      if (parsed && typeof parsed.detail === 'string') {
        detail = parsed.detail
      } else if (parsed && Array.isArray(parsed.detail)) {
        detail = parsed.detail.map((item) => item.msg || JSON.stringify(item)).join('; ')
      }
    } catch {
      // Non-JSON error body; keep statusText.
    }
    throw new ApiError(detail, response.status)
  }

  return response.json()
}

export function fetchJson(path, signal) {
  return requestJson(path, { method: 'GET', signal })
}

export function postJson(path, body, signal) {
  return requestJson(path, { method: 'POST', body, signal })
}

/**
 * Declarative GET hook with derived loading state (no synchronous setState inside effects).
 */
export function useApi(path, reloadKey = 0) {
  const key = path ? `${path}#${reloadKey}` : null
  const [state, setState] = useState({ key: null, data: null, error: null })

  useEffect(() => {
    if (!key) return undefined
    const controller = new AbortController()
    fetchJson(path, controller.signal).then(
      (data) => setState({ key, data, error: null }),
      (error) => {
        if (error?.name !== 'AbortError') {
          setState({ key, data: null, error })
        }
      },
    )
    return () => controller.abort()
  }, [path, key])

  const settled = key !== null && state.key === key
  return {
    data: settled ? state.data : null,
    error: settled ? state.error : null,
    notFound: settled && state.error?.status === 404,
    loading: key !== null && !settled,
  }
}

/**
 * Live Server-Sent Events hook connected to `/api/stream`.
 * Emits live workflow events into a bounded ring buffer and triggers debounced workspace refresh.
 */
export function useEventStream(onWorkflowEvent) {
  const callbackRef = useRef(onWorkflowEvent)
  useEffect(() => {
    callbackRef.current = onWorkflowEvent
  }, [onWorkflowEvent])

  const [streamState, setStreamState] = useState({
    connection: 'connecting',
    lastEvent: null,
    events: [],
  })

  useEffect(() => {
    if (typeof EventSource === 'undefined') return undefined
    const es = new EventSource('/api/stream')
    let refreshTimer = null

    es.onopen = () => {
      setStreamState((prev) => ({ ...prev, connection: 'connected' }))
    }

    es.onmessage = (msg) => {
      if (!msg?.data) return
      try {
        const parsed = JSON.parse(msg.data)
        if (parsed.event === 'stream.connected') {
          setStreamState((prev) => ({ ...prev, connection: 'connected' }))
          return
        }
        setStreamState((prev) => ({
          connection: 'connected',
          lastEvent: parsed,
          events: [parsed, ...prev.events].slice(0, 40),
        }))
        if (refreshTimer) clearTimeout(refreshTimer)
        refreshTimer = setTimeout(() => {
          if (callbackRef.current) callbackRef.current(parsed)
        }, 220)
      } catch {
        // Ignore malformed SSE frames.
      }
    }

    es.onerror = () => {
      setStreamState((prev) => ({ ...prev, connection: 'reconnecting' }))
    }

    return () => {
      if (refreshTimer) clearTimeout(refreshTimer)
      es.close()
    }
  }, [])

  return streamState
}

export const api = {
  status: () => '/api/status',
  doctor: () => '/api/doctor',
  wiki: () => '/api/wiki',
  runs: () => '/api/runs',
  run: (id) => `/api/runs/${encodeURIComponent(id)}`,
  gapGraph: (id) => `/api/runs/${encodeURIComponent(id)}/gap-graph`,
  hypotheses: (id) => `/api/runs/${encodeURIComponent(id)}/hypotheses`,
  experiments: (id) => `/api/runs/${encodeURIComponent(id)}/experiments`,
  reviews: (id) => `/api/runs/${encodeURIComponent(id)}/reviews`,
  manuscript: (id) => `/api/runs/${encodeURIComponent(id)}/manuscript`,
  assurance: (id) => `/api/runs/${encodeURIComponent(id)}/assurance`,
  lifecycle: (id) => `/api/runs/${encodeURIComponent(id)}/lifecycle`,
  events: (id) => `/api/runs/${encodeURIComponent(id)}/events`,
  verify: (id) => `/api/runs/${encodeURIComponent(id)}/verify`,
  showcaseHref: (id) => `/api/runs/${encodeURIComponent(id)}/showcase`,

  launchDemo: (live = false) => postJson('/api/demo', { live }),
  launchSleep: (payload) => postJson('/api/sleep', payload),
  triggerRebuttal: (id, venue, charLimit = 5000) =>
    postJson(`/api/runs/${encodeURIComponent(id)}/rebuttal`, { venue, char_limit: Number(charLimit) || 5000 }),
  triggerResubmit: (id, venue) =>
    postJson(`/api/runs/${encodeURIComponent(id)}/resubmit`, { venue, char_limit: 5000 }),
  triggerTalk: (id, venue) =>
    postJson(`/api/runs/${encodeURIComponent(id)}/talk`, { venue, char_limit: 5000 }),
}
