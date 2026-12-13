"""API gap analysis: compare the customer's official API doc with what the API really returns.

FDE reality: the doc is old, the API has moved on. This script turns "I think the doc is wrong"
into evidence: missing fields, undocumented fields (with a PII heuristic), format and enum
mismatches, and undocumented endpoints. Output: findings/api-gap-report.md + observed-schema.json.

    python -m discovery.probe_api --targets probe-targets.json --out findings
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import httpx

from .settings import client

DATE_FR = re.compile(r"^\d{2}/\d{2}/\d{4}$")
DATE_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PII_HINTS = ("iban", "email", "mail", "tel", "phone", "titulaire", "nom", "adresse", "address", "naissance")
TYPE_MAP = {"str": "string", "float": "number", "int": "number", "bool": "boolean", "list": "array",
            "dict": "object", "NoneType": "null"}


# ---------- 1. parse the official doc ----------
def parse_doc(markdown: str) -> dict[str, dict[str, dict]]:
    """Return {"GET /v1/x/{id}": {field: {"type": ..., "desc": ...}}} from '## GET path' + tables."""
    spec: dict[str, dict[str, dict]] = {}
    current = None
    for line in markdown.splitlines():
        m = re.match(r"^##\s+(GET|POST|PUT|DELETE)\s+(\S+)", line)
        if m:
            current = f"{m.group(1)} {m.group(2)}"
            spec[current] = {}
            continue
        if line.startswith("## "):
            current = None
        if current and line.startswith("|") and not re.match(r"^\|\s*-", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 3 and cells[0].lower() not in {"champ", "field"}:
                spec[current][cells[0]] = {"type": cells[1], "desc": cells[2]}
    return spec


# ---------- 2. observe the real API ----------
def observe(payloads: list[dict]) -> dict[str, dict]:
    obs: dict[str, dict] = defaultdict(lambda: {"types": set(), "formats": set(), "values": set()})
    for p in payloads:
        for k, v in p.items():
            o = obs[k]
            o["types"].add(TYPE_MAP.get(type(v).__name__, type(v).__name__))
            if isinstance(v, str):
                if DATE_FR.match(v):
                    o["formats"].add("dd/mm/yyyy")
                elif DATE_ISO.match(v):
                    o["formats"].add("yyyy-mm-dd")
                if v.isupper() and len(v) <= 30 and " " not in v:
                    o["values"].add(v)
    return {k: {"types": sorted(v["types"]), "formats": sorted(v["formats"]), "values": sorted(v["values"])}
            for k, v in obs.items()}


# ---------- 3. compare ----------
def compare(endpoint: str, documented: dict[str, dict], observed: dict[str, dict]) -> list[dict]:
    findings = []
    for f in documented:
        if f not in observed:
            findings.append({"endpoint": endpoint, "kind": "documented field missing", "field": f, "severity": "medium",
                             "detail": "In the doc, never returned by the API (removed or renamed?)"})
    for f, o in observed.items():
        if f not in documented:
            pii = any(h in f.lower() for h in PII_HINTS)
            findings.append({"endpoint": endpoint, "kind": "undocumented field", "field": f,
                             "severity": "high" if pii else "low",
                             "detail": ("Possible personal data: decide whether the copilot needs it (minimisation)"
                                        if pii else f"types {o['types']}")})
            continue
        d = documented[f]
        desc = d["desc"]
        if any(h in f.lower() for h in PII_HINTS):
            findings.append({"endpoint": endpoint, "kind": "personal data (documented)", "field": f,
                             "severity": "medium", "detail": "Needed for triage? If not, drop it at the MCP boundary"})
        if "AAAA-MM-JJ" in desc and "dd/mm/yyyy" in o["formats"]:
            findings.append({"endpoint": endpoint, "kind": "format mismatch", "field": f, "severity": "high",
                             "detail": "Doc says AAAA-MM-JJ, API returns dd/mm/yyyy: normalise at the MCP boundary"})
        doc_enum = set(re.findall(r"\b[A-Z][A-Z_]{2,}\b", desc)) - {"AAAA", "MM", "JJ", "SIN"}
        if doc_enum and o["values"]:
            extra = set(o["values"]) - doc_enum
            if extra and len(o["values"]) <= 12:
                findings.append({"endpoint": endpoint, "kind": "enum mismatch", "field": f, "severity": "medium",
                                 "detail": f"Undocumented values: {', '.join(sorted(extra))}"})
        doc_type = d["type"].lower()
        if doc_type in {"string", "number"} and o["types"] and doc_type not in o["types"]:
            findings.append({"endpoint": endpoint, "kind": "type mismatch", "field": f, "severity": "medium",
                             "detail": f"Doc: {doc_type}, observed: {o['types']}"})
    return findings


# ---------- 4. run ----------
def run(targets: dict, out: Path, http: httpx.Client | None = None) -> list[dict]:
    http = http or client()
    spec = parse_doc(Path(targets["documented_doc"]).read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    findings: list[dict] = []
    observed_all: dict[str, dict] = {}

    claims = [http.get(f"/v1/sinistres/{cid}").json() for cid in targets["sample_claim_ids"]]
    policies = [http.get(f"/v1/polices/{c['num_police']}").json() for c in claims if "num_police" in c]
    for endpoint, payloads in (("GET /v1/sinistres/{num_sinistre}", claims), ("GET /v1/polices/{num_police}", policies)):
        observed_all[endpoint] = observe(payloads)
        findings += compare(endpoint, spec.get(endpoint, {}), observed_all[endpoint])

    claim = targets["sample_claim_ids"][0]
    doc_patterns = [re.compile("^" + re.sub(r"\{[^}]+\}", "[^/]+", e.split(" ", 1)[1]) + "$") for e in spec]
    endpoints = []
    for cand in targets["candidate_endpoints"]:
        path = cand.replace("{claim}", claim)
        r = http.get(path)
        documented = any(p.match(path.split("?")[0]) for p in doc_patterns)
        endpoints.append({"path": cand, "status": r.status_code, "documented": documented,
                          "total_header": r.headers.get("X-Total-Count")})
        if r.status_code == 200 and not documented:
            findings.append({"endpoint": cand, "kind": "undocumented endpoint", "field": "-", "severity": "medium",
                             "detail": "Exists and returns 200" + (" (pagination: X-Total-Count header)"
                                                                  if r.headers.get("X-Total-Count") else "")})
    (out / "observed-schema.json").write_text(json.dumps(observed_all, indent=2, ensure_ascii=False), encoding="utf-8")
    _report(out, findings, endpoints, len(claims), len(policies))
    return findings


def _report(out: Path, findings: list[dict], endpoints: list[dict], n_claims: int, n_policies: int) -> None:
    order = {"high": 0, "medium": 1, "low": 2}
    findings = sorted(findings, key=lambda f: (order[f["severity"]], f["endpoint"], f["field"]))
    counts = {s: sum(f["severity"] == s for f in findings) for s in order}
    lines = ["# API gap report: SinistraNet v1", "",
             (f"Sampled {n_claims} claims and {n_policies} policies. "
             f"Findings: **{counts['high']} high**, {counts['medium']} medium, {counts['low']} low."), "",
             "| Severity | Endpoint | Kind | Field | Detail |", "|---|---|---|---|---|"]
    lines += [f"| {f['severity']} | `{f['endpoint']}` | {f['kind']} | `{f['field']}` | {f['detail']} |" for f in findings]
    lines += ["", "## Endpoint probe", "", "| Path | Status | In doc |", "|---|---|---|"]
    lines += [f"| `{e['path']}` | {e['status']} | {'yes' if e['documented'] else 'no'} |" for e in endpoints]
    lines += ["", "## Consequences for the Connect stage", "",
              "- Normalise dates and translate field names in the MCP server (anti-corruption layer).",
              "- Drop personal-data fields the copilot does not need (e.g. `iban_tiers`).",
              "- Treat enums as open: unknown values must not crash the copilot.",
              "- Ask the customer to confirm undocumented endpoints before relying on them."]
    (out / "api-gap-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--targets", type=Path, default=Path("probe-targets.json"))
    ap.add_argument("--out", type=Path, default=Path("findings"))
    a = ap.parse_args()
    f = run(json.loads(a.targets.read_text()), a.out)
    print(f"{len(f)} findings -> {a.out / 'api-gap-report.md'}")


if __name__ == "__main__":
    main()
