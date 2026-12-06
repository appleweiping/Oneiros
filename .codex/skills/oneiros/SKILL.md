---
name: oneiros
description: Maintain, extend, or release the Oneiros autonomous research harness without weakening Reviewer Independence, execution integrity, or secret scrubbing.
---

# Oneiros Maintainer Skill

Use this project skill whenever modifying, testing, or releasing `Oneiros`.

## Core Invariants

1. **Zero Fabrication**: Never invent experimental metrics, baselines, benchmark claims, or citations in code, tests, docs, or examples.
2. **Reviewer Independence**: Keep `critic`, `reviewer`, and `auditor` roles cross-family by default and keep `cold_thread=True` stateless per round.
3. **Pre-Compute & Post-Compute Assurance**: Never bypass AST static evaluation audits (`eval_audit.py`) or the 4-Layer Assurance Cascade (`cascade.py`).
4. **Strict Secret & Endpoint Scrubbing**: Never write API keys (`sk-...`) or private gateway URLs into tracked files, logs, or `examples/`.
5. **Clean Visual Typography**: Do not introduce shield badges or checkmark/cross icons in UI views, showcase reports, framework figures, or documentation.

## Release Gate

Run `make verify` (pytest, ruff check + format, `scripts/release_scan.py`, UI lint/build/audit, `pip check`, `pip-audit`, `git diff --check`) before every commit.
