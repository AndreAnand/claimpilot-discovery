from pathlib import Path

from discovery.convert_docs import convert_folder
from discovery.garages import GarageFacts, extract_local, score
from discovery.probe_api import compare, observe, parse_doc

DOC = """# API
## GET /v1/sinistres/{num_sinistre}
| Champ | Type | Description |
|---|---|---|
| num_sinistre | string | Identifiant |
| date_survenance | string | Date (AAAA-MM-JJ) |
| statut | string | OUVERT, CLOS |
| code_expert | string | Code expert |
## Codes d'erreur
| Code | Sens | x |
"""


def test_parse_doc_reads_endpoint_tables():
    spec = parse_doc(DOC)
    assert list(spec) == ["GET /v1/sinistres/{num_sinistre}"]
    assert set(spec["GET /v1/sinistres/{num_sinistre}"]) == {"num_sinistre", "date_survenance", "statut", "code_expert"}


def test_compare_finds_every_gap_kind():
    spec = parse_doc(DOC)["GET /v1/sinistres/{num_sinistre}"]
    observed = observe([
        {"num_sinistre": "SIN-1", "date_survenance": "03/02/2026", "statut": "EN_EXPERTISE", "iban_tiers": "FR00 1"},
        {"num_sinistre": "SIN-2", "date_survenance": "04/02/2026", "statut": "OUVERT", "iban_tiers": "FR00 2"},
    ])
    kinds = {(f["kind"], f["field"], f["severity"]) for f in compare("E", spec, observed)}
    assert ("documented field missing", "code_expert", "medium") in kinds
    assert ("undocumented field", "iban_tiers", "high") in kinds          # PII heuristic
    assert ("format mismatch", "date_survenance", "high") in kinds
    assert ("enum mismatch", "statut", "medium") in kinds


def test_extract_local_reads_prose():
    html = ("<p>Notre taux horaire de main d'oeuvre est de 74 € TTC.</p>"
            "<p>Le règlement s'effectue directement par le client, nous ne pratiquons pas le tiers payant.</p>"
            "<p>Nous accueillons environ 12 véhicules par semaine.</p>")
    f = extract_local("GAR-001", html)
    assert (f.hourly_labour_rate_eur, f.direct_billing, f.weekly_capacity) == (74, False, 12)


def test_score():
    truth = {"G1": {"taux_horaire_eur": 70, "agree": True, "capacite_semaine": 10}}
    acc = score([GarageFacts(garage_id="G1", hourly_labour_rate_eur=70, direct_billing=False, weekly_capacity=10)], truth)
    assert acc == {"hourly_labour_rate_eur": 1.0, "direct_billing": 0.0, "weekly_capacity": 1.0}


def test_convert_folder(tmp_path: Path):
    src = tmp_path / "docs"
    src.mkdir()
    (src / "note.html").write_text("<h1>Procédure</h1><p>" + "Texte de procédure. " * 20 + "</p>", encoding="utf-8")
    (src / "image.bin").write_bytes(b"\x00\x01")
    report = convert_folder(src, tmp_path / "pack")
    assert {r["source"]: r["status"] for r in report} == {"image.bin": "skipped (unsupported type)", "note.html": "ok"}
    out = (tmp_path / "pack" / "note.md").read_text()
    assert out.startswith("---\nsource: note.html\nsha256: ")
    assert (tmp_path / "pack" / "index.md").exists()
