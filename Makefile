# ExAnte

PY ?= python
SRC = exante tests scripts

.PHONY: help install test lint format release-scan ui-lint ui-build ui-audit verify demo clean

help:
	@echo "make install       install exante + dev extras, copy .env.example"
	@echo "make demo          offline end-to-end demo on synthetic data"
	@echo "make test          run the test suite"
	@echo "make lint          ruff check + format check"
	@echo "make verify        full release gate (tests, lint, scan, UI lint/build/audit, pip-audit)"

install:
	$(PY) -m pip install -e ".[dev]"
	cp -n .env.example .env || true

demo:
	exante demo

test:
	$(PY) -m pytest -q

lint:
	$(PY) scripts/run_ruff.py check $(SRC)
	$(PY) scripts/run_ruff.py format --check $(SRC)

format:
	$(PY) scripts/run_ruff.py format $(SRC)
	$(PY) scripts/run_ruff.py check --fix $(SRC)

release-scan:
	$(PY) scripts/release_scan.py

ui-lint:
	npm --prefix ui run lint

ui-build:
	npm --prefix ui run build

ui-audit:
	npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org

verify: test lint release-scan ui-lint ui-build ui-audit
	$(PY) -m pip check
	$(PY) -m pip_audit --skip-editable
	git diff --check

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
	rm -rf .ruff_cache .pytest_cache
