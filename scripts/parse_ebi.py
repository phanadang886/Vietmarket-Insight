"""Parse the VECOM EBI 2025 PDF (English) into two CSVs:

  data/ebi_2025_provinces63.csv  -> EBI index + Annex-1 basics for the 63 pre-2025 provinces
  data/ebi_2025_figures.csv      -> component indices (infrastructure / B2C / B2B)

Sources inside the PDF:
  Figure 34 - Ranking of Vietnam's E-Business Index in 2025
  Figure 31 - Human Resources & IT Infrastructure Index
  Figure 32 - B2C transaction Index
  Figure 33 - B2B transaction Index
  Annex 1  - Population, Enterprises and Income (2023)
"""
from __future__ import annotations

import csv
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data"

FIG_RE = re.compile(r"Figure (\d+):\s*([^\n]*)")
NAME_RE = re.compile(r"^([A-Za-zÀ-ỹ'\-\.]+(?:\s+[A-Za-zÀ-ỹ'\-\.]+)*?)\s+(\d+)\s*$")
ANNEX_RE = re.compile(
    r"^\s*(\d{1,2})\s+([A-Za-zÀ-ỹ'\-\. ]{3,30}?)\s+"
    r"([\d.]+)\s+([\d]+)\s+([\d.]+)\s+([\d]+)\s*$"
)


def section(text: str, start_marker: str, end_marker: str) -> str:
    i = text.find(start_marker)
    if i < 0:
        return ""
    j = text.find(end_marker, i)
    return text[i:j] if j > 0 else text[i:]


def parse_figure(text: str, fig_no: int) -> list[tuple[str, float, int]]:
    """Return [(province, score, rank)] for a numbered figure."""
    marker = f"Figure {fig_no}:"
    i = text.rfind(marker)  # last occurrence = the actual figure, not the TOC
    if i < 0:
        return []
    chunk = text[i:i + 12000]
    # stop at the next "Figure" heading or ANNEX
    nxt = chunk.find("Figure ", 5)
    if nxt > 0:
        chunk = chunk[:nxt]

    scores = [float(m.group()) for m in re.finditer(r"(?<![\d.])\d{1,3}\.\d(?![\d])", chunk)]
    pairs: list[tuple[str, float, int]] = []
    for line in chunk.split("\n"):
        line = line.strip()
        m = NAME_RE.match(line)
        if m:
            name, rank = m.group(1).strip(), int(m.group(2))
            if rank == len(pairs) + 1:
                pairs.append((name, -1.0, rank))
    # pair scores with names in rank order
    out = []
    for idx, (name, _s, rank) in enumerate(pairs):
        score = scores[idx] if idx < len(scores) else float("nan")
        out.append((name, score, rank))
    return out


def parse_annex1(text: str) -> list[dict]:
    start = text.rfind("ANNEX 1: Population, Enterprises and Income")
    chunk = text[start:start + 9000] if start >= 0 else ""
    rows = []
    for line in chunk.split("\n"):
        m = ANNEX_RE.match(line)
        if not m:
            continue
        rows.append(
            {
                "province": m.group(2).strip(),
                "population_2023_thousand": float(m.group(3)),
                "enterprises_2023": int(m.group(4)),
                "enterprises_per_1000_2023": float(m.group(5)),
                "income_per_capita_2023_thousand_vnd_month": float(m.group(6)),
            }
        )
    return rows


def main() -> None:
    text = (RAW / "ebi2025_en_extracted.txt").read_text(encoding="utf-8")

    fig34 = parse_figure(text, 34)
    print(f"Figure 34 entries: {len(fig34)}")
    fig31 = parse_figure(text, 31)
    fig32 = parse_figure(text, 32)
    fig33 = parse_figure(text, 33)
    print(f"Figure 31/32/33 entries: {len(fig31)}/{len(fig32)}/{len(fig33)}")

    annex = parse_annex1(text)
    print(f"Annex 1 rows: {len(annex)}")

    comp = {name: score for name, score, _ in fig31}
    b2c = {name: score for name, score, _ in fig32}
    b2b = {name: score for name, score, _ in fig33}

    annex_by_name = {r["province"]: r for r in annex}

    rows = []
    for name, score, rank in fig34:
        r = annex_by_name.get(name, {})
        rows.append(
            {
                "province": name,
                "ebi_2025_score": score,
                "ebi_2025_rank": rank,
                "infra_score": comp.get(name),
                "b2c_score": b2c.get(name),
                "b2b_score": b2b.get(name),
                "population_2023_thousand": r.get("population_2023_thousand"),
                "enterprises_2023": r.get("enterprises_2023"),
                "enterprises_per_1000_2023": r.get("enterprises_per_1000_2023"),
                "income_per_capita_2023_thousand_vnd_month": r.get(
                    "income_per_capita_2023_thousand_vnd_month"
                ),
            }
        )

    out = DATA / "ebi_2025_provinces63.csv"
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out} ({len(rows)} rows)")
    for r in rows[:6]:
        print("  ", r["province"], r["ebi_2025_score"], r["income_per_capita_2023_thousand_vnd_month"])


if __name__ == "__main__":
    main()
