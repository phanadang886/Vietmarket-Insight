# VietMarket Insight 🗺️

**A digital-map decision system that helps a foreign company understand the Vietnamese marketplace and customer needs and wants.**

Since **1 July 2025** Vietnam runs a two-tier administration (Resolution 202/2025/QH15):
**34 province-level units** and **3,321 communes / wards / special zones** — the district tier was abolished.
This project rebuilds market intelligence on that new geography, and ships the mapping table that keeps
pre-2025 customer and market data usable.

---

## What is inside

One screen, one map. Click a province, then a ward; everything else attaches to what you selected.

| | |
|---|---|
| 🗺️ **The map** | 11 choropleth layers (10 statistics + the F&B Market Attractiveness lens), country → province → 3,321 wards, click to drill down |
| 🔎 **Search** | Accent-optional jump box over 34 provinces, 3,321 wards **and the 63 pre-2025 names** (`ba ria` → *now in TP. Hồ Chí Minh*) |
| 🏙️ **Understand panel** | Province profile, comparison with the national median, and the 40 sourced, confidence-graded records of what customers want (layer L9) |
| 🎯 **Decide panel** | Transparent, weighted **Market Attractiveness Index**; **TAM–SAM–SOM** calculator; one-click **Market Brief** export |
| 🗄️ **Data & method drawer** | Data catalog with provenance, dataset versioning, CSV import validation, consent-gated customer-response store |
| 📖 **Bilingual guide** | *Guide* in the top bar — English / Tiếng Việt: the four zones, five steps, and the non-obvious tips; mirrored in [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) |
| ↔️ **Adjustable split** | *Map width* slider: 45 % (wide panel) → 100 % (panel hidden, map full width); the map opens at 68 % and 720 px tall |

The full assignment document is in **[`docs/report.md`](docs/report.md)**.

---

## Quick start (thành viên nhóm)

Repo: <https://github.com/phanadang886/Vietmarket-Insight>

```powershell
git clone https://github.com/phanadang886/Vietmarket-Insight.git
cd Vietmarket-Insight
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py          # http://localhost:8501
```

Chạy lại lần sau chỉ cần 3 dòng cuối. Nếu `py -3.12` không có, dùng `python -m venv .venv`.

```bash
pip install -r requirements.txt
python -m streamlit run app.py          # http://localhost:8501
```

The data layer is committed, so the app runs immediately. To rebuild it from public sources:

```bash
python scripts/fetch_geo.py       # boundaries: 34 provinces + 3,321 wards
python scripts/fetch_raw.py       # EBI 2025, PCI 2025, bilingual address data
python scripts/fetch_pdfs.py      # the two source PDF reports
python scripts/build_curated.py   # logistics + F&B context layer
python scripts/build_data.py      # build + validate the whole data layer
```

## Deploy

See [`docs/DEPLOY.md`](docs/DEPLOY.md) for cloud deployment (Streamlit Community Cloud,
Hugging Face Spaces, Render, Docker). **Vercel is not supported** — Streamlit needs a
long-running process, not serverless functions.

---

| Layer | Content | Coverage | Source |
|---|---|---|---|
| L1 / L1b | Administrative boundaries | 34 provinces, 3,321 wards | `sapnhap.bando.com.vn` via the thanglequoc GIS dataset |
| L2 | Population, density | 34 | NQ 202/2025/QH15 · CV 2896/BNV-CQĐP |
| L3 | GRDP, GRDP per capita, growth 2025 | 34 | Cục Thống kê · VCCI PCI 2025 dossiers |
| L4 | Average monthly income | 34 | GSO living-standards survey 2025 (14 published) + flagged estimate (20) |
| L5 | E-commerce readiness (EBI 2025) | 34 | VECOM EBI 2025, population-weighted from the 63 old units |
| L6 | Business environment (PCI 2025, 9 components) | 34 | VCCI PCI 2025 |
| L7 | Ports, airports, industrial clusters | 34 | VTA / CAM / Ministry of Transport / provincial portals |
| L8 | Enterprise density | 34 | VECOM EBI 2025, Annex 1 |
| L9 | **Customer needs & wants** | 40 records | VECOM, e-Conomy SEA, Metric, analyst field notes |
| L10 | Legacy → post-2025 mapping | 63 → 34 | NQ 202/2025/QH15 + open datasets |

Every indicator carries its source, vintage, licence and a data-quality grade — see
`data/data_catalog.csv` or the *Data & method* drawer in the app.

---

## Quality gates

```bash
python scripts/test_app.py       # headless run of the whole screen -> expect: TOTAL EXCEPTIONS: 0
python scripts/scan_geojson.py   # geometry integrity             -> expect: files with short rings: 0
python scripts/build_data.py     # rebuild + validation           -> expect: validation OK
```

---

## Repository layout

```
app.py                     the one screen: header · jump box · layer pills · map · panel · drawers
views/                     understand · decide · deepdive · datamgr · guide
lib/                       config · mapstate · loader · deck · scoring · brief · ui
scripts/                   fetch · parse · build · validate · figures · screenshots
data/                      geo/ · csv fact tables · curated/ · raw/ (regenerable downloads)
docs/report.md             the deliverable
docs/DEPLOY.md             how to deploy (Streamlit Cloud · HF Spaces · Render · Docker)
docs/USER_GUIDE.md         how to use the screen — English + Tiếng Việt
docs/figures/              9 report figures
docs/screenshots/          app_01…app_08 — real screenshots of the running app
AGENT.md                   engineering log, changelog and operating rules
```

---

## Notes

* All data is public or open-licensed; derived values are flagged, never silently imputed.
* The app is fully local: nothing is written outside this folder, and no external service is called at
  runtime except the basemap tiles.
* **Validate every figure against its original source before committing capital.**
