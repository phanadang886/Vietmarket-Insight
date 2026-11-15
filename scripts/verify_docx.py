"""Verify the generated .docx: paragraph/table/image counts and the first paragraphs."""
from __future__ import annotations

import pathlib

from docx import Document

ROOT = pathlib.Path(__file__).resolve().parents[1]
path = ROOT / "docs" / "VietMarket_Insight_Report.docx"

doc = Document(path)
paras = doc.paragraphs
tables = doc.tables
images = len(doc.inline_shapes)

print(f"file       : {path.name} ({path.stat().st_size/1024:,.0f} KB)")
print(f"paragraphs : {len(paras)}")
print(f"tables     : {len(tables)}")
print(f"images     : {images}")

heads = [p.text for p in paras if p.style.name.startswith("Heading") or p.style.name == "Title"]
print(f"\nheadings ({len(heads)}):")
for h in heads:
    print("   ", h[:90])

print("\nfirst 12 non-empty paragraphs:")
cnt = 0
for p in paras:
    if p.text.strip():
        print("   ", p.text[:110])
        cnt += 1
        if cnt >= 12:
            break
