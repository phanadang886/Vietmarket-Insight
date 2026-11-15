"""Download administrative boundary GeoJSON files (post-2025 34-province model).

Sources tried (public, free-to-use GIS datasets):
  1. nguyenduy1133/Free-GIS-Data      (Post-2025 Provinces.geojson / Wards.geojson)
  2. adminvsrm/GISData                (mirror of the above)
  3. vietmap-company/vietnam_administrative_address (ward attributes JSON)

Output: data/geo/provinces_34.geojson, data/geo/wards_3321.geojson
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.parse

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"
GEO.mkdir(parents=True, exist_ok=True)

POST2025 = "Vietnam Administrative Divisions (Post-2025) - Đơn vị hành chính Việt Nam (Từ 2025)"

CANDIDATES = {
    "provinces_34.geojson": [
        f"https://raw.githubusercontent.com/nguyenduy1133/Free-GIS-Data/main/{urllib.parse.quote(POST2025)}/Provinces.geojson",
        f"https://raw.githubusercontent.com/adminvsrm/GISData/main/{urllib.parse.quote(POST2025)}/Provinces.geojson",
    ],
    "wards_3321.geojson": [
        f"https://raw.githubusercontent.com/nguyenduy1133/Free-GIS-Data/main/{urllib.parse.quote(POST2025)}/Wards.geojson",
        f"https://raw.githubusercontent.com/adminvsrm/GISData/main/{urllib.parse.quote(POST2025)}/Wards.geojson",
    ],
    "provincial_capitals.geojson": [
        f"https://raw.githubusercontent.com/nguyenduy1133/Free-GIS-Data/main/{urllib.parse.quote(POST2025)}/Provincial_capitals.geojson",
        f"https://raw.githubusercontent.com/adminvsrm/GISData/main/{urllib.parse.quote(POST2025)}/Provincial_capitals.geojson",
    ],
}

HEADERS = {"User-Agent": "Mozilla/5.0 (vietmarket-insight-data-fetch)"}


def download(url: str, dest: pathlib.Path) -> bool:
    try:
        r = requests.get(url, timeout=120, headers=HEADERS)
    except Exception as exc:  # noqa: BLE001
        print(f"  ! {type(exc).__name__}: {exc}")
        return False
    if r.status_code != 200:
        print(f"  ! HTTP {r.status_code} -> {url}")
        return False
    dest.write_bytes(r.content)
    return True


def main() -> int:
    ok = True
    for name, urls in CANDIDATES.items():
        dest = GEO / name
        if dest.exists() and dest.stat().st_size > 1000:
            print(f"[skip] {name} already present ({dest.stat().st_size:,} bytes)")
            continue
        print(f"[get ] {name}")
        for url in urls:
            if download(url, dest):
                print(f"  -> saved {dest} ({dest.stat().st_size:,} bytes)")
                break
        else:
            print(f"  !! FAILED {name}")
            ok = False

    for name in CANDIDATES:
        path = GEO / name
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            feats = data.get("features", [])
            print(f"[ok  ] {name}: {len(feats)} features")
            if feats:
                print("       sample props:", json.dumps(feats[0].get("properties", {}), ensure_ascii=False)[:300])
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] could not parse {name}: {exc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
