# ExAnte Agent Instructions

ExAnte is a research agent built around pre-registration. Hypotheses come from verified
contradictions in the literature. Predictions, analyses and kill criteria are hash-locked before
any result exists. Every statistic is recomputed from raw observations, and no sentence in a
report may claim more than its evidence level allows.

## Read first

Before non-trivial work, read `README.md`, `docs/RESULT_CONTRACT.md`, `pyproject.toml`,
`exante/config.py` and `.codex/skills/exante/SKILL.md`. The project skill is mandatory for
implementation, release and maintenance tasks.

## Invariants (do not weaken)

- **Never fabricate** experiments, results, baselines, benchmark numbers or citations, in code,
  tests, docs or fixtures. Synthetic demo data must stay labelled synthetic, and the ledger caps
  it at L1.
- **Locks are final.** Do not add code paths that edit a locked `prereg.vN.json` or rewrite
  journal entries. Changes go through `amend`, which records each one as a Deviation.
- **Result files are untrusted.** Producer-supplied statistics, verdicts, levels and attestation
  flags must never influence the ledger. Only runner-journaled files are attested.
- **The ledger is a pure function** of the locked pre-registration, the journaled result files and
  the analysis parameters. `exante verify` must be able to recompute it byte for byte.
- **Language is bounded by evidence.** Keep the calibrator lexicon and the level caps (unattested
  ≤ L3, underpowered or incomplete provenance ≤ L2, exploratory or synthetic ≤ L1,
  non-corroborated = L0) monotone: do not loosen them.
- **LLMs only propose.** Claims need verbatim evidence spans, hypotheses must cite existing
  anomaly ids, kills must cite existing papers, and verdicts are computed deterministically.
- Keep configuration environment-driven (`EXANTE_*`, provider `*_API_KEY`). Never commit real
  keys, private endpoints, account names or secret-shaped placeholders. Generated runs
  (`exante_runs/`, `EXANTE_HOME`) stay out of git.

## Validation

Before any commit or release:

```bash
python -m pytest -q
python scripts/run_ruff.py check exante tests scripts
python scripts/run_ruff.py format --check exante tests scripts
python scripts/release_scan.py
npm --prefix ui run lint
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
git diff --check
```

`make verify` runs the same gate on POSIX shells. On Windows, run
`powershell -ExecutionPolicy Bypass -File scripts\verify.ps1`.
