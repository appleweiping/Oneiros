# CLAUDE.md

Follow [`AGENTS.md`](AGENTS.md) for all invariants and release checks.

## Module Orientation

- `oneiros/discovery/`: Stage 1 (`W1`) — verbatim claim extraction, epistemic gap graph, Research Wiki dead-end blocking, cross-family kill critique, and runnable Python micro-pilots.
- `oneiros/experiments/`: Stage 2 (`W2`) — multi-arm + ablation code synthesizer, error-class self-healing debugger, local sandbox & SSH GPU runner, and empirical ratchet.
- `oneiros/review/`: Stage 2 (`W3`) — stateless cold-thread cross-family adversarial review loop (`THEMIS`) with `REVIEW_STATE.json` recovery.
- `oneiros/assurance/`: Layer 1 AST/cold code audit (`eval_audit.py`), Layers 2–4 assurance cascade (`cascade.py`), and Layer 5 forensics & obligations ledger (`forensics.py`).
- `oneiros/manuscript/`: Stage 3 (`W4`) — deterministic vector SVG/PNG plots and Markdown + LaTeX + BibTeX compiler.
- `oneiros/lifecycle/`: Post-submission workflows — `W5` Safe Rebuttal, `W6` Anonymized Venue Resubmit, `W7` Beamer & HTML Talk Slides, and `SHOWCASE.html` renderer.
- `oneiros/wiki/`: Persistent Research Wiki (`papers`, `ideas`, `dead_ends`, `experiments`, `claims`) and outer-loop meta-diagnostics.
- `oneiros/mcp_server.py` & `skills/`: JSON-RPC stdio MCP server and 14 portable `SKILL.md` workflow packs.
- `ui/`: Oneiros Studio (React 19 + Vite interactive workbench with live SSE event streaming).
