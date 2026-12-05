# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-05

**ExAnte 2.0.0 is a clean-slate rewrite of `WEIPING_LAB` v1.6.0 under a new name.** The research
direction is unchanged: phenomenon-first ideation, kill-first review and evidence-gated
writing. The old implementation enforced that direction with prompts and labels. 2.0.0 enforces
it with commitments that can be verified mechanically. Nothing from the 1.x codebase is
imported, and 1.x workspaces cannot be migrated.

### Why the rewrite

The 1.x workbench could attach "evidence-gated" labels, but it could not stop the failure that
matters most in automated research: **claim inflation**. Three causes were identified:

1. *Derivative conjecture.* Ideas were generated as recombinations of method and domain, without
   any check that a real contradiction in the literature motivated them.
2. *Post-hoc hypothesis drift.* Predictions, metrics and analyses were not frozen before
   results arrived, so a plan could quietly change to match whatever the results turned out to be.
3. *Evidence–claim gap.* The loader accepted producer-supplied statistics (for example a
   `p_value` field) after a format check, and nothing tied the strength of a sentence in the
   paper to the strength of the evidence behind it.

### Added

- **Stage 1: anomaly-grounded conjecture.** LLM-extracted claim tuples are kept only when the
  quoted span appears verbatim in the cited paper. A deterministic anomaly graph is built with
  union-find, and its severity score rewards balanced, multi-paper conflicts. Hypotheses must
  cite existing anomaly ids. Duplicates are found with TF-IDF and BM25. A kill test from a model
  of a different family only counts if it cites papers that exist. A Bradley–Terry tournament
  judges every pair in both presentation orders.
- **Stage 2: the ex-ante lock.** A pre-registration compiler enforces at least two baselines,
  at least one kill criterion and argv-only commands. An a-priori power analysis
  (Bonferroni-planned) sets the seeds per arm. Canonical JSON is SHA-256 locked. An append-only,
  hash-chained journal records every step. Amendments become versioned Deviations, and a
  prediction changed after results arrive is demoted to exploratory. The attested runner executes
  only frozen commands and refuses re-runs.
- **Stage 3: the evidence ledger.** Ingest follows result contract 2.0: only raw per-seed
  observations bound to a locked digest are accepted. Statistics are recomputed with the standard
  library only: one-sided Welch t, a deterministic bootstrap CI seeded from the digest, Hedges g
  and Holm adjustment. Each prediction gets one of four verdicts (corroborated, refuted,
  inconclusive, missing). Kill criteria are applied, and evidence levels L0–L4 use monotone caps.
- **Claim calibration.** A deterministic linter maps verbs to evidence levels. Sentences that
  overreach are replaced with ledger template sentences. Reports (Markdown and LaTeX) always
  include *Negative and Inconclusive Results* and *Deviations* sections.
- `exante verify` re-derives the journal chain, the lock, the result files, the ledger (by
  recomputing it) and the report from disk. It now also fails a report compiled from an older
  ledger.
- `exante demo`: a fully offline, deterministic run on clearly labelled synthetic data. It uses a
  scripted LLM whose writer deliberately over-claims so the linter has something to catch.
- Model backends for Anthropic and any OpenAI-compatible endpoint (OpenAI, DeepSeek, OpenRouter,
  or a self-hosted compatible URL), with a cross-family rule for the adversary and judge roles.
- A read-only FastAPI service and the **Ledger Console** UI (React 19 + Vite).
- `CITATION.cff`, a new logo and a framework figure (`docs/assets/`).

### Removed

- The `lab/`, `cli/` and `api/` packages, the `vlab` and `vlab-api` entry points, the REPL and
  monitor, the "bridge" experiment scaffolds, the memory outbox integration, the companion-project
  context hooks, and every `WEIPING_LAB_*` / `VIPIN_LAB_*` variable. Use `EXANTE_*` instead.
- Runtime dependencies that were declared but never imported anywhere in 1.6.0: `anthropic`,
  `openai`, `numpy`, `scipy`, `arxiv`, `semanticscholar`, `aiofiles`, `jinja2`, `sse-starlette`.
  The 2.0 runtime depends only on `httpx`, `typer`, `rich`, `fastapi`, `uvicorn` and
  `python-dotenv`.

### Fixed (errors in 1.6.0)

- The `vlab-api = "api.server:app"` console script pointed at an ASGI application object, not a
  callable entry point, so it could not run. It is replaced by `exante serve`.
- Producer-supplied `p_value` / `statistics` fields were trusted after a format check. All
  statistics are now recomputed, and those fields are ignored with a warning.
- A plan could be changed after results without any trace. Locks, the hash chain and
  Deviations now make every change visible, and changes after results are demoted.
- Effect sizes only had to be *reported*; nothing compared them with a minimum effect of
  interest. A statistically significant but trivially small effect could therefore pass. Every
  prediction now registers a minimum effect δ, and a prediction whose CI excludes δ is
  **refuted**.
- The release scanner (about 2 200 lines) and the test suite (about 5 400 lines, one file over
  3 600) had grown into hard-to-audit monoliths. Both are replaced by a compact scanner and 94
  focused tests.

## [1.6.0] - 2026-08-28

Last release under the name `WEIPING_LAB` (evidence-integrity workbench). Superseded by 2.0.0.
