# Oneiros Agent & Maintainer Instructions

Oneiros is an autonomous overnight AI research harness and assurance studio (`oneiros/` Python runtime + CLI + FastAPI/SSE Studio + portable `skills/` + MCP server).

## Read First

Before making non-trivial edits, read `README.md`, `docs/RESULT_CONTRACT.md`, `docs/SKILLS_CATALOG.md`, `pyproject.toml`, `oneiros/config.py`, and `.codex/skills/oneiros/SKILL.md`.

## Core Invariants (Do Not Weaken)

1. **Never fabricate** experimental results, baselines, benchmark numbers, or citations in code, tests, docs, or examples. Every reported statistic in a manuscript or showcase must trace to raw executed seed observations in `stage2/results/*.json`.
2. **Reviewer Independence is mandatory by default.** `critic`, `reviewer`, and `auditor` must use a different model family from `executor` unless `ONEIROS_ALLOW_SAME_FAMILY=1` is explicitly set (and logged). Every review and audit round must execute with `cold_thread=True` (fresh stateless nonce, zero conversation history).
3. **Never weaken the 5-Layer Assurance Cascade (`ECAC-5`).**
   - Layer 1 (`experiment-audit`): AST static checks + cold-thread code audit before compute.
   - Layer 2 (`result-to-claim`): deterministic Welch / bootstrap CI / Hedges $g$ / Holm recomputation.
   - Layer 3 (`paper-claim-audit` / `numeric-forensics`): span-anchored numeric parity, best-seed cherry-pick detection, and deterministic narrowing of unbounded universal/proof prose.
   - Layer 4 (`citation-audit`): three-axis verification of every cited key against retrieved paper metadata and claim context.
   - Layer 5 (`kill-argument` / `ObligationsLedger`): two-thread zero-context Senior AC scrutiny and append-only SHA-256 obligation closure gate.
4. **Zero secret or private-endpoint leakage.** Keep all configuration environment-driven (`ONEIROS_*`, provider `*_API_KEY`). `oneiros/core/redact.py` and `scripts/release_scan.py` must scrub and block any `sk-*` keys or non-public gateway URLs from entering tracked files, logs, or `examples/`.
5. **Clean visual typography.** Do not introduce shield/pill badges or checkmark/cross symbols (`√`, `×`, `✓`, `✗`, `✅`, `❌`) in UI views, showcase reports, framework diagrams, or README files.

## Validation Gate

Run the full gate before any commit or release:

```bash
python -m pytest -q
python scripts/run_ruff.py check oneiros tests scripts
python scripts/run_ruff.py format --check oneiros tests scripts
python scripts/release_scan.py
npm --prefix ui run lint
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
python -m pip check
python -m pip_audit --skip-editable
git diff --check
```

`make verify` runs the complete gate on POSIX systems; `powershell -ExecutionPolicy Bypass -File scripts\verify.ps1` runs it on Windows.
