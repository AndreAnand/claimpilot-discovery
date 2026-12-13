# Playbook 01: explore the back-office with Playwright MCP

**Goal:** learn the handlers' real workflow from the UI they use, and find data that is not in the API.
**Tool:** Playwright MCP inside Claude Code (VS Code). It reads the page's accessibility tree, which is fast and deterministic.
**Rules of engagement:** staging only, a test account, read-only actions. Never click buttons that change data.

## Setup

`.mcp.json` in this repo already declares the server. In VS Code, open the Claude Code panel and run `/mcp` to check that `playwright` is connected.

The back-office runs at `http://localhost:8000/backoffice` (from a Dev Container: `http://host.docker.internal:8000/backoffice`).

## Prompt to paste into Claude Code

```text
Using the playwright MCP server:
1. Open http://localhost:8000/backoffice/login and sign in with the test account
   gestionnaire / demo (test credentials for the simulated system).
2. On the claims list, record the columns and the default filter.
3. Open three different claims. For each, list every field label shown on screen.
4. Compare those labels with findings/observed-schema.json (fields returned by the API).
5. Write findings/ui-inventory.md with:
   - a screen inventory table (screen, URL pattern, purpose, key fields)
   - fields visible in the UI but absent from the API
   - anything a handler would need for triage that neither shows
Do not click anything other than links and the login button.
```

## Expected findings (so you can check your run)

- A "Note gestionnaire" free-text field exists only in the UI (see the legacy repo's `SECURITY_TESTS.md`, ST-03).
- The policyholder name and formula appear on the claim screen; the API needs a second call (`/v1/polices/{id}`).
- The list defaults to status `OUVERT`.

## Turn it into a regression test (optional)

```text
Using playwright, record the login + open-claim flow and write it as a Playwright test in
tests-e2e/backoffice.spec.ts. Use role-based locators, not CSS selectors.
```

This test reappears in Sprint 5 as the seed for `claimpilot-qa-agent`.
