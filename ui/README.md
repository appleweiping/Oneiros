# Oneiros Studio (`ui/`)

Interactive web workbench (`oneiros-ui` v1.0.0) for the Oneiros autonomous overnight research harness.

Oneiros Studio pairs with `oneiros serve` (`oneiros/api.py`) to launch deterministic showcase demos or autonomous sleep runs, monitor live SHA-256 hash-chained workflow events over Server-Sent Events (`/api/stream`), inspect the persistent Research Wiki, audit cross-family Reviewer Independence, and navigate every artifact across workflows `W1` through `W7`.

## Development

Requires Node.js >= 22.18.

```bash
# Terminal 1: start the FastAPI + SSE Studio server on 127.0.0.1:8765
python -m oneiros.cli serve --port 8765

# Terminal 2: run Vite dev server on http://localhost:5173 (proxies /api to 127.0.0.1:8765)
npm --prefix ui install
npm --prefix ui run dev
```

To proxy `/api` to a custom port or host during development, set `ONEIROS_API_URL`:

```bash
ONEIROS_API_URL=http://127.0.0.1:8769 npm --prefix ui run dev
```

## Production Build

```bash
npm --prefix ui run build
python -m oneiros.cli serve --port 8765
```

When `ui/dist` exists, `oneiros serve` serves the compiled SPA bundle directly at `/` alongside `/api/*`.

## Verification Gates

```bash
npm --prefix ui run lint
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
```

## Workbench Views and Run Tabs

- **Launch & Overview (`#/`)**: 1-click Deterministic Showcase launcher (`POST /api/demo`), Autonomous Sleep Run form (`POST /api/sleep`), 3-stage architecture overview, and workspace runs table.
- **Research Wiki (`#/wiki`)**: Cross-run entity counts, Outer-Loop Meta-Diagnostics recommendations, Documented Dead Ends anti-repetition table, Tracked Experiments, and audited claims.
- **System & Independence (`#/system`)**: Role-to-model routing table, cross-family Reviewer Independence checks (`cross_family_ok`, `cold_thread_enforced`), loop budgets, and `/api/doctor` diagnostics.
- **Run Workspace (`#/runs/<id>/<tab>`)**:
  1. `Discovery (W1)`: Epistemic Gaps table, Candidate Hypotheses ratchet table, Mermaid source block, and verbatim literature spans.
  2. `Experiments (W2)`: Experiment plan metadata, Self-Healing Debugger trace, recomputed multi-seed statistical ledger with inline SVG confidence-interval plots, and collapsible `run_experiment.py` source.
  3. `Review Loop (W3)`: Score trajectory summary and round-by-round cards displaying all 7 rubric dimensions, `cold_thread_nonce`, Senior AC Kill Memo, weaknesses, and budget-bounded actions.
  4. `Manuscript & Figures (W4)`: Inline rendered vector SVG charts, rendered `paper.md` (`react-markdown` + `remark-gfm`), and source views for `paper.tex`, `references.bib`, and `claim_lineage.json`.
  5. `Assurance (4-Layer)`: 4-Layer Assurance Cascade table, Layer 3 prose calibration diffs, journal chain snapshot, and interactive `Re-run Verification` (`GET /api/runs/{id}/verify`).
  6. `Lifecycle (W5-W7)`: Safe Rebuttal (`REBUTTAL_RICH.md` + copyable `OPENREVIEW_PASTE.txt` + safety gates), 5-layer double-blind Venue Resubmit (`resubmit_report.json`), Conference Talk (`SPEAKER_NOTES.md`), and direct link to `SHOWCASE.html` (`/api/runs/{id}/showcase`).
  7. `Journal`: Hash-chained `events.jsonl` event trace with expandable canonical JSON payloads.

## Visual Invariants

Oneiros Studio follows a strict white academic layout (`#ffffff` surfaces, `#d8e0e8` slate borders, system sans + monospace + serif stacks, zero external font requests, zero pill badges, and zero checkmark or cross symbols).
