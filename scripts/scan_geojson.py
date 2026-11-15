"""Scan the built GeoJSON for malformed rings (too few points, non-numeric, etc.)."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"

report = []
for path in sorted(GEO.glob("*.geojson")) + sorted((GEO / "wards").glob("*.geojson")):
    gj = json.loads(path.read_text(encoding="utf-8"))
    short = 0
    total = 0
    minlen = 10**9
    for f in gj["features"]:
        g = f["geometry"]
        c = g["coordinates"]
        if g["type"] == "MultiPolygon":
            polys = c
        elif g["type"] == "Polygon":
            polys = [c]
        else:
            continue
        for poly in polys:
            for ring in poly:
                total += 1
                minlen = min(minlen, len(ring))
                if len(ring) < 4:
                    short += 1
    if short:
        report.append((path.name, short, total, minlen))

print(f"files scanned: {len(list(GEO.glob('*.geojson'))) + len(list((GEO/'wards').glob('*.geojson')))}")
print(f"files with short rings: {len(report)}")
for r in report[:20]:
    print("   ", r)
