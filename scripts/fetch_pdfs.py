"""Download and mine the official VECOM EBI 2025 + VCCI PCI 2025 PDF reports.

Outputs:
  data/raw/ebi2025.pdf
  data/raw/pci2025.pdf
  data/raw/ebi2025_extracted.txt   (all text, for manual verification)
"""
from __future__ import annotations

import pathlib

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (vietmarket-insight-data-fetch)"}

PDFS = [
    ("ebi2025.pdf", "https://esc.vn/wp-content/uploads/2025/07/Bao-cao-EBI-2025-Final-Vn.pdf"),
    ("pci2025.pdf", "https://pcivietnam.vn/uploads//VN-Bao-cao-ngan-PCI/Bao-cao-ho-so-tinh-2025.pdf"),
]


def main() -> None:
    for name, url in PDFS:
        dest = RAW / name
        if not dest.exists():
            print(f"[get ] {name}")
            r = requests.get(url, timeout=300, headers=HEADERS)
            if r.status_code != 200:
                print(f"  ! HTTP {r.status_code}")
                continue
            dest.write_bytes(r.content)
        print(f"  {name}: {dest.stat().st_size:,} bytes")

    try:
        from pypdf import PdfReader
    except ImportError:
        print("pypdf not available - skipping text extraction")
        return

    for name, _ in PDFS:
        dest = RAW / name
        if not dest.exists():
            continue
        try:
            reader = PdfReader(str(dest))
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
            out = RAW / name.replace(".pdf", "_extracted.txt")
            out.write_text(text, encoding="utf-8")
            print(f"[txt ] {name}: {len(reader.pages)} pages, {len(text):,} chars -> {out.name}")
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] {name}: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
