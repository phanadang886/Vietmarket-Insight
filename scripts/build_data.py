"""Build the VietMarket Insight data layer.

Inputs (data/raw, downloaded by fetch_*.py):
  vn_provinces_wards_geojson.zip  -> boundaries for 34 provinces + 3321 wards
  ebi_2025_provinces63.csv        -> EBI 2025 index + Annex-1 basics (63 pre-2025 provinces)
  pci_2025_provinces.csv          -> PCI 2025 dossier data (34 provinces)
  vietmap_admin_new_*.json        -> bilingual names / slugs
  vietmap_mapping_old_to_new.xlsx -> 63 -> 34 address mapping

Outputs:
  data/geo/provinces_34.geojson
  data/geo/wards/<province_code>.geojson          (lazy loaded by the app)
  data/geo/ward_index.csv
  data/provinces_34.csv          (master fact table, 34 rows)
  data/wards_3321.csv            (ward/commune attributes)
  data/mapping_63_to_34.csv      (legacy -> post-2025 province mapping)
  data/data_catalog.csv          (metadata for the Data Manager page)
  data/version.json              (dataset version + build stamp)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import zipfile

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data"
GEO = DATA / "geo"
CURATED = DATA / "curated"

BUILD_DATE = dt.date(2026, 11, 14)
DATASET_VERSION = "1.0.0"

# --------------------------------------------------------------------------------------
# 1. Master reference table for the 34 post-2025 province-level units.
#    Population / area: NQ 202/2025/QH15 + CV 2896/BNV-CQĐP (2025).
#    GRDP (billion VND, 2024): Cục Thống kê provincial statistics.
# --------------------------------------------------------------------------------------
PROVINCES: list[dict] = [
    # code, name, name_en, level, region, capital, area, population, grdp2024, merged_from(EBI names)
    ("01", "Hà Nội", "Hanoi", "Thành phố trực thuộp Trung ương", "Đồng bằng sông Hồng", "Hà Nội",
     3359.84, 8807523, 1425521, ["Ha Noi"]),
    ("04", "Cao Bằng", "Cao Bang", "Tỉnh", "Trung du và miền núi phía Bắc", "Cao Bằng",
     6700.39, 573119, 25204, ["Cao Bang"]),
    ("08", "Tuyên Quang", "Tuyen Quang", "Tỉnh", "Trung du và miền núi phía Bắc", "TP Tuyên Quang",
     13795.50, 1865270, 86247, ["Tuyen Quang", "Ha Giang"]),
    ("11", "Điện Biên", "Dien Bien", "Tỉnh", "Trung du và miền núi phía Bắc", "Điện Biên",
     9539.93, 673091, 31663, ["Dien Bien"]),
    ("12", "Lai Châu", "Lai Chau", "Tỉnh", "Trung du và miền núi phía Bắc", "Lai Châu",
     9068.73, 512601, 31025, ["Lai Chau"]),
    ("14", "Sơn La", "Son La", "Tỉnh", "Trung du và miền núi phía Bắc", "Sơn La",
     14109.83, 1404587, 76626, ["Son La"]),
    ("15", "Lào Cai", "Lao Cai", "Tỉnh", "Trung du và miền núi phía Bắc", "Yên Bái (tỉnh Lào Cai)",
     13256.92, 1778785, 125886, ["Lao Cai", "Yen Bai"]),
    ("19", "Thái Nguyên", "Thai Nguyen", "Tỉnh", "Trung du và miền núi phía Bắc", "TP Thái Nguyên",
     8375.21, 1799489, 185614, ["Thai Nguyen", "Bac Kan"]),
    ("20", "Lạng Sơn", "Lang Son", "Tỉnh", "Trung du và miền núi phía Bắc", "Lạng Sơn",
     8310.18, 881384, 49736, ["Lang Son"]),
    ("22", "Quảng Ninh", "Quang Ninh", "Tỉnh", "Đồng bằng sông Hồng", "Quảng Ninh (Hạ Long)",
     6207.93, 1497447, 347534, ["Quang Ninh"]),
    ("24", "Bắc Ninh", "Bac Ninh", "Tỉnh", "Đồng bằng sông Hồng", "Bắc Giang (tỉnh Bắc Ninh)",
     4718.60, 3619433, 439776, ["Bac Ninh", "Bac Giang"]),
    ("25", "Phú Thọ", "Phu Tho", "Tỉnh", "Trung du và miền núi phía Bắc", "Phú Thọ (Việt Trì)",
     9361.38, 4022638, 354579, ["Phu Tho", "Vinh Phuc", "Hoa Binh"]),
    ("31", "Hải Phòng", "Hai Phong", "Thành phố trực thuộp Trung ương", "Đồng bằng sông Hồng", "TP Hải Phòng",
     3194.72, 4664124, 658381, ["Hai Phong", "Hai Duong"]),
    ("33", "Hưng Yên", "Hung Yen", "Tỉnh", "Đồng bằng sông Hồng", "TP Hưng Yên",
     2514.81, 3567943, 292602, ["Hung Yen", "Thai Binh"]),
    ("37", "Ninh Bình", "Ninh Binh", "Tỉnh", "Đồng bằng sông Hồng", "Ninh Bình",
     3942.62, 4412264, 310282, ["Ninh Binh", "Ha Nam", "Nam Dinh"]),
    ("38", "Thanh Hóa", "Thanh Hoa", "Tỉnh", "Bắc Trung Bộ", "Thanh Hóa",
     11114.71, 4324783, 316995, ["Thanh Hoa"]),
    ("40", "Nghệ An", "Nghe An", "Tỉnh", "Bắc Trung Bộ", "Nghệ An",
     16486.49, 3831694, 216994, ["Nghe An"]),
    ("42", "Hà Tĩnh", "Ha Tinh", "Tỉnh", "Bắc Trung Bộ", "Hà Tĵnh",
     5994.45, 1622901, 112855, ["Ha Tinh"]),
    ("44", "Quảng Trị", "Quang Tri", "Tỉnh", "Bắc Trung Bộ", "Quảng Bình (tỉnh Quảng Trị)",
     12700.00, 1870845, 113688, ["Quang Tri", "Quang Binh"]),
    ("46", "Huế", "Hue", "Thành phố trực thuộp Trung ương", "Duyên hải Nam Trung Bộ và Tây Nguyên", "TP Huế",
     4947.11, 1432986, 80967, ["Thua Thien Hue"]),
    ("48", "Đà Nẵng", "Da Nang", "Thành phố trực thuộp Trung ương", "Duyên hải Nam Trung Bộ và Tây Nguyên", "TP Đà Nẵng",
     11859.59, 3065628, 279926, ["Da Nang", "Quang Nam"]),
    ("51", "Quảng Ngãi", "Quang Ngai", "Tỉnh", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Quảng Ngãi",
     14832.55, 2161755, 173526, ["Quang Ngai", "Kon Tum"]),
    ("52", "Gia Lai", "Gia Lai", "Tỉnh", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Quy Nhơn (tỉnh Gia Lai)",
     21576.53, 3583693, 242008, ["Gia Lai", "Binh Dinh"]),
    ("56", "Khánh Hòa", "Khanh Hoa", "Tỉnh", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Nha Trang (tỉnh Khánh Hòa)",
     8555.86, 2243554, 188921, ["Khanh Hoa", "Ninh Thuan"]),
    ("66", "Đắk Lắk", "Dak Lak", "Tỉnh", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Buôn Ma Thuột",
     18096.40, 3346853, 203923, ["Dak Lak", "Phu Yen"]),
    ("68", "Lâm Đồng", "Lam Dong", "Tỉnh", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Đà Lạt",
     24233.07, 3872999, 319879, ["Lam Dong", "Dak Nong", "Binh Thuan"]),
    ("75", "Đồng Nai", "Dong Nai", "Tỉnh", "Đông Nam Bộ", "Biên Hòa (tỉnh Đồng Nai)",
     12737.18, 4491408, 609176, ["Dong Nai", "Binh Phuoc"]),
    ("79", "TP. Hồ Chí Minh", "Ho Chi Minh City", "Thành phố trực thuộp Trung ương", "Đông Nam Bộ", "TP Hồ Chí Minh",
     6772.59, 14002598, 2715782, ["Ho Chi Minh City", "Binh Duong", "Ba Ria - Vung Tau"]),
    ("80", "Tây Ninh", "Tay Ninh", "Tỉnh", "Đông Nam Bộ", "Tân An (tỉnh Tây Ninh)",
     8536.44, 3254170, 312466, ["Tay Ninh", "Long An"]),
    ("82", "Đồng Tháp", "Dong Thap", "Tỉnh", "Đồng bằng sông Cửu Long", "Mỹ Tho (tỉnh Đồng Tháp)",
     5938.64, 4370046, 260036, ["Dong Thap", "Tien Giang"]),
    ("86", "Vĩnh Long", "Vinh Long", "Tỉnh", "Đồng bằng sông Cửu Long", "Vĩnh Long",
     6296.20, 4257581, 254480, ["Vinh Long", "Tra Vinh", "Ben Tre"]),
    ("91", "An Giang", "An Giang", "Tỉnh", "Đồng bằng sông Cửu Long", "Rạch Giá (tỉnh An Giang)",
     9888.91, 4952238, 271346, ["An Giang", "Kien Giang"]),
    ("92", "Cần Thơ", "Can Tho", "Thành phố trực thuộp Trung ương", "Đồng bằng sông Cửu Long", "TP Cần Thơ",
     6360.83, 4199824, 281675, ["Can Tho", "Soc Trang", "Hau Giang"]),
    ("96", "Cà Mau", "Ca Mau", "Tỉnh", "Đồng bằng sông Cửu Long", "Cà Mau",
     7942.39, 2606672, 153160, ["Ca Mau", "Bac Lieu"]),
]

# Official GSO "Khảo sát mức sống dân cư 2025" income (million VND / person / month).
INCOME_2025_OFFICIAL = {
    "01": 8.374, "79": 8.064, "75": 7.174, "31": 7.139, "22": 6.917,
    "46": 5.697, "38": 5.430, "40": 4.790, "44": 4.502, "42": 4.457,
    "14": 3.052, "12": 2.920, "04": 2.690, "11": 2.583,
}
NATIONAL_INCOME_2023 = 5.415   # thousand VND / month (GSO)
NATIONAL_INCOME_2025 = 6.005   # thousand VND / month (GSO)

# Legacy (pre-2025) province -> new province, for the legacy-name search index.
EBI_TO_NEW: dict[str, str] = {}
for _p in PROVINCES:
    for _old in _p[9]:
        EBI_TO_NEW[_old] = _p[0]


# --------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------
def strip_accents(s: str) -> str:
    from unicodedata import normalize

    return normalize("NFD", s).replace("\u0111", "d").replace("\u0110", "D")


def slugify(s: str) -> str:
    s = strip_accents(s).lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s


def _perp_dist(p, a, b) -> float:
    """Perpendicular distance from p to the segment a-b."""
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    den = math.hypot(dx, dy)
    if den == 0:
        return math.hypot(px - ax, py - ay)
    return abs(dx * (py - ay) - dy * (px - ax)) / den


def simplify_ring(points: list, tol: float) -> list:
    """Douglas-Peucker simplification of a closed ring (shape preserving)."""
    n = len(points)
    if n < 4 or tol <= 0:
        return points
    keep = [False] * n
    keep[0] = keep[n - 1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        best_d, best_k = -1.0, -1
        for k in range(i + 1, j):
            d = _perp_dist(points[k], points[i], points[j])
            if d > best_d:
                best_d, best_k = d, k
        if best_k > 0 and best_d > tol:
            keep[best_k] = True
            stack.append((i, best_k))
            stack.append((best_k, j))
    out = [points[i] for i in range(n) if keep[i]]
    if len(out) < 4:
        return points
    return out


def _round_points(pts: list, nd: int, tol: float) -> list:
    out: list = []
    prev = None
    for pt in pts:
        r = [round(float(pt[0]), nd), round(float(pt[1]), nd)]
        if r != prev:
            out.append(r)
            prev = r
    return simplify_ring(out, tol)


def simplify_geometry(geom: dict, nd: int, tol: float) -> dict:
    """Round + simplify a GeoJSON geometry, polygon-aware."""
    gtype = geom.get("type")
    coords = geom.get("coordinates")
    if gtype == "Point":
        return {"type": gtype, "coordinates": [round(float(coords[0]), nd), round(float(coords[1]), nd)]}
    if gtype in ("MultiPoint", "LineString"):
        return {"type": gtype, "coordinates": _round_points(coords, nd, tol)}
    if gtype == "Polygon":
        rings = [_round_points(r, nd, tol) for r in coords]
        rings = [r for r in rings if len(r) >= 4]
        return {"type": gtype, "coordinates": rings or coords}
    if gtype == "MultiPolygon":
        polys = []
        for poly in coords:
            rings = [_round_points(r, nd, tol) for r in poly]
            rings = [r for r in rings if len(r) >= 4]
            if rings:
                polys.append(rings)
        return {"type": gtype, "coordinates": polys or coords}
    return geom


def write_geojson(features: list[dict], path: pathlib.Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False),
        encoding="utf-8",
    )


# --------------------------------------------------------------------------------------
# 2. Geometry
# --------------------------------------------------------------------------------------
def build_geometry() -> tuple[pd.DataFrame, pd.DataFrame]:
    zip_path = RAW / "vn_provinces_wards_geojson.zip"
    prov_features: list[dict] = []
    ward_rows: list[dict] = []
    wards_by_prov: dict[str, list[dict]] = {}

    with zipfile.ZipFile(zip_path) as z:
        names = sorted(n for n in z.namelist() if n.endswith(".geojson"))
        for n in names:
            with z.open(n) as fh:
                gj = json.loads(fh.read().decode("utf-8"))
            for feat in gj.get("features", []):
                props = feat.get("properties", {})
                geom = feat.get("geometry") or {}
                if "/wards/" in n:
                    code = str(props.get("code", ""))
                    # the province code is the folder name (geojson/<NN_province>/wards/...)
                    folder = n.split("/")[1] if "/" in n else ""
                    pcode = folder[:2]
                    full = props.get("fullName", props.get("name", ""))
                    wtype = "Phường"
                    for token, label in (("Phường", "Phường"), ("Xã", "Xã"), ("Đặc khu", "Đặc khu")):
                        if full.startswith(token):
                            wtype = label
                            break
                    feat["properties"] = {
                        "code": code,
                        "name": props.get("name", ""),
                        "nameEn": props.get("nameEn", ""),
                        "fullName": full,
                        "type": wtype,
                        "province_code": pcode,
                        "areaKm2": props.get("areaKm2"),
                        "postalCode": props.get("postalCode", ""),
                    }
                    feat["geometry"] = simplify_geometry(geom, 5, 0.00035)
                    wards_by_prov.setdefault(pcode, []).append(feat)
                    ward_rows.append(feat["properties"])
                else:
                    pcode = str(props.get("code", ""))
                    feat["properties"] = {
                        "code": pcode,
                        "name": props.get("name", ""),
                        "nameEn": props.get("nameEn", ""),
                        "fullName": props.get("fullName", ""),
                        "areaKm2": props.get("areaKm2"),
                    }
                    feat["geometry"] = simplify_geometry(geom, 5, 0.0009)
                    prov_features.append(feat)

    write_geojson(prov_features, GEO / "provinces_34.geojson")
    print(f"  provinces_34.geojson  : {len(prov_features)} features")

    ward_dir = GEO / "wards"
    ward_dir.mkdir(parents=True, exist_ok=True)
    for stale in ward_dir.glob("*.geojson"):   # clear previous (possibly stale) files
        stale.unlink()
    for pcode, feats in wards_by_prov.items():
        write_geojson(feats, ward_dir / f"{pcode}.geojson")
    total = sum(len(v) for v in wards_by_prov.values())
    size = sum((ward_dir / f"{k}.geojson").stat().st_size for k in wards_by_prov)
    print(f"  wards/<code>.geojson  : {total} features in {len(wards_by_prov)} files, {size/1e6:.1f} MB")

    prov_df = pd.DataFrame([f["properties"] for f in prov_features])
    ward_df = pd.DataFrame(ward_rows)
    return prov_df, ward_df


# --------------------------------------------------------------------------------------
# 3. EBI 63 -> 34 aggregation
# --------------------------------------------------------------------------------------
def aggregate_ebi() -> pd.DataFrame:
    ebi = pd.read_csv(DATA / "ebi_2025_provinces63.csv")
    ebi["new_code"] = ebi["province"].map(EBI_TO_NEW)
    missing = ebi[ebi["new_code"].isna()]
    if len(missing):
        print("  !! EBI provinces with no new mapping:", list(missing["province"]))
    ebi = ebi.dropna(subset=["new_code"])

    def wavg(group: pd.DataFrame, col: str) -> float:
        w = group["population_2023_thousand"]
        v = group[col]
        mask = v.notna()
        if not mask.any():
            return float("nan")
        return float((v[mask] * w[mask]).sum() / w[mask].sum())

    rows = []
    for code, g in ebi.groupby("new_code"):
        rows.append(
            {
                "code": code,
                "ebi_2025_score": wavg(g, "ebi_2025_score"),
                "ebi_infra_score": wavg(g, "infra_score"),
                "ebi_b2c_score": wavg(g, "b2c_score"),
                "ebi_b2b_score": wavg(g, "b2b_score"),
                "enterprises_per_1000_2023": wavg(g, "enterprises_per_1000_2023"),
                "income_2023_musd_per_month": wavg(g, "income_per_capita_2023_thousand_vnd_month") / 1000,
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------
# 4. PCI 2025 parsing (34 provinces)
# --------------------------------------------------------------------------------------
def parse_pci() -> pd.DataFrame:
    text = (RAW / "pci2025_extracted.txt").read_text(encoding="utf-8")
    lines = text.split("\n")
    starts = [i for i, ln in enumerate(lines) if "Thông tin chung" in ln]
    rows = []
    for idx, s in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else min(len(lines), s + 120)
        block = lines[s:end]
        prov_line = next((ln for ln in block if ln.startswith("Tỉnh/Thành phố")), "")
        province = prov_line.replace("Tỉnh/Thành phố", "").strip()
        province = re.sub(r"\s*\.\s*", ". ", province)  # "TP . Hà Nội" -> "TP. Hà Nội"

        def grab(prefix: str) -> str:
            for ln in block:
                if ln.startswith(prefix):
                    return ln[len(prefix):].strip()
            return ""

        def vn_num(s: str) -> float | None:
            s = s.replace(" ", "").replace("%", "")
            m = re.search(r"-?\d+(?:[.,]\d+)?", s)
            if not m:
                return None
            return float(m.group().replace(",", "."))

        def signed_dot(s: str) -> float | None:
            m = re.search(r"(-?\d+(?:\.\d+)?)", s.replace(" ", ""))
            return float(m.group()) if m else None

        grdp = vn_num(grab("Tăng trưởng GRDP 2025"))
        new_biz = vn_num(grab("Số doanh nghiệp tư nhân thành lập mới/1000 dân"))
        expansion = vn_num(grab("Tỷ lệ doanh nghiệp có kế hoạch mở rộng SXKD 2 năm tới"))
        profit = vn_num(grab("Tỷ lệ doanh nghiệp kinh doanh có lãi năm 2025"))
        group_line = grab("Phân nhóm chất lượng điều hành")
        vs_nat = signed_dot(grab("Điểm số PCI so với trung vị quốc gia"))
        vs_reg = signed_dot(grab("Điểm số PCI so với trung vị vùng"))
        region = grab("Vùng").strip()

        cstp: dict[str, float] = {}
        for j, ln in enumerate(block):
            m = re.match(r"CSTP (0[1-9]) - ", ln)
            if not m:
                continue
            # the value can sit on this line or on one of the next two (wrapped label)
            chunk = ln
            for k2 in range(j + 1, min(j + 3, len(block))):
                chunk += " " + block[k2]
            vals = [float(x.replace(",", ".")) for x in re.findall(r"\d+[.,]\d+", chunk)]
            if vals:
                cstp[m.group(1)] = vals[0]

        rows.append(
            {
                "pci_province": province,
                "pci_region": region,
                "grdp_growth_2025_pct": grdp,
                "new_private_firms_per_1000": new_biz,
                "firms_planning_expansion_pct": expansion,
                "profitable_firms_pct": profit,
                "pci_governance_group": group_line,
                "pci_vs_national_median": vs_nat,
                "pci_vs_region_median": vs_reg,
                **{f"pci_cstp{k}": v for k, v in cstp.items()},
            }
        )
    df = pd.DataFrame(rows)
    df["pci_province"] = df["pci_province"].str.replace(r"^TP\.\s*", "TP. ", regex=True)
    return df


# --------------------------------------------------------------------------------------
# 5. Legacy -> new mapping (from the vietmap workbook)
# --------------------------------------------------------------------------------------
def build_mapping() -> pd.DataFrame:
    src = RAW / "vietmap_mapping_old_to_new.xlsx"
    rows: list[dict] = []
    if src.exists():
        try:
            xl = pd.ExcelFile(src)
            for sheet in xl.sheet_names:
                df = xl.parse(sheet)
                cols = {c.strip().lower(): c for c in df.columns}
                old_col = next((c for k, c in cols.items() if "tỉnh cũ" in k or "province_old" in k or k == "old"), None)
                new_col = next((c for k, c in cols.items() if "tỉnh mới" in k or "province_new" in k or k == "new"), None)
                ward_old = next((c for k, c in cols.items() if "xã cũ" in k or "ward_old" in k), None)
                ward_new = next((c for k, c in cols.items() if "xã mới" in k or "ward_new" in k), None)
                if not old_col:
                    continue
                for _, r in df.iterrows():
                    old_p = r.get(old_col)
                    new_p = r.get(new_col) if new_col else None
                    if pd.isna(old_p):
                        continue
                    rows.append(
                        {
                            "old_province": str(old_p).strip(),
                            "new_province": ("" if new_p is None or pd.isna(new_p) else str(new_p).strip()),
                            "old_ward": ("" if ward_old is None or pd.isna(r.get(ward_old)) else str(r.get(ward_old)).strip()),
                            "new_ward": ("" if ward_new is None or pd.isna(r.get(ward_new)) else str(r.get(ward_new)).strip()),
                        }
                    )
        except Exception as exc:  # noqa: BLE001
            print(f"  !! could not parse {src.name}: {type(exc).__name__}: {exc}")

    # Always ship a province-level legacy index built from the official resolution.
    prov_rows = []
    for p in PROVINCES:
        code, name = p[0], p[1]
        merged = p[9]
        if len(merged) == 1:
            prov_rows.append({"old_province": merged[0], "new_province": name, "new_province_code": code,
                              "relation": "unchanged"})
        else:
            for old in merged:
                prov_rows.append({"old_province": old, "new_province": name, "new_province_code": code,
                                  "relation": "merged"})
    prov_df = pd.DataFrame(prov_rows).drop_duplicates(subset=["old_province"])

    ward_map = pd.DataFrame(rows)
    if not ward_map.empty:
        ward_map = ward_map.drop_duplicates(subset=["old_province", "old_ward", "new_ward"])
    return prov_df, ward_map


# --------------------------------------------------------------------------------------
# 6. Master table
# --------------------------------------------------------------------------------------
def build_master(prov_df: pd.DataFrame, ward_df: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame(
        PROVINCES,
        columns=["code", "name", "name_en", "level", "region", "capital", "area_km2",
                 "population_2025", "grdp_2024_billion_vnd", "merged_from"],
    )
    df["merged_from"] = df["merged_from"].apply(lambda x: ", ".join(x))
    df["merged_from_vi"] = df["merged_from"]

    df = df.merge(prov_df[["code", "nameEn", "fullName"]], on="code", how="left")
    df = df.rename(columns={"nameEn": "geo_name_en", "fullName": "full_name"})

    df = df.merge(aggregate_ebi(), on="code", how="left")

    pci = parse_pci()
    pci = pci.drop_duplicates(subset=["pci_province"])

    def norm_name(s: str) -> str:
        s = str(s).upper().replace(".", " ")
        s = re.sub(r"\b(TP|THANH PHO)\b", " ", s)
        return re.sub(r"\s+", " ", s).strip()

    df["_key"] = df["name"].map(norm_name)
    pci["_key"] = pci["pci_province"].map(norm_name)
    df = df.merge(pci, on="_key", how="left")
    df = df.drop(columns=["pci_province", "_key"])

    ctx = pd.read_csv(CURATED / "logistics_and_fnb_context.csv", dtype={"code": str})
    ctx["code"] = ctx["code"].str.zfill(2)
    df["code"] = df["code"].astype(str)
    df = df.merge(ctx, on="code", how="left")

    # ---- derived indicators ----------------------------------------------------------
    df["population_density_per_km2"] = (df["population_2025"] / df["area_km2"]).round(1)
    df["grdp_per_capita_2024_musd"] = (df["grdp_2024_billion_vnd"] * 1e9 / df["population_2025"] / 1e6).round(1)
    df["grdp_per_capita_2024_usd"] = (df["grdp_2024_billion_vnd"] * 1e9 / df["population_2025"] / 25_000).round(0)

    factor = NATIONAL_INCOME_2025 / NATIONAL_INCOME_2023
    df["income_2025_musd_per_month"] = df["code"].map(INCOME_2025_OFFICIAL)
    df["income_2025_estimate_musd_per_month"] = (df["income_2023_musd_per_month"] * factor).round(3)
    df["income_source"] = df["code"].map(lambda c: "GSO KSMS 2025" if c in INCOME_2025_OFFICIAL else "")
    df["income_musd_per_month"] = df["income_2025_musd_per_month"].fillna(
        df["income_2025_estimate_musd_per_month"]
    )
    df["income_is_estimate"] = df["code"].map(lambda c: c not in INCOME_2025_OFFICIAL)

    df["has_seaport"] = df["ports"].fillna("").str.len() > 0
    df["has_airport"] = df["airports"].fillna("").str.len() > 0
    df["industrial_zone_count_named"] = df["industrial_zones"].fillna("").apply(
        lambda s: 0 if not s else len([x for x in s.split(",") if x.strip()])
    )
    df["logistics_score_0_10"] = (
        df["has_seaport"].astype(int) * 3.0
        + df["has_airport"].astype(int) * 2.5
        + (df["industrial_zone_count_named"] > 0).astype(int) * 2.0
        + (df["industrial_zone_count_named"] >= 3).astype(int) * 2.5
    ).round(1)

    df["env_index_0_10"] = df[[f"pci_cstp0{i}" for i in range(1, 10)]].mean(axis=1).round(2)
    df["digital_index_0_100"] = df["ebi_2025_score"].round(1)
    df["search_key"] = df.apply(
        lambda r: " ".join([str(r["name"]), str(r["name_en"]), slugify(str(r["name"])),
                            slugify(str(r["name_en"])), str(r["code"])]).lower(),
        axis=1,
    )
    df["population_share_pct"] = (df["population_2025"] / df["population_2025"].sum() * 100).round(2)
    df["grdp_share_pct"] = (df["grdp_2024_billion_vnd"] / df["grdp_2024_billion_vnd"].sum() * 100).round(2)
    df["ward_count"] = df["code"].map(ward_df.groupby("province_code").size()).fillna(0).astype(int)
    return df


# --------------------------------------------------------------------------------------
# 7. Catalog + version
# --------------------------------------------------------------------------------------
CATALOG = [
    ("L1", "Administrative boundaries (province)", "data/geo/provinces_34.geojson", "Vector (GeoJSON)",
     "thanglequoc/vietnamese-provinces-database (derived from sapnhap.bando.com.vn, MoET/MAE)", "2026-03",
     "on change of resolution", "Open data / CC-BY 4.0", "34 features", "Exact"),
    ("L1b", "Administrative boundaries (ward/commune)", "data/geo/wards/<code>.geojson", "Vector (GeoJSON)",
     "thanglequoc/vietnamese-provinces-database (derived from sapnhap.bando.com.vn)", "2026-03",
     "on change of resolution", "Open data / CC-BY 4.0", "3,321 features", "Exact"),
    ("L2", "Population 2025 (province)", "provinces_34.csv:population_2025", "Table",
     "Nghị quyết 202/2025/QH15; Công văn 2896/BNV-CQĐP 2025", "2025", "annual", "Public", "34 rows", "Official"),
    ("L2b", "Population density", "provinces_34.csv:population_density_per_km2", "Table",
     "Derived (population / area)", "2025", "annual", "Public", "34 rows", "Derived"),
    ("L3", "GRDP 2024 and per-capita GRDP", "provinces_34.csv:grdp_2024_billion_vnd", "Table",
     "Cục Thống kê (provincial statistics offices)", "2024", "annual", "Public", "34 rows", "Official"),
    ("L3b", "GRDP growth 2025 (%)", "provinces_34.csv:grdp_growth_2025_pct", "Table",
     "VCCI - Báo cáo Kinh tế tư nhân Việt Nam 2025 (PCI 2025), hồ sơ 34 tỉnh", "2025", "annual", "Public",
     "34 rows", "Official"),
    ("L4", "Average monthly income 2025", "provinces_34.csv:income_musd_per_month", "Table",
     "GSO - Khảo sát mức sống dân cư 2025 (14/34 published) + derived estimate for the rest",
     "2025", "annual", "Public", "34 rows", "Official (14) / Estimated (20)"),
    ("L4b", "Average monthly income 2023 (baseline)", "provinces_34.csv:income_2023_musd_per_month", "Table",
     "VECOM EBI 2025, Annex 1 (population-weighted to the 34 new provinces)", "2023", "annual", "Public",
     "34 rows", "Derived (weighted)"),
    ("L5", "E-commerce readiness (EBI 2025)", "provinces_34.csv:ebi_2025_score", "Table",
     "VECOM - Chỉ số Thương mại điện tử Việt Nam 2025 (Figure 34 + Annex 1)", "2025", "annual", "Public",
     "34 rows", "Derived (population-weighted from 63)"),
    ("L5b", "E-commerce components (infra / B2C / B2B)", "provinces_34.csv:ebi_infra_score,ebi_b2c_score,ebi_b2b_score",
     "Table", "VECOM EBI 2025, Figures 31-33", "2025", "annual", "Public", "34 rows", "Derived (weighted)"),
    ("L6", "Business environment (PCI 2025)", "provinces_34.csv:pci_cstp01..09,env_index_0_10", "Table",
     "VCCI - PCI 2025, hồ sơ 34 tỉnh", "2025", "annual", "Public", "34 rows", "Official"),
    ("L7", "Logistics infrastructure (ports / airports / industrial zones)", "provinces_34.csv:ports,airports,industrial_zones",
     "Table", "Cục Đường thủy nội địa & đường biển, CAM, Ministry of Transport, provincial portals",
     "2026", "semi-annual", "Public", "34 rows", "Curated"),
    ("L8", "Enterprise density 2023", "provinces_34.csv:enterprises_per_1000_2023", "Table",
     "VECOM EBI 2025, Annex 1", "2023", "annual", "Public", "34 rows", "Derived (weighted)"),
    ("L9", "Customer needs & wants insights", "data/curated/insights_fnb.csv", "Table",
     "VECOM, Google/Temasek/Bain e-Conomy SEA, Metric, retail audits + analyst field notes", "2024-2026",
     "quarterly", "Mixed (public + analyst)", "40+ records", "Analyst-curated"),
    ("L10", "Legacy -> post-2025 administrative mapping", "data/mapping_63_to_34.csv", "Table",
     "Nghị quyết 202/2025/QH15 + vietmap-company/vietnam_administrative_address", "2025", "on change of resolution",
     "CC-BY / public", "63 -> 34", "Official + open data"),
]


def build_catalog() -> pd.DataFrame:
    df = pd.DataFrame(CATALOG, columns=[
        "layer_id", "dataset", "path", "format", "source", "vintage", "refresh_cycle",
        "licence", "coverage", "quality",
    ])
    df.to_csv(DATA / "data_catalog.csv", index=False, encoding="utf-8-sig")
    return df


# --------------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------------
def main() -> None:
    print("[1/6] geometry")
    prov_df, ward_df = build_geometry()

    print("[2/6] ward attributes")
    ward_df = ward_df.copy()
    ward_df["slug"] = ward_df["name"].map(slugify)
    ward_df["slug_en"] = ward_df["nameEn"].fillna("").map(slugify)
    ward_df = ward_df.merge(
        pd.DataFrame(PROVINCES, columns=["code", "name", "name_en", "level", "region", "capital",
                                         "area_km2", "population_2025", "grdp_2024_billion_vnd", "merged_from"])[
            ["code", "name", "name_en"]
        ].rename(columns={"code": "province_code", "name": "province_name", "name_en": "province_name_en"}),
        on="province_code", how="left")
    ward_df["search_key"] = (
        ward_df["name"].fillna("") + " " + ward_df["nameEn"].fillna("") + " "
        + ward_df["slug"] + " " + ward_df["slug_en"] + " " + ward_df["province_name"].fillna("")
    ).str.lower()
    ward_df.to_csv(DATA / "wards_3321.csv", index=False, encoding="utf-8-sig")
    print(f"  wards_3321.csv        : {len(ward_df)} rows")

    print("[3/6] legacy mapping")
    prov_map, ward_map = build_mapping()
    prov_map.to_csv(DATA / "mapping_63_to_34.csv", index=False, encoding="utf-8-sig")
    if not ward_map.empty:
        ward_map.to_csv(DATA / "mapping_wards_old_to_new.csv", index=False, encoding="utf-8-sig")
    print(f"  mapping_63_to_34.csv   : {len(prov_map)} rows "
          f"({(prov_map['relation'] == 'merged').sum()} merged, "
          f"{(prov_map['relation'] == 'unchanged').sum()} unchanged)")

    print("[4/6] master province table")
    master = build_master(prov_df, ward_df)
    cols = [
        "code", "name", "name_en", "geo_name_en", "full_name", "level", "region", "capital",
        "merged_from", "area_km2", "population_2025", "population_density_per_km2", "ward_count",
        "population_share_pct", "grdp_2024_billion_vnd", "grdp_share_pct",
        "grdp_per_capita_2024_musd", "grdp_per_capita_2024_usd", "grdp_growth_2025_pct",
        "income_musd_per_month", "income_2025_musd_per_month", "income_2025_estimate_musd_per_month",
        "income_2023_musd_per_month", "income_source", "income_is_estimate",
        "ebi_2025_score", "ebi_infra_score", "ebi_b2c_score", "ebi_b2b_score",
        "pci_governance_group", "pci_vs_national_median", "pci_vs_region_median",
        "env_index_0_10", "new_private_firms_per_1000", "profitable_firms_pct",
        "firms_planning_expansion_pct", "enterprises_per_1000_2023",
        "has_seaport", "ports", "has_airport", "airports", "industrial_zones",
        "industrial_zone_count_named", "logistics_score_0_10", "logistics_note",
        "fnb_context", "search_key",
    ]
    for i in range(1, 10):
        cols.append(f"pci_cstp0{i}")
    missing = [c for c in cols if c not in master.columns]
    if missing:
        print("  !! missing columns:", missing)
    master[cols].to_csv(DATA / "provinces_34.csv", index=False, encoding="utf-8-sig")
    print(f"  provinces_34.csv      : {len(master)} rows x {len(cols)} cols")

    print("[5/6] catalog")
    build_catalog()

    print("[6/6] version + validation")
    version = {
        "dataset_version": DATASET_VERSION,
        "built_on": BUILD_DATE.isoformat(),
        "administrative_model": "post-2025 (Resolution 202/2025/QH15) - 34 provinces, 3321 wards",
        "layers": len(CATALOG),
        "provinces": int(len(master)),
        "wards": int(len(ward_df)),
        "sources": sorted({c[4].split(";")[0].strip() for c in CATALOG}),
    }
    (DATA / "version.json").write_text(json.dumps(version, ensure_ascii=False, indent=2), encoding="utf-8")

    problems = []
    if len(master) != 34:
        problems.append(f"expected 34 provinces, got {len(master)}")
    if len(ward_df) != 3321:
        problems.append(f"expected 3321 wards, got {len(ward_df)}")
    if master["population_2025"].isna().any():
        problems.append("missing population")
    if master["grdp_growth_2025_pct"].isna().any():
        problems.append("missing GRDP growth for: "
                        + ", ".join(master.loc[master["grdp_growth_2025_pct"].isna(), "name"]))
    if master["ebi_2025_score"].isna().any():
        problems.append("missing EBI for: "
                        + ", ".join(master.loc[master["ebi_2025_score"].isna(), "name"]))
    if problems:
        print("  !! VALIDATION PROBLEMS:")
        for p in problems:
            print("     -", p)
    else:
        print("  validation OK: 34 provinces, 3321 wards, all key metrics populated")
    print("done.")


if __name__ == "__main__":
    main()
