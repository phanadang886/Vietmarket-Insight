"""Cached data loaders + geo helpers."""
from __future__ import annotations

import json
import math
import statistics
import unicodedata

import pandas as pd
import streamlit as st

from . import config as C


def _strip_accents(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn"
    ).replace("đ", "d").replace("Đ", "D")


def _norm(s: str) -> str:
    return _strip_accents(s).lower().strip()


@st.cache_data(show_spinner=False)
def load_provinces() -> pd.DataFrame:
    df = pd.read_csv(C.PROVINCES_CSV, dtype={"code": str})
    df["code"] = df["code"].str.zfill(2)
    df["_norm_name"] = df["name"].map(_norm)
    df["_norm_en"] = df["name_en"].map(_norm)
    return df


@st.cache_data(show_spinner=False)
def load_wards() -> pd.DataFrame:
    df = pd.read_csv(C.WARDS_CSV, dtype={"code": str, "province_code": str})
    df["code"] = df["code"].str.zfill(5)
    df["province_code"] = df["province_code"].str.zfill(2)
    df["_norm"] = (
        df["name"].fillna("").map(_norm) + " " + df["nameEn"].fillna("").map(_norm)
        + " " + df["slug"].fillna("") + " " + df["slug_en"].fillna("")
    )
    return df


@st.cache_data(show_spinner=False)
def load_mapping() -> pd.DataFrame:
    df = pd.read_csv(C.MAPPING_CSV, dtype=str).fillna("")
    df["_norm_old"] = df["old_province"].map(_norm)
    return df


@st.cache_data(show_spinner=False)
def load_insights() -> pd.DataFrame:
    df = pd.read_csv(C.INSIGHTS_CSV)
    df["_norm"] = (
        df["insight"].fillna("").map(_norm) + " "
        + df["implication"].fillna("").map(_norm) + " "
        + df["category"].fillna("").map(_norm) + " "
        + df["tags"].fillna("").map(_norm)
    )
    return df


@st.cache_data(show_spinner=False)
def load_catalog() -> pd.DataFrame:
    return pd.read_csv(C.CATALOG_CSV)


@st.cache_data(show_spinner=False)
def load_version() -> dict:
    if C.VERSION_JSON.exists():
        return json.loads(C.VERSION_JSON.read_text(encoding="utf-8"))
    return {}


@st.cache_data(show_spinner=False)
def load_province_geojson() -> dict:
    return json.loads(C.PROVINCES_GEOJSON.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_ward_geojson(province_code: str) -> dict:
    path = C.WARD_GEOJSON_DIR / f"{province_code}.geojson"
    if not path.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_customer_responses() -> pd.DataFrame:
    if not C.CUSTOMER_CSV.exists():
        return pd.DataFrame(
            columns=["submitted_at", "province_code", "province", "channel", "segment",
                     "willingness_to_pay", "preferred_format", "notes", "consent"]
        )
    return pd.read_csv(C.CUSTOMER_CSV, dtype=str).fillna("")


# --- helpers ---------------------------------------------------------------------------
def color_for_value(value: float, vmin: float, vmax: float) -> list[int]:
    if vmax <= vmin or value is None or (isinstance(value, float) and math.isnan(value)):
        return [200, 200, 200, 160]
    t = max(0.0, min(1.0, (value - vmin) / (vmax - vmin)))
    stops = C.COLOR_STOPS
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            rgb = [int(round(c0[k] + (c1[k] - c0[k]) * f)) for k in range(3)]
            return rgb + [210]
    return list(stops[-1][1]) + [210]


def choropleth(geojson: dict, values: dict[str, float]) -> dict:
    """Return a copy of `geojson` with `value` and `fill_color` on every feature."""
    vals = [v for v in values.values() if v is not None and not (isinstance(v, float) and math.isnan(v))]
    vmin, vmax = (min(vals), max(vals)) if vals else (0, 1)
    out = {"type": "FeatureCollection", "features": []}
    for feat in geojson.get("features", []):
        props = dict(feat.get("properties", {}))
        code = str(props.get("code", "")).zfill(2)
        v = values.get(code)
        props["value"] = None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), 3)
        props["fill_color"] = color_for_value(props["value"], vmin, vmax)
        out["features"].append({"type": "Feature", "properties": props, "geometry": feat.get("geometry")})
    return out


def view_state(province_code: str | None, zoom: float = 4.0, target_px: float = 520.0) -> dict:
    """Camera that frames the country, or the *mainland* of one province.

    A naive bounding box is wrong for the coastal provinces: Đà Nẵng, Khánh Hoà,
    Kiên Giang, Bà Rịa – Vũng Tàu and Quảng Ngãi all carry offshore island
    groups (Hoàng Sa / Trường Sa / Phú Quốc), which drag the box centre far out
    to sea and leave the mainland as a speck at the edge of the canvas. We
    therefore trim the outlier 2 % of vertices before taking the box, and derive
    the zoom from the resulting span so the province fills the canvas.
    """
    if not province_code:
        return {"latitude": 16.05, "longitude": 106.9, "zoom": zoom, "pitch": 0, "bearing": 0}

    coords = _province_vertices(province_code)
    if not coords:
        return {"latitude": 16.05, "longitude": 106.9, "zoom": zoom, "pitch": 0, "bearing": 0}

    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    lon0, lon1 = min(lons), max(lons)
    lat0, lat1 = min(lats), max(lats)

    lat_c = (lat0 + lat1) / 2
    span_x = math.radians(max(lon1 - lon0, 0.01))
    span_y = abs(_mercator(lat1) - _mercator(lat0))
    span = max(span_x, span_y, 1e-4)
    z = math.log2(2 * math.pi * target_px / (512 * span))
    z = max(5.6, min(11.2, z))

    return {
        "latitude": lat_c,
        "longitude": (lon0 + lon1) / 2,
        "zoom": round(z, 2),
        "pitch": 0,
        "bearing": 0,
    }


def _mercator(lat: float) -> float:
    lat = max(-85.0, min(85.0, lat))
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


@st.cache_data(show_spinner=False)
def _province_vertices(province_code: str) -> list[list[float]]:
    """Vertices of a province, minus detached archipelagos that wreck the framing.

    Hoàng Sa (Đà Nẵng) and Trường Sa (Khánh Hoà) are drawn as enormous offshore
    polygons; a plain bounding box would put the camera in the middle of the
    East Sea. We keep the cluster of polygons around the median centre and drop
    anything further than ~2.2° away. Real islands close to the coast - Phú
    Quốc, Cát Hải, Lý Sơn - stay inside that radius and remain visible.
    """
    wgeo = load_ward_geojson(province_code)
    feats = wgeo.get("features", [])
    if not feats:
        feats = [
            f for f in load_province_geojson()["features"]
            if str(f["properties"].get("code", "")).zfill(2) == province_code
        ]

    parts: list[list[list[float]]] = []
    for f in feats:
        vs = _flatten_coords(f["geometry"]["coordinates"])
        if vs:
            parts.append(vs)
    if not parts:
        return []
    if len(parts) == 1:
        return parts[0]

    centres = [
        ((min(v[0] for v in vs) + max(v[0] for v in vs)) / 2,
         (min(v[1] for v in vs) + max(v[1] for v in vs)) / 2)
        for vs in parts
    ]
    ref_lon = statistics.median(c[0] for c in centres)
    ref_lat = statistics.median(c[1] for c in centres)
    k = math.cos(math.radians(ref_lat))
    keep = [
        vs for vs, (lo, la) in zip(parts, centres)
        if math.hypot((lo - ref_lon) * k, la - ref_lat) <= 2.2
    ]
    if len(keep) < 0.5 * len(parts):  # pathological layout - fall back to everything
        keep = parts

    out: list[list[float]] = []
    for vs in keep:
        out.extend(vs)
    return out


def _flatten_coords(coords) -> list:
    if not coords:
        return []
    if isinstance(coords[0], (int, float)):
        return [coords]
    out = []
    for c in coords:
        out.extend(_flatten_coords(c))
    return out


def fmt_num(v, spec: str = "{:,.1f}") -> str:
    if v is None:
        return "n/a"
    try:
        if pd.isna(v):
            return "n/a"
    except (TypeError, ValueError):
        pass
    return spec.format(v)
