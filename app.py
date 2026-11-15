"""VietMarket Insight — one screen, one map.

The whole application is a digital-map explorer:

    country  ──click a province──▶  province  ──click a ward──▶  ward

Everything the three blocks of the framework ask for sits on this screen:
visualisation (the map), search (the jump box), decision support (the right-hand
panel + the Market Brief), and marketing-information management (the data panel
below the map).
"""
from __future__ import annotations

import math

import pandas as pd
import streamlit as st

from lib import config as C
from lib import deck as D
from lib import loader as L
from lib import mapstate as ms
from lib import ui
from lib.brief import build_brief
from views import datamgr, decide, deepdive, guide, understand

MAP_HEIGHT = 720
# The country camera is height-limited; keep the 34 provinces filling the canvas
# when the map is made taller than the 620 px it was tuned for.
COUNTRY_ZOOM = 4.6 + math.log2(MAP_HEIGHT / 620) + 0.04

st.set_page_config(
    page_title=C.APP_NAME,
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed",
)
ui.inject_css()

METRIC_KEYS = C.layer_keys()
METRIC_LABELS = [C.layer_meta(k)["short"] for k in METRIC_KEYS]

df = L.load_provinces()
wards = L.load_wards()
insights = L.load_insights()
geo = L.load_province_geojson()

ms.init(METRIC_KEYS[0])
ms.consume_query(df, wards, METRIC_KEYS)

# ------------------------------------------------------------------------------------------
# Jump box: one accent-tolerant index over 34 provinces, 3,321 wards and 63 legacy names.
# ------------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _search_index() -> tuple[list[str], list[str], list[tuple[str, str, str]]]:
    """(labels, normalised labels, (kind, code, province_code) per label)."""
    labels: list[str] = []
    meta: dict[str, tuple[str, str, str]] = {}

    def add(label: str, kind: str, code: str, pcode: str) -> None:
        if label in meta:
            return
        labels.append(label)
        meta[label] = (kind, code, pcode)

    for _, p in df.iterrows():
        add(f"🏙️  {p['name']}  ·  province", "province", p["code"], "")
    for _, w in wards.iterrows():
        add(f"📍  {w['fullName']}  ·  {w['province_name']}", "ward", w["code"], w["province_code"])
    for _, m in L.load_mapping().iterrows():
        if m["relation"] != "unchanged":
            add(f"🔁  {m['old_province']}  ·  now in {m['new_province']}",
                "province", m["new_province_code"], "")
    return labels, [L._norm(lab) for lab in labels], [meta[lab] for lab in labels]


# ------------------------------------------------------------------------------------------
# Top bar
# ------------------------------------------------------------------------------------------
top = st.columns([0.9, 1.25, 0.5, 0.4], vertical_alignment="bottom")

with top[0]:
    st.markdown(f"#### 🗺️ {C.APP_NAME}")

with top[1]:
    target = ui.breadcrumb(ms.breadcrumb(df, wards))
    if target:
        ms.back_to(target)
        st.rerun()

with top[2]:
    # Width of the map column. Layout is decided below, so the new value is used
    # on the rerun the drag triggers.
    map_w = st.slider(
        "Map width",
        min_value=45,
        max_value=100,
        value=68,
        step=1,
        format="%d%%",
        key="vm_map_w",
        help="Drag to give the map more or less room. The panel on the right takes "
             "the rest. At 100 % the map is full-width and the panel is hidden.",
    )

with top[3]:
    with st.container(horizontal=True, gap="small", vertical_alignment="center"):
        guide.button()
        with st.popover("ℹ️", help="How this screen maps to the framework"):
            st.markdown(
                """
**① Understand the marketplace & customer needs / wants**
The map, the drill-down and the *Understand* panel (profile + what customers want).

**② Research customers & the marketplace**
The jump box, the *Decide* panel (Market Attractiveness Index, TAM–SAM–SOM) and the
analysis section under the map.

**③ Manage marketing information & customer data**
The *Data & method* section: catalog, versions, import validation, response store.

**Drill-down:** click a province → its wards appear → click a ward.
Use the breadcrumb (top-left) to go back up.

**New here?** The **📖 Guide** button next to this one explains the screen step by step,
in English and in Tiếng Việt (`docs/USER_GUIDE.md`).
                """
            )
            st.markdown(f"Dataset v{L.load_version().get('dataset_version', '?')} · "
                        f"data as of {C.DATA_AS_OF}")
            st.code(ms.deep_link(df), language="text")

st.markdown("---")

# ------------------------------------------------------------------------------------------
# Left: search + map.   Right: the context panel (hidden at 100 % map width).
# ------------------------------------------------------------------------------------------
if map_w >= 100:
    cols = {"map": st.container()}
else:
    _left, _right = st.columns([map_w, 100 - map_w], gap="large")
    cols = {"map": _left, "panel": _right}

with cols["map"]:
    query = st.text_input(
        "Jump to a place",
        key="vm_jump_q",
        label_visibility="collapsed",
        placeholder="🔎  Search a province, ward or commune — accents optional (e.g. da nang)",
    )

    labels, normed, targets = _search_index()
    if query.strip():
        needle = L._norm(query)
        hits = [i for i, nrm in enumerate(normed) if needle in nrm]
        if hits:
            pick_key = f"vm_pick_{needle}"

            def _go(k: str = pick_key) -> None:
                idx = st.session_state.get(k)
                if idx is None:
                    return
                kind, code, pcode = targets[idx]
                if kind == "province":
                    ms.select_province(code)
                else:
                    ms.select_province(pcode)
                    ms.select_ward(code)
                st.session_state[k] = None
                st.session_state["vm_jump_q"] = ""

            shown = hits[:12]
            tail = "" if len(hits) <= 12 else f" · showing 12 of {len(hits)}, keep typing to narrow"
            st.selectbox(
                "Matches",
                shown,
                index=None,
                key=pick_key,
                on_change=_go,
                format_func=lambda i: labels[i],
                label_visibility="collapsed",
                placeholder=f"{len(shown)} matches — pick one to open it{tail}",
            )
        else:
            st.caption("No place matches that — try fewer characters, or the name without accents.")

    level = ms.level()
    pcode = ms.province_code()
    wcode = ms.ward_code()

    picked = st.pills(
        "Colour the map by",
        METRIC_LABELS,
        default=C.layer_meta(ms.metric())["short"],
        key="vm_metric_pills",
        label_visibility="collapsed",
        disabled=(level != ms.COUNTRY),
        wrap=True,
        help="Switch the thematic layer. The ward map is always coloured by area, "
             "because no comparable ward-level indicator is published.",
    )
    metric_key = METRIC_KEYS[METRIC_LABELS.index(picked)] if picked else ms.metric()
    ms.set_metric(metric_key)
    meta = C.layer_meta(metric_key)

    if level == ms.WARD or (level == ms.PROVINCE and pcode):
        deck_obj, codes = D.build_ward_map(pcode, wards, wcode, target_px=MAP_HEIGHT * 0.9)
        vmin = float(wards.loc[wards["province_code"] == pcode, "areaKm2"].min())
        vmax = float(wards.loc[wards["province_code"] == pcode, "areaKm2"].max())
        legend_left, legend_unit, legend_right = f"{vmin:,.0f}", "area (km²)", f"{vmax:,.0f}"
    else:
        deck_obj, codes = D.build_country_map(df, geo, metric_key, pcode,
                                              zoom=COUNTRY_ZOOM)
        _vals = list(D.metric_values(df, metric_key).values())
        vmin, vmax = float(min(_vals)), float(max(_vals))
        legend_left, legend_unit, legend_right = (
            meta["format"].format(vmin), meta["unit"], meta["format"].format(vmax))

    state = st.pydeck_chart(
        deck_obj,
        height=MAP_HEIGHT,
        width="stretch",
        on_select="rerun",
        selection_mode="single-object",
        key=f"vmdeck_{level}_{pcode or 'vn'}_{metric_key}",
    )

    st.markdown(
        "<div style='height:9px;border-radius:6px;background:linear-gradient(90deg,"
        "rgb(33,102,172),rgb(67,147,195),rgb(146,197,222),rgb(254,224,139),rgb(244,109,67));'></div>"
        f"<div style='display:flex;justify-content:space-between;font-size:.76rem;color:#667085'>"
        f"<span>{legend_left}</span><span>{legend_unit}</span><span>{legend_right}</span></div>",
        unsafe_allow_html=True,
    )

    if level == ms.WARD:
        ui.hint("Ward level is coloured by area — no comparable ward-level population is "
                "published. The dark polygon is the selected ward; click another ward, or a "
                "breadcrumb above to go back up.")
    elif level == ms.PROVINCE:
        name = df.loc[df["code"] == pcode, "name"].iloc[0]
        count = len(wards[wards["province_code"] == pcode])
        ui.hint(f"{name} — {count} wards / communes, coloured by natural area "
                "(no ward-level indicator is published). Click one to inspect it.")
    else:
        ui.hint("Click any province to open its wards · hover for the value · "
                "or use the search box above.")

    if map_w >= 100:
        ui.hint("The side panel is hidden at 100 % map width — set <b>Map width</b> "
                "below 100 % to bring it back.")

    # ---- click handling -------------------------------------------------------------
    hit = D.clicked_code(state, codes)
    if hit:
        if level == ms.COUNTRY and len(hit) == 2 and hit != pcode:
            ms.select_province(hit)
            st.rerun()
        elif level in (ms.PROVINCE, ms.WARD) and len(hit) == 5 and hit != wcode:
            ms.select_ward(hit)
            st.rerun()

if "panel" in cols:
    with cols["panel"]:
        panel = st.segmented_control(
            "Panel",
            ["🏙️ Understand", "🎯 Decide"],
            default="🏙️ Understand",
            key="vm_panel_mode",
            label_visibility="collapsed",
        ) or "🏙️ Understand"

        with st.container(border=True):
            if panel.startswith("🏙️"):
                understand.render(df, wards, insights, metric_key)
            else:
                decide.render(df, insights)

# ------------------------------------------------------------------------------------------
# Below the fold
# ------------------------------------------------------------------------------------------
st.markdown("")
deepdive.render(df, wards, insights, metric_key)
datamgr.render(df)

st.caption(
    f"Dataset v{L.load_version().get('dataset_version', '?')} · data as of {C.DATA_AS_OF} · "
    "all sources are public or open-licensed; derived figures are flagged as *Derived* or "
    "*Estimated* in the data panel. This is an academic prototype — validate every figure "
    "against the original source before committing capital."
)
