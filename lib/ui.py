"""Shared Streamlit UI atoms (cards, framework diagram, badges)."""
from __future__ import annotations

import streamlit as st

CSS = """
<style>
  .vm-kpi {background:#FFFFFF;border:1px solid #E3E8EF;border-radius:12px;padding:14px 16px;
           box-shadow:0 1px 3px rgba(16,24,40,.06);}
  .vm-kpi .lbl{font-size:.76rem;letter-spacing:.04em;text-transform:uppercase;color:#667085;}
  .vm-kpi .val{font-size:1.55rem;font-weight:700;color:#101828;line-height:1.25;}
  .vm-kpi .sub{font-size:.78rem;color:#667085;}
  .vm-block{border-radius:12px;padding:14px 16px;color:#fff;margin-bottom:6px;}
  .vm-block .t{font-weight:700;font-size:1.02rem;}
  .vm-block .s{font-size:.82rem;opacity:.92;}
  .vm-flow{text-align:center;font-size:1.9rem;color:#98A2B3;margin:-2px 0;}
  .vm-tag{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.72rem;
          background:#EEF4FF;color:#3538CD;border:1px solid #D1E0FF;margin:0 4px 4px 0;}
  .vm-tag.warn{background:#FFF6ED;color:#B54708;border-color:#FEDF89;}
  .vm-note{font-size:.82rem;color:#667085;border-left:3px solid #D0D5DD;padding-left:10px;}
  .vm-card{border:1px solid #E3E8EF;border-radius:12px;padding:14px 16px;margin-bottom:10px;
           background:#FCFCFD;}
  .vm-card .h{font-weight:700;color:#101828;margin-bottom:4px;}
  .vm-src{font-size:.74rem;color:#667085;margin-top:8px;}
  .vm-hero{background:linear-gradient(120deg,#0F4C81 0%,#1B7FA8 55%,#2FB0A8 100%);
           color:#fff;border-radius:16px;padding:26px 30px;margin-bottom:18px;}
  .vm-hero h1{margin:0;font-size:2.05rem;font-weight:750;}
  .vm-hero p{margin:.35rem 0 0;opacity:.93;font-size:1.02rem;}

  /* --- single-screen explorer --------------------------------------------------- */
  .block-container{padding-top:3.4rem;padding-bottom:2rem;padding-left:2.2rem;
                   padding-right:2.2rem;max-width:100%;}
  .vm-crumb{font-size:1.02rem;color:#101828;line-height:2.1rem;}
  .vm-crumb.sep{color:#98A2B3;margin:0 2px;}
  .vm-crumb.cur{font-weight:700;}
  .vm-panel-head{font-size:.7rem;letter-spacing:.09em;text-transform:uppercase;
                color:#667085;margin:.2rem 0 .1rem;}
  .vm-mini{background:#F9FAFB;border:1px solid #E3E8EF;border-radius:10px;
           padding:8px 11px;margin-bottom:8px;}
  .vm-mini .l{font-size:.66rem;letter-spacing:.05em;text-transform:uppercase;color:#667085;}
  .vm-mini .v{font-size:1.06rem;font-weight:700;color:#101828;line-height:1.25;}
  .vm-mini .s{font-size:.7rem;color:#667085;}
  .vm-lvl{border:1px solid #E3E8EF;border-radius:12px;padding:10px 12px;margin-bottom:7px;
          background:#FFFFFF;font-size:.82rem;color:#101828;}
  .vm-lvl.on{border-color:#F16D4A;box-shadow:inset 0 0 0 1px #F16D4A;background:#FFF8F5;}
  .vm-lvl .vm-src{font-size:.71rem;color:#667085;margin-top:2px;}
  .vm-hint{font-size:.76rem;color:#667085;margin-top:-6px;}
  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"]{display:none;}
</style>
"""

HERO_BLOCKS = [
    ("① Understand the marketplace & customer needs / wants",
     "Choropleth maps, province profiles, drill-down to ward level", "#0F4C81"),
    ("② Research customers & the marketplace",
     "Search, comparison, Market Attractiveness Index, TAM–SAM–SOM, Market Brief", "#1B7FA8"),
    ("③ Manage marketing information & customer data",
     "Data catalog, versioned pipeline, import validation, customer-response store", "#2FB0A8"),
]


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="vm-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def kpi_row(items: list[tuple[str, str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value, sub) in zip(cols, items):
        with col:
            st.markdown(
                f'<div class="vm-kpi"><div class="lbl">{label}</div>'
                f'<div class="val">{value}</div><div class="sub">{sub}</div></div>',
                unsafe_allow_html=True,
            )


def framework_diagram() -> None:
    st.markdown("### The three questions the system answers")
    for title, sub, color in HERO_BLOCKS:
        st.markdown(
            f'<div class="vm-block" style="background:{color}">'
            f'<div class="t">{title}</div><div class="s">{sub}</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="vm-flow">&#9660;</div>', unsafe_allow_html=True)


def tag(text: str, warn: bool = False) -> None:
    cls = "vm-tag warn" if warn else "vm-tag"
    st.markdown(f'<span class="{cls}">{text}</span>', unsafe_allow_html=True)


def md_table(df, floatfmt: str = "{:,.2f}") -> str:
    """Render a small DataFrame as a GitHub-flavoured markdown table (no extra deps)."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, float):
                cells.append(floatfmt.format(v))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def insight_card(row) -> None:
    st.markdown(
        f'<div class="vm-card"><div class="h">{row["insight"]}</div>'
        f'<div><b>So what:</b> {row["implication"]}</div>'
        f'<div class="vm-src">Scope: {row["scope"]} ({row.get("scope_code", "")}) '
        f'· Category: {row["category"]} · Segment: {row["segment"]} '
        f'· Source: {row["source"]} ({row["source_year"]}) · Confidence: {row["confidence"]}</div></div>',
        unsafe_allow_html=True,
    )


# --- single-screen explorer atoms ---------------------------------------------------------
def breadcrumb(items: list[tuple[str, str, str]]) -> str | None:
    """Render the drill-down trail. Ancestors become buttons; returns a target level."""
    target: str | None = None
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        for i, (label, lvl, icon) in enumerate(items):
            if i:
                st.markdown('<span class="vm-crumb sep">›</span>', unsafe_allow_html=True)
            if i == len(items) - 1:
                st.markdown(
                    f'<span class="vm-crumb cur">{icon} {label}</span>',
                    unsafe_allow_html=True,
                )
            elif st.button(f"{icon} {label}", key=f"crumb_{i}_{lvl}", type="tertiary"):
                target = lvl
    return target


def panel_head(text: str) -> None:
    st.markdown(f'<div class="vm-panel-head">{text}</div>', unsafe_allow_html=True)


def mini_kpis(items: list[tuple[str, str, str]], n_cols: int = 2) -> None:
    """``items`` = [(label, value, sub)] rendered as compact cards."""
    for start in range(0, len(items), n_cols):
        chunk = items[start:start + n_cols]
        cols = st.columns(len(chunk))
        for col, (label, value, sub) in zip(cols, chunk):
            with col:
                st.markdown(
                    f'<div class="vm-mini"><div class="l">{label}</div>'
                    f'<div class="v">{value}</div><div class="s">{sub}</div></div>',
                    unsafe_allow_html=True,
                )


LAYER_MATRIX = [
    ("Country", "country", "1 unit", "12 national totals",
     "Sum / median of the 34 province units", True),
    ("Province", "province", "34 units", "56 indicators",
     "Population, GRDP, income, EBI, PCI (9 components), logistics", True),
    ("Ward / commune", "ward", "3,321 units", "8 attributes",
     "Boundary, type, area, postal code — no ward-level population is published", False),
]


def layer_matrix(active_level: str) -> None:
    """Visualise requirement #2: which data layers exist at which administrative level."""
    html = []
    for name, key, units, attrs, note, complete in LAYER_MATRIX:
        on = " on" if key == active_level else ""
        dot = "🟢" if complete else "🟠"
        html.append(
            f'<div class="vm-lvl{on}"><b>{dot} {name}</b> · {units} · {attrs}'
            f'<div class="vm-src">{note}</div></div>'
        )
    st.markdown("".join(html), unsafe_allow_html=True)


def hint(text: str) -> None:
    st.markdown(f'<div class="vm-hint">{text}</div>', unsafe_allow_html=True)
