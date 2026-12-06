# Oneiros Makefile

PY ?= python
SRC = oneiros tests scripts

.PHONY: help install demo sleep test lint format release-scan ui-lint ui-build ui-audit verify clean

help:
	@echo "make install       install oneiros + dev extras, copy .env.example"
	@echo "make demo          run end-to-end showcase demo (real Python execution)"
	@echo "make test          run pytest suite"
	@echo "make lint          ruff check + format check"
	@echo "make verify        full release gate (tests, lint, scan, UI lint/build/audit, pip-audit)"

install:
	$(PY) -m pip install -e ".[dev]"
	cp -n .env.example .env || true

demo:
	oneiros demo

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
