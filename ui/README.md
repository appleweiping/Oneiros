# ExAnte Ledger Console (`ui/`)

A read-only React UI for ExAnte runs. It shows each run's three stages
(conjecture, ex-ante lock, evidence ledger) along with the compiled report, the
hash-chained journal, and server-side verification. It never changes a run.
Every lifecycle step goes through the `exante` CLI, so the journal records it in one place.

## Development

Requires Node.js >= 22.18.

```bash
# terminal 1: the read-only API (serves /api on 127.0.0.1:8765)
exante serve --port 8765

# terminal 2: Vite dev server on http://localhost:5173, proxying /api to the API
npm --prefix ui install
npm --prefix ui run dev
```

To proxy to a different API address, set `EXANTE_API_URL` (for example
`EXANTE_API_URL=http://127.0.0.1:9000 npm --prefix ui run dev`).

To get sample data, run `exante demo`. It creates a synthetic run that is clearly labelled as such.

## Build

```bash
npm --prefix ui run build   # writes ui/dist
exante serve                # serves ui/dist at '/' next to /api
```

## Checks

```bash
npm --prefix ui run lint    # zero warnings allowed
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
```

## Layout

- `src/api.js`: fetch helper and the `useApi` hook (loading, 404 / "not reached yet", errors)
- `src/route.js`: hash routes (`#/settings`, `#/runs/<id>/<tab>`)
- `src/format.js`: display-only number, p-value and digest formatting
- `src/components/`: sidebar, settings, run header and stage strip, shared components, CI bar
- `src/components/tabs/`: Conjecture, Pre-registration, Ledger, Report, Journal, Verify

Colour is used only for verdict semantics. Corroborated is green, refuted is red,
inconclusive is amber and missing is grey. Evidence levels L0–L4 are greyscale badges;
hover over a badge to see the reasons for its cap.
