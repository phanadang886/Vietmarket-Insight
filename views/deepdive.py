"""Below-the-fold analysis: ranking, comparison, PCI profile, ward table,
the full insight layer and the legacy 63 -> 34 mapping.

Everything here is one click away from the map instead of being spread over
five separate pages, so the map stays the primary surface.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from lib import config as C
from lib import deck as D
from lib import loader as L
from lib import mapstate as ms
from lib import ui
from lib.scoring import compute_mai


def render(df: pd.DataFrame, wards: pd.DataFrame, insights: pd.DataFrame, metric_key: str) -> None:
    with st.expander("📊 Ranking, comparison & PCI profile", expanded=False):
        _analysis(df, wards, metric_key)
    with st.expander("💡 All customer insights — layer L9 (needs & wants)", expanded=False):
        _insights(df, insights)
    with st.expander("🔁 Legacy geography 63 → 34", expanded=False):
        _legacy()


# ------------------------------------------------------------------------------------------
def _analysis(df: pd.DataFrame, wards: pd.DataFrame, metric_key: str) -> None:
    t1, t2, t3, t4 = st.tabs(["Ranking", "Compare provinces", "PCI profile", "Wards in selection"])
    meta = C.layer_meta(metric_key)

    with t1:
        c1, c2 = st.columns([1.75, 1])
        with c1:
            tbl = df.copy()
            tbl["_v"] = tbl["code"].map(D.metric_values(df, metric_key))
            tbl = tbl.sort_values("_v", ascending=False)
            view = pd.DataFrame({
                "Province": tbl["name"],
                meta["short"]: tbl["_v"].map(
                    lambda v: meta["format"].format(v) if pd.notna(v) else "n/a"),
            })
            extras = [
                ("population_2025", "Population", "{:,.0f}"),
                ("income_musd_per_month", "Income", "{:,.2f}"),
                ("grdp_growth_2025_pct", "Growth %", "{:,.2f}"),
                ("ebi_2025_score", "EBI", "{:,.1f}"),
                ("env_index_0_10", "PCI", "{:,.2f}"),
            ]
            for col, label, spec in extras:
                if col == metric_key or label in view.columns:
                    continue
                if col == "population_2025":
                    view[label] = tbl[col].map(
                        lambda v: f"{v / 1e6:,.1f} M" if pd.notna(v) else "n/a")
                else:
                    view[label] = tbl[col].map(lambda v, s=spec: s.format(v))
            st.dataframe(view, hide_index=True, width="stretch", height=400)
        with c2:
            vals = D.metric_values(df, metric_key)
            top12 = (df.assign(_v=df["code"].map(vals)).nlargest(12, "_v")[["name", "_v"]]
                     .rename(columns={"_v": meta["label"]}).iloc[::-1])
            fig = px.bar(
                top12, x=meta["label"], y="name", orientation="h",
                color_discrete_sequence=["#1B7FA8"],
            )
            fig.update_layout(height=400, margin=dict(l=4, r=4, t=6, b=4),
                              xaxis_title=None, yaxis_title=None)
            hi = float(top12[meta["label"]].max())
            fig.update_xaxes(range=[0, hi * 1.08] if hi > 0 else None)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with t2:
        picked = st.multiselect(
            "Provinces to compare",
            df["name"].tolist(),
            default=["TP. Hồ Chí Minh", "Hà Nội", "Đà Nẵng", "Hải Phòng"],
            max_selections=4, key="vm_cmp",
        )
        if not picked:
            st.info("Pick at least one province.")
        else:
            scored = compute_mai(df, C.MAI_PRESETS["F&B / Coffee chain"])
            radar_metrics = [f"mai_{k}" for k in C.MAI_PILLARS]
            labels = [m["label"] for m in C.MAI_PILLARS.values()]
            sub = scored[scored["name"].isin(picked)]
            c1, c2 = st.columns([1, 1])
            with c1:
                fig = go.Figure()
                for _, r in sub.iterrows():
                    fig.add_trace(go.Scatterpolar(
                        r=[r[m] for m in radar_metrics], theta=labels,
                        fill="toself", name=r["name"],
                    ))
                fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                                  height=420, margin=dict(l=10, r=10, t=20, b=10))
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            with c2:
                comp = sub[["name", "population_2025", "income_musd_per_month",
                            "grdp_growth_2025_pct", "ebi_2025_score", "env_index_0_10",
                            "logistics_score_0_10", "mai"]].copy()
                comp = comp.rename(columns={"mai": "MAI (F&B)"})
                for col in comp.columns[1:]:
                    comp[col] = comp[col].astype(float).round(2)
                st.dataframe(comp.set_index("name").T, width="stretch", height=420)

    with t3:
        cstp = [f"pci_cstp0{i}" for i in range(1, 10)]
        names = {
            "pci_cstp01": "Market entry", "pci_cstp02": "Resource access",
            "pci_cstp03": "Transparency", "pci_cstp04": "Admin compliance cost",
            "pci_cstp05": "Informal cost", "pci_cstp06": "Fair competition",
            "pci_cstp07": "Business support", "pci_cstp08": "Legal framework",
            "pci_cstp09": "Pro-active government",
        }
        code = ms.province_code()
        sel = df[df["code"] == code].iloc[0] if code else df[df["name"] == "Hà Nội"].iloc[0]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=[sel[c] for c in cstp], theta=[names[c] for c in cstp],
            fill="toself", name=sel["name"], line_color="#F16D4A",
        ))
        fig.add_trace(go.Scatterpolar(
            r=[df[c].median() for c in cstp], theta=[names[c] for c in cstp],
            fill="toself", name="National median", line_color="#98A2B3",
        ))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                          height=430, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption(
            f"Source: VCCI PCI 2025 · governance group **{sel['pci_governance_group']}** · "
            f"{sel['pci_vs_national_median']:+.2f} pts vs the national median · "
            f"{sel['pci_vs_region_median']:+.2f} pts vs the regional median."
        )

    with t4:
        code = ms.province_code()
        if not code:
            st.info("Select a province on the map first.")
        else:
            sub = wards[wards["province_code"] == code]
            st.markdown(f"**{len(sub)} administrative units**")
            st.dataframe(
                sub[["code", "fullName", "nameEn", "type", "areaKm2", "postalCode"]]
                .sort_values("areaKm2", ascending=False),
                hide_index=True, width="stretch", height=430,
            )
            st.download_button(
                f"⬇️ Download the {len(sub)} units (CSV)",
                sub.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"wards_{code}.csv", mime="text/csv",
            )


# ------------------------------------------------------------------------------------------
def _insights(df: pd.DataFrame, insights: pd.DataFrame) -> None:
    st.caption(
        "Layer L9 — the part official statistics cannot give: what customers want, where, and "
        "how confident we are. Every record carries a source and a confidence grade."
    )
    c1, c2, c3, c4 = st.columns([1.6, 1, 1, 1])
    with c1:
        keyword = st.text_input("Keyword", placeholder="coffee, price, tet, delivery...",
                                key="vm_ins_kw")
    with c2:
        scope = st.selectbox("Scope", ["All", "National", "Region", "Province"], key="vm_ins_scope")
    with c3:
        category = st.selectbox("Category", ["All"] + sorted(insights["category"].unique()),
                                key="vm_ins_cat")
    with c4:
        conf = st.selectbox("Confidence", ["All", "High", "Medium", "Low"], key="vm_ins_conf")

    f = insights.copy()
    if keyword:
        f = f[f["_norm"].str.contains(L._norm(keyword), na=False, regex=False)]
    if scope != "All":
        f = f[f["scope"].str.lower() == scope.lower()]
    if category != "All":
        f = f[f["category"] == category]
    if conf != "All":
        f = f[f["confidence"] == conf]

    st.markdown(f"**{len(f)} of {len(insights)} insights**")
    left, right = st.columns([1.7, 1])
    with left:
        for _, r in f.head(12).iterrows():
            ui.insight_card(r)
    with right:
        counts = (insights.groupby("category").size().reset_index(name="count")
                  .sort_values("count", ascending=False))
        fig = px.bar(counts, x="count", y="category", orientation="h", height=280,
                     labels={"count": "insights", "category": ""},
                     color_discrete_sequence=["#1B7FA8"])
        fig.update_layout(margin=dict(l=4, r=4, t=6, b=4))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        fig2 = px.pie(insights, names="confidence", hole=0.55, height=240,
                      color_discrete_map={"High": "#2FB0A8", "Medium": "#F5A623", "Low": "#D64545"})
        fig2.update_layout(margin=dict(l=4, r=4, t=6, b=4))
        st.plotly_chart(fig2, width="stretch", config={"displayModeBar": False})

    st.download_button(
        "⬇️ Download the full insights layer (CSV)",
        insights.drop(columns=["_norm"]).to_csv(index=False).encode("utf-8-sig"),
        file_name="insights_fnb.csv", mime="text/csv",
    )
    st.caption(
        "Records graded *Medium* or *Low* are analyst judgements and must be validated by "
        "primary research before being used in a business case."
    )


# ------------------------------------------------------------------------------------------
def _legacy() -> None:
    mapping = L.load_mapping()
    st.markdown(
        "Since 01/07/2025 Vietnam runs **34 province-level units** and **3,321 communes / "
        "wards / special zones**; the district tier was abolished. Historical customer, "
        "distribution and market data keyed to the 63 old provinces needs this table to stay "
        "usable."
    )
    c1, c2 = st.columns([1.3, 1])
    with c1:
        st.dataframe(
            mapping[["old_province", "new_province", "new_province_code", "relation"]].rename(
                columns={"old_province": "Old province (pre-2025)",
                         "new_province": "New province (from 01/07/2025)",
                         "new_province_code": "New code", "relation": "Relation"}),
            hide_index=True, width="stretch", height=430,
        )
    with c2:
        st.markdown("**How the mapping was built**")
        st.markdown(
            """
- Source of truth: **Nghị quyết 202/2025/QH15** (12/06/2025) and the 34 commune-level
  resolutions signed on 16/06/2025.
- 11 units were unchanged; 23 were formed by merging 52 former provinces.
- The English legacy names come from **VECOM EBI 2025**, which was compiled on the
  pre-2025 geography — which is why this table is needed at all.
            """
        )
        st.download_button(
            "⬇️ Download mapping (CSV)",
            mapping.to_csv(index=False).encode("utf-8-sig"),
            file_name="mapping_63_to_34.csv", mime="text/csv",
        )
