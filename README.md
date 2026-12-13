# claimpilot-discovery: Stage 1, Discover

![ci](https://github.com/AndreAnand/claimpilot-discovery/actions/workflows/ci.yml/badge.svg) ![python](https://img.shields.io/badge/python-3.12-blue) ![mcp](https://img.shields.io/badge/MCP-read--only-6f42c1) ![license](https://img.shields.io/badge/license-MIT-green) ![data](https://img.shields.io/badge/data-100%25%20synthetic-orange)

> Part of **[ClaimPilot](https://github.com/AndreAnand/claimpilot-platform)**, a claims-triage copilot built as a Forward Deployed Engineering engagement. Start at the hub for the architecture and the full stack.

Part of **ClaimPilot** (see `claimpilot-platform/docs/PLAN.md`). This repo turns the customer's documents, legacy API and web pages into a **knowledge pack and evidence-based findings** that drive every later stage.

## What it does

| Tool | Command | Output | Guide chapter |
|---|---|---|---|
| Document converter (MarkItDown) | `make docs` | `knowledge-pack/*.md` with source + sha256 front-matter | 1.2 |
| **API gap analysis** | `make probe` | `findings/api-gap-report.md`, `observed-schema.json` | 1.x (FDE habit) |
| Garage-page extractor + **accuracy score** | `make garages` | `findings/garages.json`, `garage-extraction-accuracy.json` | 1.1 (Firecrawl) |
| Back-office exploration (Playwright MCP) | `playbooks/01-…` | `findings/ui-inventory.md` | 1.4 |
| Synthesis with Claude Code | `playbooks/02-…` | process map, glossary, triage rules, summary | n/a |

## Sample result (committed in `findings/`)

The gap analysis against the 2021 official doc found **20 gaps**, including:

- **high**: dates documented as `AAAA-MM-JJ`, returned as `dd/mm/yyyy`
- **high**: undocumented personal-data field `iban_tiers`
- undocumented endpoints: claim list with `X-Total-Count` pagination, attachments, garages
- enum drift: `TIERS_PLUS`, `REFUSE`, `CATASTROPHE_NATURELLE`, `STATIONNEMENT` missing from the doc
- documented field `code_expert` no longer exists

Each finding becomes a design decision in `claimpilot-mcp` (anti-corruption layer, data minimisation, open enums).

## Run

The legacy API must be running (`claimpilot-platform`: `make up`, or `claimpilot-legacy`: `make run`).

```bash
make install
make discover      # docs + probe + garages
make test
```

From the Dev Container, the legacy API is reached at `http://host.docker.internal:8000` (preset in `devcontainer.json`).

## Optional engines

- **Firecrawl**: `pip install -e '.[firecrawl]'`, set `FIRECRAWL_API_KEY`, then `python -m discovery.garages --engine firecrawl`. Hosted Firecrawl can't reach `localhost`; use public pages or a self-hosted Firecrawl container on the Compose network.
- **Browser-Use**: `pip install -e '.[browser]'` for scripted agent exploration (the playbook uses Playwright MCP instead).
- **Exa**: add `claude mcp add --transport http exa https://mcp.exa.ai/mcp` for background research.

## Security notes

Reads customer documents, the legacy API (read-only token) and public partner pages. Writes only local files. Treats all fetched content as untrusted. No personal data in findings.
