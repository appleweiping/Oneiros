---
name: exante
description: Maintain, extend or release the ExAnte pre-registration-first research agent without weakening its evidence guarantees.
---

# ExAnte project skill

Use this skill for any implementation, release, maintenance or upgrade work in this repository.

## Workflow

1. Read `AGENTS.md`, `README.md`, `docs/RESULT_CONTRACT.md` and the modules you will touch.
2. Before you edit, find the invariant your change touches (lock finality, untrusted results,
   ledger purity, monotone level caps, LLMs only propose). If a change would weaken one, stop
   and raise it with the user.
3. Add or update tests in `tests/` alongside the change. Tampering, amendment and
   claim-language rules each need a regression test.
4. Run `exante demo` and check that the outcome and the verify result still make sense. The demo
   is synthetic and must stay labelled that way.
5. Run the full gate from `AGENTS.md`. All of it must pass before you commit.

## Release checklist

- Bump the version in `exante/__init__.py`, `pyproject.toml`, `ui/package.json` and
  `CITATION.cff`, and add a `CHANGELOG.md` entry. `scripts/release_scan.py` enforces consistency.
- README claims must describe implemented behaviour only. Do not quote benchmark numbers unless
  a reproducible experiment backs them.
- Keep `docs/assets/framework.svg` in sync with the code, and re-render it with
  `rsvg-convert -z 2 docs/assets/framework.svg -o docs/assets/framework.png`.

## Where things live

| Concern | Module |
|---|---|
| Verbatim claim verification | `exante/conjecture/claims.py` |
| Anomaly severity | `exante/conjecture/anomaly.py` |
| Kill tests and Bradley–Terry | `exante/conjecture/tournament.py` |
| Power analysis | `exante/prereg/power.py` |
| Lock and amendment policy | `exante/prereg/lock.py` |
| Attested runner | `exante/prereg/runner.py` |
| Result contract | `exante/ledger/ingest.py` |
| Verdicts and level caps | `exante/ledger/scorer.py` |
| Claim lexicon and linter | `exante/ledger/calibrator.py` |
| Integrity re-derivation | `exante/ledger/verify.py` |
