// Read-only client for the ExAnte API. The console never mutates a run: every lifecycle
// step goes through the CLI so it is journaled from a single place.

import { useEffect, useState } from 'react'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export async function fetchJson(path, signal) {
  let response
  try {
    response = await fetch(path, { signal, headers: { Accept: 'application/json' } })
  } catch (err) {
    if (err?.name === 'AbortError') throw err
    throw new ApiError('The ExAnte API is unreachable. Is `exante serve` running?', 0)
  }
  if (!response.ok) {
    let detail = response.statusText || 'request failed'
    try {
      const body = await response.json()
      if (body && typeof body.detail === 'string') detail = body.detail
    } catch {
      // Non-JSON error body: keep the status text.
    }
    throw new ApiError(detail, response.status)
  }
  return response.json()
}

/**
 * Fetch a JSON resource. `path` may be null to skip fetching. Changing `reloadKey`
 * re-fetches the same path. Loading state is derived (no synchronous setState in effects).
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
        if (error?.name !== 'AbortError') setState({ key, data: null, error })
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

export const api = {
  status: () => '/api/status',
  runs: () => '/api/runs',
  run: (id) => `/api/runs/${encodeURIComponent(id)}`,
  part: (id, part) => `/api/runs/${encodeURIComponent(id)}/${part}`,
}
