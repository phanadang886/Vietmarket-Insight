"""Download all raw reference assets used by VietMarket Insight.

Outputs into data/raw/ :
  vn_provinces_wards_geojson.zip   (thanglequoc - provinces + 3321 ward boundaries)
  openadmin_all_ward.json           (bilingual names + coords for 3321 wards)
  openadmin_all_province.json       (bilingual names + coords for 34 provinces)
  vietmap_admin_new_province.json
  vietmap_admin_new_ward.json
  vietmap_mapping_old_to_new.xlsx   (63 -> 34 address mapping)
"""
from __future__ import annotations

import pathlib
import sys
import urllib.parse

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (vietmarket-insight-data-fetch)"}

ASSETS = [
    ("vn_provinces_wards_geojson.zip",
     "https://raw.githubusercontent.com/thanglequoc/vietnamese-provinces-database/master/json/vn_provinces_wards_geojson.zip"),
    ("openadmin_all_province.json",
     "https://raw.githubusercontent.com/open-admin-data/vietnam-administrative-divisions/main/data/all-province.json"),
    ("openadmin_all_ward.json",
     "https://raw.githubusercontent.com/open-admin-data/vietnam-administrative-divisions/main/data/all-ward.json"),
    ("vietmap_admin_new_province.json",
     "https://raw.githubusercontent.com/vietmap-company/vietnam_administrative_address/main/admin_new/province.json"),
    ("vietmap_admin_new_ward.json",
     "https://raw.githubusercontent.com/vietmap-company/vietnam_administrative_address/main/admin_new/ward.json"),
    ("vietmap_mapping_old_to_new.xlsx",
     "https://raw.githubusercontent.com/vietmap-company/vietnam_administrative_address/main/admin_mapping/admin_mapping_old_to_new_10_25.xlsx"),
]


def main() -> int:
    failures = []
    for name, url in ASSETS:
        dest = RAW / name
        if dest.exists() and dest.stat().st_size > 100:
            print(f"[skip] {name} ({dest.stat().st_size:,} bytes)")
            continue
        print(f"[get ] {name}")
        try:
            with requests.get(url, timeout=300, headers=HEADERS, stream=True) as r:
                if r.status_code != 200:
                    print(f"  ! HTTP {r.status_code}")
                    failures.append(name)
                    continue
                tmp = dest.with_suffix(dest.suffix + ".part")
                with tmp.open("wb") as fh:
                    for chunk in r.iter_content(chunk_size=1 << 16):
                        fh.write(chunk)
                tmp.rename(dest)
                print(f"  -> {dest.stat().st_size:,} bytes")
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {type(exc).__name__}: {exc}")
            failures.append(name)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
