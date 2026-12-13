"""Extract structured garage data from partner web pages, and measure extraction accuracy.

Engines:
  local      httpx + MarkItDown (HTML -> Markdown) + rules. No API key. Works on localhost.
  firecrawl  Firecrawl JSON extraction with a schema. Needs FIRECRAWL_API_KEY and a URL Firecrawl
             can reach (public site, or a self-hosted Firecrawl inside the Compose network).

The API (ground truth, in the simulation) lets us score the extractor: an FDE habit worth showing,
since extraction errors silently poison everything built on top.

    python -m discovery.garages --engine local --out findings
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
from pathlib import Path

from markitdown import MarkItDown
from pydantic import BaseModel

from .settings import BASE_URL, client


class GarageFacts(BaseModel):
    garage_id: str
    hourly_labour_rate_eur: int | None = None
    direct_billing: bool | None = None          # "tiers payant"
    weekly_capacity: int | None = None


RATE = re.compile(r"taux horaire[^0-9]{0,40}(\d{2,3})\s*€", re.IGNORECASE)
CAPACITY = re.compile(r"environ\s+(\d{1,3})\s+v[ée]hicules", re.IGNORECASE)


def extract_local(garage_id: str, html: str) -> GarageFacts:
    text = MarkItDown().convert_stream(io.BytesIO(html.encode()), file_extension=".html").text_content
    rate = RATE.search(text)
    cap = CAPACITY.search(text)
    low = text.lower()
    if "ne pratiquons pas le tiers payant" in low:
        direct = False
    elif "tiers payant" in low:
        direct = True
    else:
        direct = None
    return GarageFacts(garage_id=garage_id, hourly_labour_rate_eur=int(rate.group(1)) if rate else None,
                       direct_billing=direct, weekly_capacity=int(cap.group(1)) if cap else None)


def extract_firecrawl(garage_id: str, url: str) -> GarageFacts:  # pragma: no cover - needs API key
    from firecrawl import Firecrawl
    fc = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"], api_url=os.getenv("FIRECRAWL_API_URL"))
    schema = GarageFacts.model_json_schema()
    doc = fc.scrape(url, formats=[{"type": "json", "schema": schema,
                                   "prompt": "Extract the garage's labour rate, direct billing (tiers payant) and capacity."}])
    data = doc.json or {}
    data["garage_id"] = garage_id
    return GarageFacts(**data)


def score(extracted: list[GarageFacts], truth: dict[str, dict]) -> dict:
    fields = {"hourly_labour_rate_eur": "taux_horaire_eur", "direct_billing": "agree", "weekly_capacity": "capacite_semaine"}
    res = {}
    for ours, theirs in fields.items():
        ok = sum(getattr(e, ours) == truth[e.garage_id][theirs] for e in extracted)
        res[ours] = round(ok / len(extracted), 3) if extracted else 0.0
    return res


def run(engine: str, out: Path, limit: int = 40) -> dict:
    http = client()
    truth = {g["garage_id"]: g for g in http.get("/v1/garages").json()[:limit]}
    extracted = []
    for gid in truth:
        url = f"{BASE_URL}/partenaires/garages/{gid}"
        if engine == "firecrawl":
            extracted.append(extract_firecrawl(gid, url))
        else:
            extracted.append(extract_local(gid, http.get(f"/partenaires/garages/{gid}").text))
    acc = score(extracted, truth)
    out.mkdir(parents=True, exist_ok=True)
    (out / "garages.json").write_text(json.dumps([e.model_dump() for e in extracted], indent=2), encoding="utf-8")
    (out / "garage-extraction-accuracy.json").write_text(json.dumps({"engine": engine, "n": len(extracted),
                                                                     "accuracy": acc}, indent=2))
    return acc


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine", choices=["local", "firecrawl"], default="local")
    ap.add_argument("--out", type=Path, default=Path("findings"))
    a = ap.parse_args()
    print(json.dumps(run(a.engine, a.out), indent=2))


if __name__ == "__main__":
    main()
