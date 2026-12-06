# Changelog

All notable changes to **Oneiros** are documented in this file. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-05

Clean-slate release of **Oneiros** (`oneiros`), replacing the retired `WEIPING_LAB` and `ExAnte` prototypes with a complete, dual-surface autonomous overnight research harness inspired by autonomous sleep-research workflows.

### Architectural Highlights

- **Dual-Surface Research Harness**: Ships simultaneously as a full Python autonomous runtime + Typer CLI (`oneiros`) + interactive FastAPI/SSE Web Workbench (**Oneiros Studio**) and as 14 portable Markdown `SKILL.md` workflow packs + JSON-RPC 2.0 stdio MCP server (`oneiros mcp`) for Claude Code, Codex, Antigravity, and Cursor.
- **Stage 1 (`W1`) — Epistemic Gap Graph (`VECG`), Research Wiki & Micro-Pilot Ratchet (`SMPR`)**:
  - Multi-source retrieval across OpenAlex, arXiv, and Semantic Scholar (`discover`, `extend`, and `transfer` modes).
  - Verbatim span verification (`verify_verbatim_span`) and union-find contradiction/gap clustering with Mermaid export.
  - Persistent **Research Wiki** (`.wiki/`) blocking repetition of documented `dead_ends` via TF-IDF similarity.
  - Stateless cross-family kill critique followed by runnable Python **Micro-Pilots** scored by $U(h) = \Delta/\hat{\sigma} + \gamma\,\text{Nov} - C$.
- **Stage 2 (`W2` & `W3`) — Self-Healing Experiment Engine (`CASH`) & Cold-Context Orthogonal Review (`THEMIS` / `SOAR`)**:
  - Synthesizes complete, runnable multi-arm + ablation Python suites (zero `TODO` placeholders) or mounts existing repositories.
  - Pre-run Python AST static analyzer + cold-thread cross-family code audit catching test-split label leakage, self-normalized metric inflation, asymmetric baseline crippling, unseeded RNG, and forbidden calls before compute.
  - M0 single-seed sanity probe, error-class **Self-Healing Debugger**, local sandbox runner, remote **SSH GPU** dispatcher, external cluster JSON ingestion, and empirical ratchet.
  - **Stateless Cold-Thread Cross-Family Review Loop (`THEMIS`)**: enforces distinct model families between executor and reviewer, opens a fresh zero-history thread (`cold_thread_nonce`) every round across 7 NeurIPS/ICLR rubric dimensions, tracks monotonic resolution via an append-only `ObligationsLedger`, runs a 2-thread zero-context Senior Area Chair `kill-argument` gate, applies a 4-GPU-hour budget cap, and persists `REVIEW_STATE.json` for crash recovery.
- **Stage 3 (`W4`–`W7`) — Lineage-Locked Manuscript, 5-Layer Forensic Assurance (`ARGUS` / `ECAC-5`) & Lifecycle Suite**:
  - Deterministic vector SVG/PNG/PDF figure renderer directly from `stage2/ledger.json`.
  - Claim-Evidence Lineage Matrix (`claim_id -> result_sha256`), Markdown + LaTeX + BibTeX compiler, and `pdflatex` PDF build.
  - **5-Layer Epistemic Assurance & Forensics (`ARGUS`)** with 6-state verdicts (`PASS`, `WARN`, `FAIL`, `NOT_APPLICABLE`, `BLOCKED`, `ERROR`) and SHA-256 `STALE` audit invalidation: `experiment-audit` -> `result-to-claim` -> `numeric-forensics` -> `paper-claim-audit` -> `citation-context-audit`.
  - **Reproducible 3-Benchmark Evaluation Suite** (`oneiros benchmark`): `HiddenDiscovery-12` (sealed-oracle discovery across 4 ML domains), `IntegrityTrap-60` (60-package forensic defect benchmark across `F1`--`F6`), and `ReviewDrift-36` (108-state multi-round placebo vs. substantive review calibration benchmark).
  - Post-submission workflows: `W5` Safe Rebuttal (Coverage, Provenance, Commitment & OpenReview character gates), `W6` Isolated Venue Resubmit (5-layer double-blind anonymity scan + frozen BibTeX guard), `W7` Beamer & HTML Talk Slides, and SHA-256 stamped `SHOWCASE.html`.

### Flaws Corrected from Prior Prototypes

- Restored full end-to-end autonomous research capabilities (runnable code synthesis, self-healing debugging, auto-review loops, figure generation, rebuttal, resubmit, slides, Research Wiki, and interactive Web Studio) that `ExAnte` had stripped away.
- Eliminated `WEIPING_LAB`'s non-runnable `TODO` bridge skeletons, same-family self-review defaults (`executor` == `auditor`), broken `vlab-api` entry point, trusted producer `p_value` fields, and 9 unused third-party dependencies.
