"""Data & method: catalog, versions, import validation and the customer-data store.

This is the marketing-information-management block of the framework (③). It sits
below the map so the map remains the entry point.
"""
from __future__ import annotations

import datetime as dt
import io

import pandas as pd
import streamlit as st

from lib import config as C
from lib import loader as L


def render(df: pd.DataFrame) -> None:
    with st.expander("📚 Data & method — catalog, versions, import, customer data", expanded=False):
        t1, t2, t3, t4 = st.tabs(
            ["Data catalog", "Dataset versions", "Import & validate", "Customer data store"]
        )
        with t1:
            _catalog()
        with t2:
            _versions(df)
        with t3:
            _import(df)
        with t4:
            _store(df)


# ------------------------------------------------------------------------------------------
def _catalog() -> None:
    catalog = L.load_catalog()
    st.markdown("**Layer register** — every dataset used by the system, with its provenance.")
    st.dataframe(catalog, hide_index=True, width="stretch", height=340)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Refresh calendar**")
        st.dataframe(
            catalog[["layer_id", "dataset", "vintage", "refresh_cycle", "quality"]].rename(
                columns={"layer_id": "Layer", "dataset": "Dataset", "vintage": "Vintage",
                         "refresh_cycle": "Refresh", "quality": "Data quality"}),
            hide_index=True, width="stretch", height=300,
        )
    with c2:
        st.markdown("**Data-quality rules enforced by the build pipeline**")
        st.markdown(
            """
| Rule | Where |
|---|---|
| Exactly 34 province-level units, each with a unique official code | `scripts/build_data.py` |
| Exactly 3,321 wards / communes / special zones | `scripts/build_data.py` |
| Every province has population, GRDP growth and an EBI value | validation step in the build |
| Province and ward GeoJSON share the same code space | `scripts/build_data.py` |
| Legacy names always map to exactly one new province | `data/mapping_63_to_34.csv` |
| Derived / estimated figures are flagged, never silently imputed | `income_is_estimate`, catalog `quality` |
            """
        )
        st.caption(
            "The single biggest source of error for a foreign entrant in Vietnam is using data "
            "keyed to the pre-2025 geography; the pipeline refuses to build if the two "
            "geographies disagree."
        )
    st.download_button(
        "⬇️ Download catalog (CSV)", catalog.to_csv(index=False).encode("utf-8-sig"),
        file_name="data_catalog.csv", mime="text/csv",
    )


def _versions(df: pd.DataFrame) -> None:
    version = L.load_version()
    st.markdown("**Current build**")
    st.json(version)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Dataset inventory on disk**")
        files = [
            {"file": str(p.relative_to(C.ROOT)).replace("\\", "/"),
             "size_kb": round(p.stat().st_size / 1024, 1)}
            for p in sorted(C.DATA.rglob("*"))
            if p.is_file() and p.suffix.lower() in {".csv", ".json", ".geojson"}
        ]
        st.dataframe(pd.DataFrame(files), hide_index=True, width="stretch", height=340)
    with c2:
        st.markdown("**Rebuilding the layer**")
        st.code(
            "python scripts/fetch_geo.py      # boundaries\n"
            "python scripts/fetch_raw.py      # reference datasets\n"
            "python scripts/fetch_pdfs.py     # EBI + PCI source reports\n"
            "python scripts/parse_ebi.py      # EBI 63 -> tidy CSV\n"
            "python scripts/build_curated.py  # logistics / F&B context\n"
            "python scripts/build_data.py     # full data layer + validation",
            language="bash",
        )
        st.markdown(
            "Data is versioned with the repository (data-as-code): every rebuild is "
            "reproducible from the same public sources, and the validation step fails the "
            "build if the geography or the key metrics do not reconcile."
        )
        st.download_button(
            "⬇️ Download provinces_34.csv",
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="provinces_34.csv", mime="text/csv",
        )


def _import(df: pd.DataFrame) -> None:
    st.markdown("**Import a marketing-information file and validate it before it enters the layer**")
    st.caption(
        "Accepts a CSV with the province table schema (or a ward list). The validator checks "
        "join keys, numeric ranges and the presence of a source column. Nothing is written to "
        "disk here."
    )
    sample = st.selectbox(
        "Start from a template",
        ["(upload your own file)", "province metrics template", "ward list template"],
        key="vm_import_tpl",
    )
    payload = None
    if sample == "province metrics template":
        tmpl = df[["code", "name", "population_2025", "income_musd_per_month",
                   "grdp_growth_2025_pct"]].head(6).copy()
        tmpl["population_2025"] = ""
        st.dataframe(tmpl, hide_index=True, width="stretch")
        payload = tmpl.to_csv(index=False).encode("utf-8-sig")
    elif sample == "ward list template":
        w = L.load_wards().head(6)
        st.dataframe(w[["code", "fullName", "type", "province_code", "areaKm2"]],
                     hide_index=True, width="stretch")
        payload = w[["code", "fullName", "type", "province_code", "areaKm2"]].to_csv(
            index=False).encode("utf-8-sig")

    up = st.file_uploader("CSV file", type=["csv"], key="vm_import_up",
                          help="Max 10 MB — validated in memory only.")
    raw = up.getvalue() if up is not None else payload
    if not raw:
        st.info("Upload a CSV or pick a template to see the validation report.")
        return

    try:
        new = pd.read_csv(io.BytesIO(raw), dtype=str)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not parse the file: {exc}")
        return

    st.markdown(f"**Parsed {new.shape[0]} rows × {new.shape[1]} columns**")
    st.dataframe(new.head(10), hide_index=True, width="stretch")

    problems: list[str] = []
    warnings: list[str] = []
    cols = {c.strip().lower(): c for c in new.columns}
    if "code" in cols:
        codes = new[cols["code"]].astype(str).str.strip().str.zfill(2)
        unknown = sorted(set(codes) - set(df["code"]))
        if unknown:
            problems.append(f"Unknown province codes: {unknown}")
        else:
            warnings.append("All province codes resolve to the 34 post-2025 units.")
    else:
        problems.append("Missing the mandatory 'code' column (join key).")

    for col in ("population_2025", "income_musd_per_month", "grdp_growth_2025_pct"):
        if col in cols:
            vals = pd.to_numeric(new[cols[col]], errors="coerce")
            if vals.notna().any() and vals.min() < 0:
                problems.append(f"Negative values in {col}.")
            bad = int(vals.isna().sum())
            if bad:
                warnings.append(f"{bad} non-numeric / empty cells in {col}.")

    if "source" in cols:
        warnings.append("Source column present — good practice for the data catalog.")
    else:
        warnings.append("No 'source' column: add one so the figure can be traced.")

    for p in problems:
        st.error(p)
    if not problems:
        st.success("Validation passed — the file can be loaded into the layer.")
    for wmsg in warnings:
        st.warning(wmsg)


def _store(df: pd.DataFrame) -> None:
    st.markdown("**Customer-response store**")
    st.caption(
        "Primary research captured directly in the system: store visits, interviews or survey "
        "responses. Records stay on this machine and are exported on demand."
    )
    existing = L.load_customer_responses()
    with st.form("vm_add_response", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            prov = st.selectbox("Province", df["name"].tolist(), key="vm_cr_prov")
            channel = st.selectbox("Channel", ["Store observation", "Exit interview", "Survey",
                                               "Mystery shopper", "Trade interview"],
                                   key="vm_cr_chan")
        with c2:
            segment = st.selectbox("Segment", ["Mass", "Premium", "Office / white collar",
                                               "Students", "Industrial workforce", "Tourists"],
                                   key="vm_cr_seg")
            wtp = st.selectbox("Willingness to pay",
                               ["< 20k VND", "20-35k VND", "35-50k VND", "50-75k VND", "> 75k VND"],
                               key="vm_cr_wtp")
        with c3:
            fmt = st.selectbox("Preferred format", ["Cafe - sit in", "Cafe - takeaway",
                                                    "Delivery app", "Drive-thru", "Retail pack"],
                               key="vm_cr_fmt")
            consent = st.checkbox("Consent to store this record", value=True, key="vm_cr_consent")
        notes = st.text_area("Notes", height=80, key="vm_cr_notes")
        submitted = st.form_submit_button("Save response")

    if submitted:
        if not consent:
            st.error("No record is stored without explicit consent.")
        else:
            row = {
                "submitted_at": dt.datetime.now().isoformat(timespec="seconds"),
                "province_code": df.loc[df["name"] == prov, "code"].iloc[0],
                "province": prov,
                "channel": channel,
                "segment": segment,
                "willingness_to_pay": wtp,
                "preferred_format": fmt,
                "notes": notes,
                "consent": "yes",
            }
            out = C.CUSTOMER_CSV
            df_out = pd.concat(
                [existing, pd.DataFrame([row])] if len(existing) else [pd.DataFrame([row])],
                ignore_index=True,
            )
            df_out.to_csv(out, index=False, encoding="utf-8-sig")
            L.load_customer_responses.clear()
            st.success(f"Saved. The store now holds {len(df_out)} response(s).")

    existing = L.load_customer_responses()
    st.markdown(f"**Stored responses: {len(existing)}**")
    if len(existing):
        st.dataframe(existing, hide_index=True, width="stretch", height=260)
        st.download_button(
            "⬇️ Download responses (CSV)",
            existing.to_csv(index=False).encode("utf-8-sig"),
            file_name="customer_responses.csv", mime="text/csv",
        )
        if st.button("Clear the store", key="vm_cr_clear"):
            if C.CUSTOMER_CSV.exists():
                C.CUSTOMER_CSV.unlink()
            L.load_customer_responses.clear()
            st.rerun()
    else:
        st.info("No responses captured yet. Add one above to start the store.")
