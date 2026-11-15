"""Extract text from the VECOM EBI 2025 PDF (English) and locate the 34-province ranking."""
from __future__ import annotations

import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PDF = RAW / "ebi2025_en.pdf"

reader = PdfReader(str(PDF))
pages = []
for i, p in enumerate(reader.pages):
    try:
        pages.append(p.extract_text() or "")
    except Exception:  # noqa: BLE001
        pages.append("")
text = "\n\f\n".join(pages)
out = RAW / "ebi2025_en_extracted.txt"
out.write_text(text, encoding="utf-8")
print(f"pages={len(reader.pages)} chars={len(text):,} -> {out.name}")

for m in re.finditer(r"(?i)(ranking|rank\s+of|Figure \d+.*index)", text):
    seg = text[m.start():m.start() + 120].replace("\n", " ")
    if "index" in seg.lower() and "province" in seg.lower():
        print(m.start(), "|", seg[:120])
