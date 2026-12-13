# Playbook 02: turn raw discovery into decisions (Claude Code)

Run these prompts in Claude Code from the repo root, after `make discover`. Each one writes a file in `findings/`. Review and correct each file: you own the findings, Claude drafts them.

## 1. Process map

```text
Read knowledge-pack/*.md (cite the `source:` front-matter for every step).
Write findings/process-map.md: the current triage process as a table
(step, actor, system, input, output, rule, source). Then list the 5 steps that cost
the most time according to the training deck, with the evidence.
```

## 2. Glossary (FR → EN, business → system)

```text
From knowledge-pack/*.md and findings/observed-schema.json, write findings/glossary.md:
French business term | English term | API field (if any) | definition | source.
Include every enum value (formule, statut, type_sinistre).
```

## 3. Triage rules as testable statements

```text
From knowledge-pack/procedure_triage_sinistres_auto.md, extract every rule the copilot
must respect into findings/triage-rules.md, one per line, each with an ID (R-01...),
the exact source section, and how it could be tested automatically.
```

These rules become the triage Skill (Sprint 2) and the eval assertions (Sprint 3), so mistakes here propagate. Review them with care.

## 4. Discovery summary for the "customer"

```text
Write findings/discovery-summary.md for Atlas's head of claims (1 page, plain English):
what we learned, the top 5 risks (from api-gap-report.md), what we propose to connect
in Sprint 1, and the questions we need them to answer.
```
