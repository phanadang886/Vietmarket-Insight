"""deck.gl builders for the clickable two-level map.

One map object is rendered at a time:

* ``country``  - the 34 province polygons
* ``province`` - the wards / communes of the selected province
* ``ward``     - same ward polygons, with the chosen ward highlighted

Every layer carries a stable ``id`` because ``st.pydeck_chart`` requires it when
selection events are switched on, and every deck exposes the ``codes`` list in
the *same order as the GeoJSON features* so a click index can always be mapped
back to an official administrative code.
"""
from __future__ import annotations

import pandas as pd
import pydeck as pdk

from . import config as C
from . import loader as L
from .scoring import compute_mai

LAYER_PROVINCES = "provinces"
LAYER_WARDS = "wards"

ACCENT = [241, 109, 74, 240]        # SeoulBrew coral
SELECTED_FILL = [16, 24, 40, 235]   # dark navy - reads as "selected" against the blue→red ramp
ACCENT_LINE = [16, 24, 40, 255]
BORDER = [255, 255, 255, 210]
BORDER_SELECTED = [255, 176, 32, 255]

TOOLTIP_STYLE = {"backgroundColor": "#101828", "color": "#fff", "fontSize": "12px"}


# --- values -------------------------------------------------------------------------------
def metric_values(df: pd.DataFrame, metric_key: str) -> dict[str, float]:
    """Map province code -> value for a stored column or a derived layer."""
    if metric_key == C.MAI_LAYER_KEY:
        scored = compute_mai(df, C.MAI_PRESETS["F&B / Coffee chain"])
        return scored.set_index("code")["mai"].astype(float).to_dict()
    return df.set_index("code")[metric_key].astype(float).to_dict()


def metric_meta(metric_key: str) -> dict:
    return C.layer_meta(metric_key)


def top_by_metric(df: pd.DataFrame, metric_key: str, n: int = 5) -> pd.DataFrame:
    values = metric_values(df, metric_key)
    out = df.copy()
    out["_value"] = out["code"].map(values)
    top = out.nlargest(n, "_value")[["name", "_value"]].rename(
        columns={"name": "Province", "_value": metric_meta(metric_key)["label"]}
    )
    top[top.columns[1]] = top[top.columns[1]].map(
        lambda v: metric_meta(metric_key)["format"].format(v) if pd.notna(v) else "n/a")
    return top.reset_index(drop=True)


# --- layers -------------------------------------------------------------------------------
def _style(chor: dict, selected: str | None) -> list[str]:
    codes: list[str] = []
    for feat in chor["features"]:
        props = feat["properties"]
        code = str(props.get("code", "")).zfill(2)
        codes.append(code)
        is_sel = selected is not None and code == selected
        props["line_color"] = BORDER_SELECTED if is_sel else BORDER
        props["line_width"] = 3 if is_sel else 1
    return codes


def _feature(chor: dict, code: str | None) -> dict | None:
    """The single choropleth feature that carries `code`, if it exists."""
    if not code:
        return None
    for feat in chor["features"]:
        if str(feat["properties"].get("code")) == str(code):
            return feat
    return None


def build_country_map(
    df: pd.DataFrame,
    geo: dict,
    metric_key: str,
    selected_code: str | None = None,
    zoom: float = 4.6,
) -> tuple[pdk.Deck, list[str]]:
    values = metric_values(df, metric_key)
    chor = L.choropleth(geo, values)
    codes = _style(chor, selected_code)
    meta = metric_meta(metric_key)

    layer = pdk.Layer(
        "GeoJsonLayer",
        id=LAYER_PROVINCES,
        data=chor,
        stroked=True,
        filled=True,
        pickable=True,
        auto_highlight=True,
        highlight_color=[255, 214, 10, 160],
        get_fill_color="properties.fill_color",
        get_line_color="properties.line_color",
        get_line_width="properties.line_width",
        line_width_min_pixels=1,
        line_width_max_pixels=3,
    )
    layers = [layer]
    sel = _feature(chor, selected_code)
    if sel is not None:
        layers.append(pdk.Layer(
            "GeoJsonLayer",
            id=f"{LAYER_PROVINCES}_selected",
            data={"type": "FeatureCollection", "features": [sel]},
            stroked=True,
            filled=False,
            pickable=False,
            get_line_color=BORDER_SELECTED,
            get_line_width=3,
            line_width_min_pixels=3,
            line_width_max_pixels=4,
        ))
    deck = pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(**L.view_state(None, zoom=zoom)),
        tooltip={
            "html": f"<b>{{name}}</b><br/>{meta['label']}: {{value}} {meta['unit']}"
                    "<br/><i>click to open its wards</i>",
            "style": TOOLTIP_STYLE,
        },
        map_style="light",
    )
    return deck, codes


def build_ward_map(
    province_code: str,
    wards: pd.DataFrame,
    selected_ward: str | None = None,
    target_px: float = 640.0,
) -> tuple[pdk.Deck, list[str]]:
    wgeo = L.load_ward_geojson(province_code)
    sub = wards[wards["province_code"] == province_code]
    values = sub.set_index("code")["areaKm2"].astype(float).to_dict()
    chor = L.choropleth(wgeo, values)
    codes = _style(chor, selected_ward)

    layers = [pdk.Layer(
        "GeoJsonLayer",
        id=LAYER_WARDS,
        data=chor,
        stroked=True,
        filled=True,
        pickable=True,
        auto_highlight=True,
        highlight_color=[255, 214, 10, 160],
        get_fill_color="properties.fill_color",
        get_line_color="properties.line_color",
        get_line_width="properties.line_width",
        line_width_min_pixels=1,
        line_width_max_pixels=3,
    )]

    # The selection is drawn as its own layer *on top* of the choropleth. Mutating
    # `properties.fill_color` on the base layer is not enough: deck.gl keeps the
    # attribute buffer it built for the base accessor, so the recoloured polygon
    # never appears. A second single-feature layer always wins the depth test.
    selected = _feature(chor, selected_ward)
    if selected is not None:
        layers.append(pdk.Layer(
            "GeoJsonLayer",
            id=f"{LAYER_WARDS}_selected",
            data={"type": "FeatureCollection", "features": [selected]},
            stroked=True,
            filled=True,
            pickable=False,
            get_fill_color=SELECTED_FILL,
            get_line_color=BORDER_SELECTED,
            get_line_width=3,
            line_width_min_pixels=3,
            line_width_max_pixels=4,
        ))

    deck = pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(**L.view_state(province_code, zoom=7.4, target_px=target_px)),
        tooltip={
            "html": "<b>{fullName}</b><br/>{type} · area {value} km²"
                    "<br/><i>click to inspect</i>",
            "style": TOOLTIP_STYLE,
        },
        map_style="light",
    )
    return deck, codes


# --- click resolution ---------------------------------------------------------------------
def clicked_code(state, codes: list[str]) -> str | None:
    """Turn a ``PydeckState`` selection into an administrative code.

    ``objects`` is tried first because deck.gl hands back the feature
    properties directly - that is order-independent. ``indices`` is the
    fallback and is resolved against the feature-order ``codes`` list.
    """
    if state is None:
        return None
    try:
        selection = state["selection"]
    except Exception:  # noqa: BLE001 - plain dict, attribute proxy or empty
        return None

    objects = selection.get("objects") or {}
    for objs in objects.values():
        for obj in objs or []:
            if not isinstance(obj, dict):
                continue
            cand = obj.get("code")
            if cand is None and isinstance(obj.get("properties"), dict):
                cand = obj["properties"].get("code")
            if cand is not None:
                c = str(cand)
                return c.zfill(5) if len(c) > 2 else c.zfill(2)

    indices = selection.get("indices") or {}
    for idxs in indices.values():
        for i in idxs or []:
            if 0 <= int(i) < len(codes):
                return codes[int(i)]
    return None
