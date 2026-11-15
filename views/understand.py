"""Panel A - 'Understand the market': who lives here and what they want.

Rendered inside the right-hand panel of the single-screen explorer, so it must
stay short: a header, a handful of KPIs, the qualitative read, and the
data-layer availability matrix (requirement #2).
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from lib import config as C
from lib import deck as D
from lib import loader as L
from lib import mapstate as ms
from lib import ui


def render(df: pd.DataFrame, wards: pd.DataFrame, insights: pd.DataFrame, metric_key: str) -> None:
    level = ms.level()
    if level == ms.WARD:
        _ward(df, wards)
    elif level == ms.PROVINCE:
        _province(df, wards, insights, metric_key)
    else:
        _country(df, wards, metric_key)

    st.markdown("---")
    ui.panel_head("Data layers at each level")
    ui.layer_matrix(level)


# ------------------------------------------------------------------------------------------
def _country(df: pd.DataFrame, wards: pd.DataFrame, metric_key: str) -> None:
    ui.panel_head("Country profile")
    st.markdown("### Việt Nam")
    st.caption("34 province-level units · 3,321 wards / communes · two-tier since 01/07/2025")

    grdp_usd_bn = df["grdp_2024_billion_vnd"].sum() * 1e9 / 25_000 / 1e9
    ui.mini_kpis([
        ("Population", f"{df['population_2025'].sum()/1e6:,.2f} M", "sum of the 34 units, 2025"),
        ("GRDP 2024", f"{grdp_usd_bn:,.0f} bn USD", "current prices"),
        ("Administrative units", f"{len(wards):,}", "wards / communes / special zones"),
        ("E-commerce", "~32 bn USD", "B2C retail, +27% YoY (VECOM EBI 2025)"),
    ])

    meta = C.layer_meta(metric_key)
    st.markdown(f"**Top 5 — {meta['label']}**")
    top = D.top_by_metric(df, metric_key, 5)
    st.dataframe(top, hide_index=True, width="stretch", height=210)
    ui.hint("👆 Click any province on the map to open its wards and communes.")


def _province(
    df: pd.DataFrame,
    wards: pd.DataFrame,
    insights: pd.DataFrame,
    metric_key: str,
) -> None:
    code = ms.province_code()
    row = df[df["code"] == code]
    if not len(row):
        st.warning("Province not found.")
        return
    row = row.iloc[0]

    ui.panel_head("Province profile")
    st.markdown(f"### {row['name']}")
    st.caption(f"{row['name_en']} · {row['full_name']}")
    st.caption(f"{row['region']} · administrative centre **{row['capital']}**")
    if isinstance(row["merged_from"], str) and row["merged_from"]:
        st.caption(f"Formed in 2025 by merging: {row['merged_from']}")

    ui.mini_kpis([
        ("Population", f"{row['population_2025']/1e6:,.2f} M", "2025, dossier basis"),
        ("Density", f"{row['population_density_per_km2']:,.0f} /km²", f"{int(row['ward_count'])} wards"),
        ("GRDP 2024", f"{row['grdp_2024_billion_vnd']/25_000:,.1f} bn USD", f"{row['grdp_growth_2025_pct']:,.2f}% growth 2025"),
        ("Income / month", f"{row['income_musd_per_month']:,.2f} m VND",
         "official GSO 2025" if not row["income_is_estimate"] else "estimate — see data panel"),
        ("E-commerce (EBI)", f"{row['ebi_2025_score']:,.1f}", "VECOM 2025"),
        ("Logistics", f"{row['logistics_score_0_10']:,.1f} / 10", "ports, airports, clusters"),
    ])

    meta = C.layer_meta(metric_key)
    nat = df[metric_key].median() if metric_key in df.columns else None
    if nat and pd.notna(nat) and nat:
        pct = row[metric_key] / nat * 100 if metric_key in df.columns else 0
        st.progress(min(1.0, pct / 300))
        st.caption(
            f"{meta['label']}: **{meta['format'].format(row[metric_key])} {meta['unit']}** — "
            f"{pct/100:.2f}× the national median."
        )

    if isinstance(row["logistics_note"], str) and row["logistics_note"]:
        st.caption(f"**Access:** {row['logistics_note']}")

    st.markdown("**What customers here want**")
    scoped = insights[insights["scope_code"].isin([code, "VN"])]
    if not len(scoped):
        st.caption("No insight record is scoped to this province yet — see the national layer.")
    for _, r in scoped.head(2).iterrows():
        with st.container(border=True):
            st.markdown(f"**{r['insight']}**")
            st.caption(f"→ {r['implication']}")
            st.caption(f"{r['category']} · {r['source']} ({r['source_year']}) · confidence: {r['confidence']}")

    if isinstance(row["fnb_context"], str) and row["fnb_context"]:
        st.caption(f"**F&B read:** {row['fnb_context']}")

    ui.hint("👆 Click a ward / commune on the map to inspect it.")


def _ward(df: pd.DataFrame, wards: pd.DataFrame) -> None:
    code = ms.ward_code()
    w = wards[wards["code"] == code]
    if not len(w):
        st.warning("Ward not found.")
        return
    w = w.iloc[0]
    parent = df[df["code"] == w["province_code"]]
    parent = parent.iloc[0] if len(parent) else None

    ui.panel_head("Ward / commune profile")
    st.markdown(f"### {w['fullName']}")
    st.caption(f"{w['nameEn']} · {w['type']}"
               + (f" · {parent['name']}" if parent is not None else ""))

    type_hint = {
        "Phường": "urban ward",
        "Xã": "rural commune",
        "Đặc khu": "island / special zone",
    }.get(str(w["type"]), "commune-level unit")

    ui.mini_kpis([
        ("Administrative type", str(w["type"]), type_hint),
        ("Area", f"{float(w['areaKm2']):,.1f} km²", "natural area"),
        ("Postal code", str(w["postalCode"]), "VN post code"),
        ("Ward code", str(w["code"]), "official 5-digit code"),
    ])

    if parent is not None:
        st.markdown(f"**Context — {parent['name']}**")
        ui.mini_kpis([
            ("Province population", f"{parent['population_2025']/1e6:,.2f} M", "2025"),
            ("Income / month", f"{parent['income_musd_per_month']:,.2f} m VND", parent["region"]),
            ("E-commerce (EBI)", f"{parent['ebi_2025_score']:,.1f}", "VECOM 2025"),
            ("Province GRDP growth", f"{parent['grdp_growth_2025_pct']:,.2f} %", "2025"),
        ])

    st.info(
        "Ward-level population is not published on a comparable basis for all 3,321 units, "
        "so this level carries boundary, type, area and postal code only. Quantitative "
        "layers stay at province level — the limitation is documented in the report.",
        icon="⚠️",
    )

    st.markdown("**Largest commune-level areas in the same province**")
    sib = wards[wards["province_code"] == w["province_code"]]
    st.dataframe(
        sib.nlargest(5, "areaKm2")[["fullName", "type", "areaKm2"]].rename(
            columns={"fullName": "Ward / commune", "type": "Type", "areaKm2": "Area (km²)"}),
        hide_index=True, width="stretch", height=215,
    )
