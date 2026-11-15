"""Session-state machine for the single-screen map explorer.

There is no page routing any more: the whole application is one script and the
map is the navigation. Everything the user picks (country / province / ward /
colour metric) lives in ``st.session_state`` under a small, explicit set of keys
so that deep links and programmatic jumps stay deterministic.
"""
from __future__ import annotations

import streamlit as st

COUNTRY = "country"
PROVINCE = "province"
WARD = "ward"

LEVEL_ORDER = {COUNTRY: 0, PROVINCE: 1, WARD: 2}

_K_LEVEL = "vm_level"
_K_PROV = "vm_province"
_K_WARD = "vm_ward"
_K_METRIC = "vm_metric"
_K_LINK = "vm_link_applied"


# --- lifecycle ---------------------------------------------------------------------------
def init(default_metric: str) -> None:
    """Create the state keys once, before any widget is instantiated."""
    ss = st.session_state
    if _K_LEVEL not in ss:
        ss[_K_LEVEL] = COUNTRY
    if _K_PROV not in ss:
        ss[_K_PROV] = None
    if _K_WARD not in ss:
        ss[_K_WARD] = None
    if _K_METRIC not in ss:
        ss[_K_METRIC] = default_metric
    if _K_LINK not in ss:
        ss[_K_LINK] = False


def consume_query(df, wards, metric_keys: list[str]) -> None:
    """Apply ``?province=&ward=&metric=`` exactly once, then never again.

    Accepts either an official code (``48``) or a name in any accent/case
    variation (``Đà Nẵng``, ``da nang``) so old links keep working.
    """
    ss = st.session_state
    if ss.get(_K_LINK):
        return
    ss[_K_LINK] = True

    from . import loader as L  # local import keeps this module import-light

    qp = st.query_params

    metric = (qp.get("metric") or "").strip()
    if metric in metric_keys:
        ss[_K_METRIC] = metric

    panel = (qp.get("panel") or "").strip().lower()
    if panel in {"understand", "decide"}:
        ss["vm_panel_mode"] = "🏙️ Understand" if panel == "understand" else "🎯 Decide"

    mode = (qp.get("mode") or "").strip().lower()
    if mode in {"index", "sizing", "export"}:
        ss["vm_decide_mode"] = mode.capitalize()

    prov_raw = (qp.get("province") or "").strip()
    if prov_raw:
        code = _resolve_province(df, prov_raw)
        if code:
            ss[_K_PROV] = code
            ss[_K_LEVEL] = PROVINCE

    ward_raw = (qp.get("ward") or "").strip()
    if ward_raw and ss.get(_K_PROV):
        w = wards[wards["province_code"] == ss[_K_PROV]]
        code = None
        if ward_raw in set(w["code"]):
            code = ward_raw
        else:
            hit = w[w["_norm"].str.contains(L._norm(ward_raw), na=False, regex=False)]
            if len(hit):
                code = str(hit.iloc[0]["code"])
        if code:
            ss[_K_WARD] = code
            ss[_K_LEVEL] = WARD


def _resolve_province(df, raw: str) -> str | None:
    from . import loader as L

    if raw in set(df["code"]):
        return raw
    hit = df[
        (df["name"] == raw)
        | (df["_norm_name"] == L._norm(raw))
        | (df["_norm_en"] == L._norm(raw))
    ]
    if len(hit):
        return str(hit.iloc[0]["code"])
    hit = df[df["search_key"].str.contains(L._norm(raw), na=False, regex=False)]
    if len(hit):
        return str(hit.iloc[0]["code"])
    return None


# --- readers ------------------------------------------------------------------------------
def level() -> str:
    return st.session_state.get(_K_LEVEL, COUNTRY)


def province_code() -> str | None:
    if level() == COUNTRY:
        return None
    return st.session_state.get(_K_PROV)


def ward_code() -> str | None:
    if level() != WARD:
        return None
    return st.session_state.get(_K_WARD)


def metric() -> str:
    return st.session_state.get(_K_METRIC)


# --- writers ------------------------------------------------------------------------------
def set_metric(key: str) -> None:
    st.session_state[_K_METRIC] = key


def select_province(code: str) -> None:
    st.session_state[_K_PROV] = code
    st.session_state[_K_WARD] = None
    st.session_state[_K_LEVEL] = PROVINCE


def select_ward(code: str) -> None:
    st.session_state[_K_WARD] = code
    st.session_state[_K_LEVEL] = WARD


def back_to(target: str) -> None:
    """Lùi về một cấp: country (xoá hết) hoặc province (giữ tỉnh, bỏ phường)."""
    if target == COUNTRY:
        st.session_state[_K_PROV] = None
        st.session_state[_K_WARD] = None
        st.session_state[_K_LEVEL] = COUNTRY
    elif target == PROVINCE:
        st.session_state[_K_WARD] = None
        st.session_state[_K_LEVEL] = PROVINCE


def reset() -> None:
    back_to(COUNTRY)


# --- derived ------------------------------------------------------------------------------
def breadcrumb(df, wards) -> list[tuple[str, str, str]]:
    """Return ``[(label, target_level, icon)]`` from country down to the cursor."""
    items: list[tuple[str, str, str]] = [("Việt Nam", COUNTRY, "🇻🇳")]
    pcode = province_code()
    if pcode:
        row = df[df["code"] == pcode]
        if len(row):
            items.append((str(row.iloc[0]["name"]), PROVINCE, "🏙️"))
    wcode = ward_code()
    if wcode:
        row = wards[wards["code"] == wcode]
        label = str(row.iloc[0]["fullName"]) if len(row) else wcode
        items.append((label, WARD, "📍"))
    return items


def deep_link(df) -> str:
    """Relative URL that reproduces the current view (used by the Copy-link box)."""
    parts: list[str] = []
    pcode = province_code()
    if pcode:
        parts.append(f"province={pcode}")
    wcode = ward_code()
    if wcode:
        parts.append(f"ward={wcode}")
    parts.append(f"metric={metric()}")
    panel = st.session_state.get("vm_panel_mode") or ""
    if panel:
        parts.append("panel=" + ("decide" if panel.startswith("🎯") else "understand"))
    mode = st.session_state.get("vm_decide_mode")
    if mode:
        parts.append(f"mode={str(mode).lower()}")
    return "/?" + "&".join(parts)
