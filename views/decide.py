"""Panel B - 'Decide': Market Attractiveness Index, market sizing and the Brief.

This is the decision-support block of the framework, rendered next to the map so
the ranking and the geography are always visible at the same time.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import config as C
from lib import loader as L
from lib import mapstate as ms
from lib import ui
from lib.brief import build_brief
from lib.scoring import compute_mai, fmt_vnd, tam_sam_som


def render(df: pd.DataFrame, insights: pd.DataFrame) -> None:
    mode = st.segmented_control(
        "Decision mode",
        ["Index", "Sizing", "Export"],
        default="Index",
        key="vm_decide_mode",
        label_visibility="collapsed",
    ) or "Index"

    if mode == "Index":
        _index(df)
    elif mode == "Sizing":
        _sizing(df)
    else:
        _export(df, insights)


# ------------------------------------------------------------------------------------------
def _index(df: pd.DataFrame) -> None:
    ui.panel_head("Market Attractiveness Index")
    preset_name = st.selectbox(
        "Industry lens", list(C.MAI_PRESETS.keys()), key="vm_mai_preset",
        label_visibility="collapsed",
        help="Weights of the six pillars. Pick the lens that matches the entrant's business model.",
    )
    scored = compute_mai(df, C.MAI_PRESETS[preset_name])

    code = ms.province_code()
    if code:
        row = scored.loc[scored["code"] == code].iloc[0]
        c1, c2 = st.columns([1, 1])
        c1.metric("Score (0-100)", f"{row['mai']:,.1f}")
        c2.metric("Rank", f"{int(row['mai_rank'])} / 34")
        subject = row
        title = f"Pillars — {row['name']}"
    else:
        subject = scored.iloc[0]
        st.metric("Leader nationwide", f"{subject['name']}", f"{subject['mai']:,.1f} / 100")
        title = "Pillars — national leader"

    pillars = {k: v for k, v in C.MAI_PILLARS.items()}
    names = [m["label"] for m in pillars.values()]
    values = [float(subject[f"mai_{k}"]) for k in pillars]
    median = [float(scored[f"mai_{k}"].median()) for k in pillars]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=values, y=names, orientation="h", name=str(subject["name"]),
                         marker_color="#F16D4A"))
    fig.add_trace(go.Bar(x=median, y=names, orientation="h", name="national median",
                         marker_color="#D0D5DD"))
    fig.update_layout(
        barmode="group", height=250, margin=dict(l=4, r=4, t=24, b=4),
        legend=dict(orientation="h", y=-0.28, font=dict(size=10)),
        xaxis=dict(range=[0, 100], title=None, tickfont=dict(size=10)),
        yaxis=dict(tickfont=dict(size=10), title=None),
        title=dict(text=title, font=dict(size=11), x=0, xanchor="left", y=0.98, yanchor="top"),
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    st.markdown("**Top 5 under this lens**")
    top5 = scored.head(5)[["mai_rank", "name", "mai"]].rename(
        columns={"mai_rank": "#", "name": "Province", "mai": "MAI"})
    top5["MAI"] = top5["MAI"].map("{:,.1f}".format)
    st.dataframe(top5, hide_index=True, width="stretch", height=205)
    ui.hint("The index is auditable: every pillar is a published statistic and every weight "
            "is visible. Switch the map colour to *Market Attractiveness* to see it spatially.")


def _sizing(df: pd.DataFrame) -> None:
    ui.panel_head("TAM – SAM – SOM")
    code = ms.province_code()
    default = df.index[df["name"] == "Đà Nẵng"][0] if code is None else df.index[df["code"] == code][0]
    prov = st.selectbox("Province", df["name"].tolist(), index=int(default), key="vm_size_prov",
                        label_visibility="collapsed")
    row = df[df["name"] == prov].iloc[0]
    st.caption(f"{row['population_2025']:,.0f} people · {row['income_musd_per_month']:,.2f} m VND/month")

    with st.expander("Assumptions", expanded=False):
        age = st.slider("Target age band share", 0.05, 0.60, 0.25, 0.01)
        urban = st.slider("Urban share", 0.20, 1.00, 0.60, 0.05)
        reach = st.slider("Reachable by format", 0.05, 1.00, 0.35, 0.05)
        freq = st.slider("Purchases / person / week", 0.5, 7.0, 2.0, 0.5)
        ticket = st.number_input("Average ticket (VND)", 0, 200_000, 45_000, 5_000)
        weeks = st.slider("Trading weeks / year", 40, 52, 50, 1)

    res = tam_sam_som(
        population=int(row["population_2025"]),
        target_age_share=age,
        urban_share=urban,
        chain_reachable_share=reach,
        consumption_frequency_per_week=freq,
        avg_ticket_vnd=float(ticket),
        operating_weeks=weeks,
    )
    ui.mini_kpis([
        ("TAM", f"{res['tam_people']/1e6:,.2f} M", "people in the age band"),
        ("SAM", f"{res['sam_people']/1e6:,.2f} M", "urban × reachable"),
        ("SOM visits / year", f"{res['som_people_per_year']/1e6:,.2f} M", "one year of demand"),
        ("SOM revenue / year", fmt_vnd(res["som_revenue_vnd_year"]),
         f"≈ {res['som_revenue_usd_year']/1e6:,.1f} m USD"),
    ])
    st.caption(
        "A ceiling for one brand, not a forecast: add the competitive set, the site plan and "
        "the ramp-up curve before this goes into a board paper. Defaults are assumptions, "
        "not research findings."
    )


def _export(df: pd.DataFrame, insights: pd.DataFrame) -> None:
    ui.panel_head("Market Brief")
    code = ms.province_code()
    default = df.index[df["name"] == "Đà Nẵng"][0] if code is None else df.index[df["code"] == code][0]
    prov = st.selectbox("Province", df["name"].tolist(), index=int(default), key="vm_brief_prov",
                        label_visibility="collapsed")
    row = df[df["name"] == prov].iloc[0]
    brief = build_brief(row, df, insights, L.load_version())

    st.caption(
        "One-page brief for the selected province: identification, market snapshot, access, "
        "customer read, legacy-geography note and sources."
    )
    with st.expander("Preview", expanded=False):
        st.markdown(brief)

    st.download_button(
        "⬇️ Download Market Brief (.md)",
        brief.encode("utf-8"),
        file_name=f"market_brief_{row['code']}_{row['name_en'].replace(' ', '_')}.md",
        mime="text/markdown",
        width="stretch",
    )
    st.download_button(
        "⬇️ Download province table (.csv)",
        df.to_csv(index=False).encode("utf-8-sig"),
        file_name="provinces_34.csv",
        mime="text/csv",
        width="stretch",
    )
