# CLAUDE.md

Follow [`AGENTS.md`](AGENTS.md). It is the single source of truth for invariants and
validation. Quick orientation:

- `exante/conjecture/`: Stage 1 (claims → anomaly graph → hypotheses → kill tests → tournament)
- `exante/prereg/`: Stage 2 (compiler, power analysis, hash lock and amendments, attested runner)
- `exante/ledger/`: Stage 3 (ingest, statistics, scorer, calibrator/linter, report writer, verify)
- `exante/core/`: canonical JSON, the hash-chained journal, models, workspace and redaction
- `exante/llm/`: provider backends, prompts and the offline `ScriptedLLM`
- `exante/service.py`: the orchestration API that `cli.py` and the read-only `api.py` share
- `ui/`: the Ledger Console (React + Vite), which only reads from `/api`

Run `exante demo` for an offline, synthetic end-to-end check. Run `python -m pytest -q` before
proposing changes.
