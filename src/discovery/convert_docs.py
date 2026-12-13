"""Convert the customer's documents into a Markdown knowledge pack.

Each output file gets YAML front-matter (source path, sha256, converter, date) so that
every later answer can cite where a fact came from. An index.md lists the pack.

    python -m discovery.convert_docs --src ../claimpilot-legacy/customer-docs --out knowledge-pack
"""
from __future__ import annotations

import argparse
import hashlib
from datetime import date
from pathlib import Path

from markitdown import MarkItDown

SUPPORTED = {".pdf", ".docx", ".pptx", ".xlsx", ".html", ".htm", ".csv", ".txt", ".md"}
MIN_CHARS = 200  # below this, the file is probably scanned/empty and needs OCR or a human


def convert_folder(src: Path, out: Path) -> list[dict]:
    md = MarkItDown(enable_plugins=False)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for f in sorted(p for p in src.rglob("*") if p.is_file()):
        if f.suffix.lower() not in SUPPORTED:
            report.append({"source": f.name, "status": "skipped (unsupported type)"})
            continue
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        text = md.convert(str(f)).text_content.strip()
        status = "ok" if len(text) >= MIN_CHARS else "needs review (little text: scanned?)"
        target = out / f"{f.stem}.md"
        target.write_text(
            "---\n"
            f"source: {f.name}\n"
            f"sha256: {digest}\n"
            "converter: markitdown\n"
            f"converted: {date.today().isoformat()}\n"
            f"chars: {len(text)}\n"
            "---\n\n" + text + "\n",
            encoding="utf-8",
        )
        report.append({"source": f.name, "output": target.name, "chars": len(text), "status": status})
    _write_index(out, report)
    return report


def _write_index(out: Path, report: list[dict]) -> None:
    lines = ["# Knowledge pack index", "", "| Source | Output | Characters | Status |", "|---|---|---|---|"]
    for r in report:
        lines.append(f"| {r['source']} | {r.get('output', '-')} | {r.get('chars', '-')} | {r['status']} |")
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", type=Path, default=Path("../claimpilot-legacy/customer-docs"))
    ap.add_argument("--out", type=Path, default=Path("knowledge-pack"))
    a = ap.parse_args()
    for r in convert_folder(a.src, a.out):
        print(f"{r['status']:<40} {r['source']}")


if __name__ == "__main__":
    main()
