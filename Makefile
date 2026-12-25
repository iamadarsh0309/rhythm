.PHONY: help setup agents dev build verify test migrate seed makemigrations check

PNPM := npx --yes pnpm@10.34.10
PY := backend/.venv/bin/python

help:
	@echo 'make setup   install locked dependencies'
	@echo 'make dev     start a local seeded demo'
	@echo 'make verify  check, build and test with disposable data'
	@echo 'make agents  verify active OpenCode worker restrictions'

setup:
	uv sync --project backend --python 3.13 --locked
	$(PNPM) --dir frontend install --frozen-lockfile --ignore-scripts
	$(PNPM) --dir testing install --frozen-lockfile --ignore-scripts

agents:
	python3 infrastructure/check_agents.py

dev test migrate seed makemigrations:
	$(PY) infrastructure/run.py $@

check:
	backend/.venv/bin/ruff check backend infrastructure
	backend/.venv/bin/ruff format --check backend infrastructure
	testing/node_modules/.bin/tsc -p testing

build:
	$(PNPM) --dir frontend run build
	$(PY) infrastructure/budget.py

verify: check build
	$(PY) infrastructure/run.py verify
