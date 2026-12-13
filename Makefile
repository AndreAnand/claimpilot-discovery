LEGACY_DOCS ?= ../claimpilot-legacy/customer-docs
.PHONY: install discover docs probe garages test lint

install:
	pip install -e '.[dev]'

discover: docs probe garages   ## run the whole Discover stage (legacy API must be up)

docs:      ## customer documents -> knowledge-pack/
	python -m discovery.convert_docs --src $(LEGACY_DOCS) --out knowledge-pack

probe:     ## official API doc vs reality -> findings/api-gap-report.md
	python -m discovery.probe_api --targets probe-targets.json --out findings

garages:   ## partner pages -> findings/garages.json + accuracy score
	python -m discovery.garages --engine local --out findings

test:
	pytest -q

lint:
	ruff check .
