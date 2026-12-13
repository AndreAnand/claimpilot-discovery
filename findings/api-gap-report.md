# API gap report: SinistraNet v1

Sampled 12 claims and 12 policies. Findings: **2 high**, 8 medium, 10 low.

| Severity | Endpoint | Kind | Field | Detail |
|---|---|---|---|---|
| high | `GET /v1/sinistres/{num_sinistre}` | format mismatch | `date_survenance` | Doc says AAAA-MM-JJ, API returns dd/mm/yyyy: normalise at the MCP boundary |
| high | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `iban_tiers` | Possible personal data: decide whether the copilot needs it (minimisation) |
| medium | `/v1/garages` | undocumented endpoint | `-` | Exists and returns 200 |
| medium | `/v1/sinistres/{claim}/pieces` | undocumented endpoint | `-` | Exists and returns 200 |
| medium | `/v1/sinistres?taille=5` | undocumented endpoint | `-` | Exists and returns 200 (pagination: X-Total-Count header) |
| medium | `GET /v1/polices/{num_police}` | enum mismatch | `formule` | Undocumented values: TIERS_PLUS |
| medium | `GET /v1/polices/{num_police}` | personal data (documented) | `titulaire` | Needed for triage? If not, drop it at the MCP boundary |
| medium | `GET /v1/sinistres/{num_sinistre}` | documented field missing | `code_expert` | In the doc, never returned by the API (removed or renamed?) |
| medium | `GET /v1/sinistres/{num_sinistre}` | enum mismatch | `statut` | Undocumented values: REFUSE |
| medium | `GET /v1/sinistres/{num_sinistre}` | enum mismatch | `type_sinistre` | Undocumented values: CATASTROPHE_NATURELLE, STATIONNEMENT |
| low | `GET /v1/polices/{num_police}` | undocumented field | `bonus_malus` | types ['number'] |
| low | `GET /v1/polices/{num_police}` | undocumented field | `date_effet` | types ['string'] |
| low | `GET /v1/polices/{num_police}` | undocumented field | `options` | types ['array'] |
| low | `GET /v1/polices/{num_police}` | undocumented field | `statut` | types ['string'] |
| low | `GET /v1/polices/{num_police}` | undocumented field | `vehicule` | types ['string'] |
| low | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `circonstances` | types ['string'] |
| low | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `date_declaration` | types ['string'] |
| low | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `garage_id` | types ['null', 'string'] |
| low | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `montant_regle_eur` | types ['null', 'number'] |
| low | `GET /v1/sinistres/{num_sinistre}` | undocumented field | `pieces` | types ['array'] |

## Endpoint probe

| Path | Status | In doc |
|---|---|---|
| `/v1/sinistres/{claim}` | 200 | yes |
| `/v1/sinistres?taille=5` | 200 | no |
| `/v1/sinistres/{claim}/pieces` | 200 | no |
| `/v1/sinistres/{claim}/historique` | 404 | no |
| `/v1/garages` | 200 | no |
| `/v1/experts` | 404 | no |

## Consequences for the Connect stage

- Normalise dates and translate field names in the MCP server (anti-corruption layer).
- Drop personal-data fields the copilot does not need (e.g. `iban_tiers`).
- Treat enums as open: unknown values must not crash the copilot.
- Ask the customer to confirm undocumented endpoints before relying on them.
