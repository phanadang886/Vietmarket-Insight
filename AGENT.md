# AGENT.md — VietMarket Insight

> Engineering log for the *VietMarket Insight* project.
> This file is the **changelog** and the **operating contract** for any agent or human that touches the repo.
> Read it before you change anything; append to it after you change anything.

---

## 0. Hard rules

| # | Rule | Why |
|---|---|---|
| **R1** | **NEVER read, write, move or delete anything on drive C (`C:\`) — except the Python installation and its site-packages.** | The project lives on **drive D** (`D:\tmdt\BT cuối kì\vietmarket-insight`). The user's other files must not be touched. Installing Python packages with `pip` writes into `C:\Users\<user>\AppData\Local\Programs\Python\...` — that is the **only** permitted exception and it is required for the app to run. |
| **R2** | All project artefacts stay inside `D:\tmdt\BT cuối kì\vietmarket-insight\`. | Keeps the deliverable self-contained and portable. |
| **R3** | `data/raw/` is a cache of **downloaded** sources. It may be re-created by the fetch scripts; nothing hand-written goes there except logs. | Reproducibility: raw inputs must be re-downloadable, not hand-edited. |
| **R4** | Never silently impute a statistic. If a figure is derived or estimated, it must be **flagged** in the data (`*_is_estimate`, catalog `quality`) **and** surfaced in the UI. | The whole point of the system is that an outsider can trust the provenance of a number. |
| **R5** | The build must **fail loudly**. `scripts/build_data.py` validates the geography and the key metrics; do not weaken those assertions to make a build pass. | A silently partial data layer is worse than no data layer. |
| **R6** | Do not commit secrets, credentials, API keys or personal data. The customer-response store is local-only and consent-gated. | Privacy and hygiene. |
| **R7** | Update §5 (Changelog) and §6 (Current state) in this file as part of every change. | This file is the project's memory. |

### Drive policy — quick reference

```
ALLOWED to write on C:\   : Python interpreter + pip packages (required to run the app)
ALLOWED to write on D:\   : everything else — code, data, docs, logs, screenshots
NEVER touch on C:\        : user documents, other projects, OneDrive/Desktop/Documents, browser profiles
```

If a task appears to need something outside `D:\tmdt\BT cuối kì\vietmarket-insight`, **stop and ask**.

---

## 1. What this project is

A digital-map decision system that helps a **foreign company understand the Vietnamese marketplace and
customer needs and wants**, satisfying the assignment requirements:

1. **Digital maps** — interactive choropleth + drill-down on the post-2025 geography (34 provinces, 3,321 wards).
2. **Data layers** — country → provinces → ward/commune → population → 9 further thematic layers (L1–L10).
3. **Functions** — visualisation, search, decision support.

Deliverables: `docs/report.md` (the submitted document) and a working Streamlit prototype.

---

## 2. Environment

| Item | Value |
|---|---|
| Working directory | `D:\tmdt\BT cuối kì\vietmarket-insight` |
| Python | 3.14.0 (`python`, on PATH) |
| OS | Windows / PowerShell |
| Shell encoding | **always** run python as `python -X utf8` and set `$env:PYTHONIOENCODING="utf-8"` — the console is cp1252 and will crash on Vietnamese diacritics |
| Runtime deps | streamlit 1.67, pydeck 0.9.3, pandas 3.0.5, plotly 7.1, numpy 2.5, requests, openpyxl, pypdf, matplotlib (figures), playwright (screenshots) |
| Local app | `python -m streamlit run app.py --server.port 8512` → http://localhost:8512 |
| Network | Only the fetch scripts use the internet; the running app is fully offline except the Carto/OSM basemap tiles |

---

## 3. Layout

```
vietmarket-insight/
├── app.py                       THE screen: header · jump box · layer pills · map · panel · drawers
├── views/                       understand.py · decide.py · deepdive.py · datamgr.py · guide.py
├── lib/                         config.py · mapstate.py · loader.py · deck.py · scoring.py
│                                brief.py · ui.py
├── scripts/                     fetch_geo · fetch_raw · fetch_pdfs · parse_ebi · build_curated
│                                build_data · make_figures · test_app · capture_screenshots · …
├── data/
│   ├── geo/provinces_34.geojson, geo/wards/<code>.geojson (34 files)
│   ├── provinces_34.csv (34×56) · wards_3321.csv · mapping_63_to_34.csv
│   ├── curated/insights_fnb.csv · curated/logistics_and_fnb_context.csv
│   ├── data_catalog.csv · version.json
│   └── raw/                     downloads + logs (regenerable)
├── docs/report.md               the deliverable document
│   ├── DEPLOY.md                deploy guide (Streamlit Cloud · HF Spaces · Render · Docker)
│   ├── USER_GUIDE.md            how to use the screen (English + Tiếng Việt)
│   ├── figures/fig01…fig09.png
│   └── screenshots/app_01…app_08.png
├── Dockerfile                   optional container image for Render / VPS hosts
├── runtime.txt                  python-3.12 (honoured by Streamlit Cloud / HF Spaces)
└── AGENT.md                     this file
```

---

## 4. Rebuild & verify

```powershell
$env:PYTHONIOENCODING="utf-8"

# 1. fetch public sources (network required)
python -X utf8 scripts/fetch_geo.py      # boundaries (34 provinces + 3,321 wards)
python -X utf8 scripts/fetch_raw.py      # EBI / PCI / address datasets
python -X utf8 scripts/fetch_pdfs.py     # VECOM EBI 2025 + VCCI PCI 2025 source PDFs

# 2. parse + build the data layer (prints the validation report)
python -X utf8 scripts/parse_ebi.py
python -X utf8 scripts/build_curated.py
python -X utf8 scripts/build_data.py

# 3. quality gates
python -X utf8 scripts/test_app.py       # headless run of the whole screen -> expect 0 exceptions
python -X utf8 scripts/scan_geojson.py   # geometry integrity -> expect 0 short rings

# 4. artefacts
python -X utf8 scripts/make_figures.py            # docs/figures/*.png
python -X utf8 scripts/restart_app.py             # (re)start the app on :8512
python -X utf8 scripts/capture_screenshots.py     # docs/screenshots/*.png (needs the app running)
```

---

## 5. Changelog

| # | Date | Area | Change | Notes |
|---|---|---|---|---|
| 001 | 2026-11-14 | plan | Explored public data sources; confirmed post-2025 model = 34 provinces + 3,321 wards | NQ 202/2025/QH15 + 34 UBTVQH15 resolutions |
| 002 | 2026-11-14 | data | `scripts/fetch_geo.py` — downloaded `Provinces.geojson` (34 features) from Free-GIS-Data | Free-GIS-Data turned out to contain a **duplicate Lạng Sơn row and a Cà Mau area error** → not used as a source of truth |
| 003 | 2026-11-14 | data | `scripts/fetch_raw.py` — EBI/PCI PDFs, vietmap address data, open-admin bilingual dataset | Source of truth for wards = thanglequoc dataset (derived from `sapnhap.bando.com.vn`) |
| 004 | 2026-11-14 | data | `scripts/parse_ebi.py` — parsed EBI 2025 Figure 34 + Figures 31–33 + Annex 1 for the 63 pre-2025 units | 63/63 rows extracted, values reconciled against press coverage |
| 005 | 2026-11-14 | data | `scripts/build_data.py` — merged geometry + statistics, produced `provinces_34.csv` | First run: 158.7 MB of ward geometry → needed simplification |
| 006 | 2026-11-14 | data | Replaced the naïve point-decimation with **Douglas–Peucker** | The first simplifier collapsed rings to 0–3 points → deck.gl "MultiPolygon coordinates are malformed". DP keeps shape and never empties a ring |
| 007 | 2026-11-14 | data | Added ring sanitising (drop rings < 4 points) + stale ward-file cleanup | `scripts/scan_geojson.py` now reports 0 malformed rings; ward geometry 13.9 MB |
| 008 | 2026-11-14 | data | Fixed the province code of each ward (take it from the folder name, not from the ward code prefix) | Ward counts now reconcile exactly with the official per-province totals (3,321) |
| 009 | 2026-11-14 | data | Fixed the PCI merge for the 6 centrally-governed municipalities (`TP. Hà Nội` vs `Hà Nội`) | GRDP growth 2025 now populated for all 34 |
| 010 | 2026-11-14 | app | Built `app.py` + 5 pages + `lib/` (config, loader, scoring, ui) | Streamlit multipage app |
| 011 | 2026-11-14 | app | `scripts/test_app.py` — headless smoke test with `streamlit.testing.v1.AppTest` | Found and fixed: duplicate column names, Arrow type error on a transposed frame, `px.bar` on a grouped Series |
| 012 | 2026-11-14 | app | Migrated `use_container_width=True` → `width="stretch"`; `st.pydeck` → `st.pydeck_chart` | Streamlit 1.67 deprecations / renames |
| 013 | 2026-11-14 | app | deck.gl v9 requires **RGBA arrays**, not CSS colour strings | `"#FFFFFF"` crashed the map with `Unexpected "#" at character 0` |
| 014 | 2026-11-14 | app | Fixed the GRDP unit (billion VND ÷ 25 = billion USD) and added the population-basis caveat | KPI row now shows 459 bn USD and explains the 113.6 m vs 102.4 m difference |
| 015 | 2026-11-14 | docs | `scripts/make_figures.py` — 9 report figures rendered from the same data layer | Figures can never drift from the app |
| 016 | 2026-11-14 | docs | `scripts/capture_screenshots.py` — real app screenshots via Playwright + system Edge (no browser download) | 6 PNGs in `docs/screenshots/` |
| 017 | 2026-11-14 | docs | Wrote `docs/report.md` — the full assignment document (9 sections, use case, limitations, roadmap) | Includes the SeoulBrew coffee-chain walkthrough |
| 018 | 2026-11-14 | docs | Wrote `AGENT.md` (this file) and `README.md` | Changelog opened here |
| 019 | 2026-11-14 | app | Added **deep-link support** to the Market Map page (`?province=Đà Nẵng`) | Also removes the need to script a dropdown click for screenshots |
| 020 | 2026-11-14 | app | Replaced `DataFrame.to_markdown()` with `lib/ui.py::md_table()` | `to_markdown()` pulls in `tabulate`, which is not installed — no new dependency needed |
| 021 | 2026-11-14 | app | Fixed the country-profile GRDP metric (billion VND ÷ 25 = billion USD) | Was showing 11.5 bn USD instead of 459 bn USD |
| 022 | 2026-11-14 | docs | Fixed the Playwright selectors (`div[role="option"]`, `[role="tab"]`) and captured the extra ward drill-down screenshot | Streamlit virtualises the option list, so the province has to be set via the deep link |
| 023 | 2026-11-14 | docs | Added `scripts/report_to_docx.py` + `scripts/verify_docx.py` | The report is delivered as **both** `report.md` and `VietMarket_Insight_Report.docx` (360 paragraphs, 15 tables, 9 images) |
| 024 | 2026-11-14 | docs | Final verification pass: build, geometry scan, headless page test, docx check | All green — see §6 |
| 025 | 2026-11-15 | app | **Rebuilt the UI as one map-centric screen.** `pages/` deleted; `app.py` is now the shell (header · search · layer pills · map · right-hand panel · data drawer) and `views/` holds `understand · decide · deepdive · datamgr`. Country → province → ward is one continuous zoom. | Direct response to the user feedback "app hơi phức tạp, cần UI trực quan: click bản đồ → chọn tỉnh → chọn phường/xã" |
| 026 | 2026-11-15 | app | New `lib/mapstate.py` — explicit drill-down state machine (`level`, `province`, `ward`, `metric`), breadcrumb, `consume_query()` / `deep_link()` with `panel=` and `mode=` | Deep links survive the rebuild; screenshots are driven by them |
| 027 | 2026-11-15 | app | Flattened the tile geometry: the base layer no longer colours the selection; a **separate `*_selected` top layer** repaints it dark navy with a gold outline | One colour accessor per layer, selection always legible over the ramp |
| 028 | 2026-11-15 | app | **Root cause of the "invisible highlight" bug**: `lib/loader.py::view_state()` used a **256 px** Mercator tile in `z = log2(2π·target_px / (tile·span))`. deck.gl v9 uses **512**, so every province camera was exactly one zoom level too tight and cropped the selected ward (Hải Vân, the northernmost in Đà Nẵng) off the canvas. | Fixed to 512 → zooms 7.9 / 8.7 / 6.94. Verified by PIL pixel scan (6,966 navy px on the selected polygon) |
| 029 | 2026-11-15 | app | **Accent-tolerant search** — new `_search_index()` over 34 provinces + 3,321 wards + 63 legacy aliases (`🔁 Ba Ria - Vung Tau · now in TP. Hồ Chí Minh`). The old selectbox filtered on the accented label, so `da nang` returned "No results". | Now a text box + match list; options are int indices, so the picked value round-trips without touching the label string. Note: renaming a `@st.cache_data` function is the reliable way to invalidate it when its return type changes |
| 030 | 2026-11-15 | app | KPI/copy fixes on the single screen: province GRDP `billion_vnd / 25_000` (was `/25` → 11.5 bn), "Largest commune-level areas in the same province", ranking columns widened, MAI formatted `{:,.1f}` | Numbers now read 11.2 bn USD, tables fit without a horizontal scrollbar |
| 031 | 2026-11-15 | docs | Rewrote `docs/report.md` for the single-screen UI (§1–§9: pages → panels/zone, new §6.1–§6.4) and captured a new screenshot set `app_01…app_07` (country · province · ward · MAI map · sizing · ranking · data & method) | `docs/screenshots/` now holds exactly those 7 files; obsolete page shots deleted |
| 032 | 2026-11-15 | docs | Regenerated `docs/VietMarket_Insight_Report.docx` | 405 paragraphs · 15 tables · 15 images |
| 033 | 2026-11-15 | app | Ranking tab polish: population shown as `14.0 M` when it is a *side* column, and the top-12 bar chart gets 8 % x-headroom so the longest bar is never clipped. `capture_screenshots.py` now takes an optional label filter (`… app_06_ranking`) | The clipping was a Plotly auto-range artefact, visible only at some container widths |
| 034 | 2026-11-15 | app | **Bigger map, adjustable split.** Map height 620 → 720 px, country camera derived from it (`COUNTRY_ZOOM = 4.6 + log2(H/620) + 0.04`) and ward cameras get `target_px = 0.9 × H`; `.block-container` max-width 1500 → 100 %. A **Map width** slider in the top bar re-divides the screen live (45–100 %, default 68 %); at 100 % the panel is not rendered and the map spans the window | Direct response to "cho bản đồ mặc định lớn hơn nữa, kéo dài hết chiều rộng màn hình, thông tin ở bên phải". Streamlit has no draggable splitter, so the slider is the drag control — the layout is recomputed from its value on the rerun it triggers |
| 035 | 2026-11-15 | app | New `views/guide.py` — bilingual **📖 Guide** modal (`st.dialog`, *English* / *Tiếng Việt* tabs): four zones, five steps, tips. Mirrored in `docs/USER_GUIDE.md` | Requested "một trang doc để người dùng web hiểu cách sử dụng (cả tiếng Việt và tiếng Anh)"; a dialog instead of a page keeps the single-screen rule (R2) |
| 036 | 2026-11-15 | docs | Screenshot set re-captured at the new layout + `app_08_guide.png` added (8 files); report §6.1 gained the split/guide paragraphs, §4.1 weights wording fixed to *named presets*, §9.1/§9.2 list `views/guide.py` and `USER_GUIDE.md`; docx regenerated | 423 paragraphs · 15 tables · 16 images |
| 037 | 2026-11-15 | deploy | Prepared the app for cloud hosting: pinned `requirements.txt` (streamlit 1.67.0, pydeck 0.9.3, pandas 3.0.5, numpy 2.5.0, plotly 7.1.0, …), added `runtime.txt` (python-3.12), `Dockerfile`, `docs/DEPLOY.md` (Streamlit Cloud · HF Spaces · Render · Docker · tunnel), and ignored regenerable `data/raw/*.zip`/`*.pdf` to keep the repo light | Vercel is explicitly **not** supported (Streamlit = long-running WebSocket server); see `docs/DEPLOY.md` §"Do not use Vercel" |

### Known issues / open items

| ID | Issue | Severity | Planned fix |
|---|---|---|---|
| K1 | The first view used to open on a single province | cosmetic | Fixed — the screen opens on the whole country |
| K2 | `data/geo/wards/*.geojson` is 13.9 MB total (fine locally, heavy for a cloud deploy) | low | Consider a Vector Tile / flat-geobuf layer in the next iteration |
| K3 | Ward-level population missing | known limitation | Roadmap R1 (GSO census release) |
| K4 | Income 2025 published for only 14 of 34 units | known limitation | Flagged everywhere; roadmap: re-ingest when GSO publishes the full table |
| K5 | ~~No map pick event~~ | — | **Resolved**: `st.pydeck_chart(..., on_select="rerun")` gives a click; country → province → ward is click-driven |
| K6 | The address bar is not rewritten as the user drills down; the shareable URL is printed in the *How this screen maps to the framework* drawer | low | Wire `st.query_params` to `mapstate` writers if a shareable URL becomes a requirement |
| K7 | Ward-level maps are coloured by area only (no ward-level indicator exists) | known limitation | Stated in the caption below the map and in report §8 |

---

## 6. Current state (as of 2026-11-15)

**Status: complete and runnable.**

| Item | State |
|---|---|
| Data layer | 34 provinces × 56 indicators, 3,321 wards, 63→34 mapping, 15 catalogued datasets — validation **OK** |
| Geometry | 34 province polygons + 34 ward files; integrity scan clean |
| App | **One screen** (map + panel + drawers), **0 exceptions** in the headless smoke test |
| Interaction | Country → province → ward by clicking the map; jump box over 34 + 3,321 + 63 legacy names, accents optional |
| Layout | Map 68 % × 720 px by default, *Map width* slider 45–100 % (100 % = full-width map, panel hidden) |
| Guide | **📖 Guide** modal, English + Tiếng Việt; same text in `docs/USER_GUIDE.md` |
| Figures | 9 in `docs/figures/` |
| Screenshots | 8 in `docs/screenshots/` (`app_01…app_08`) |
| Report | `docs/report.md` **and** `docs/VietMarket_Insight_Report.docx` (423 paragraphs, 15 tables, 16 images) — all 3 requirements + the 3-block framework covered |
| Demo | `python -m streamlit run app.py --server.port 8512` |
| Deep links | `/?province=48&ward=20194&panel=decide&mode=sizing` reproduces any view |

**Verification status:** `scripts/test_app.py` → `TOTAL EXCEPTIONS: 0`;
`scripts/scan_geojson.py` → `files with short rings: 0`;
`scripts/build_data.py` → `validation OK: 34 provinces, 3321 wards, all key metrics populated`;
`scripts/verify_docx.py` → 423 paragraphs / 15 tables / 16 images.

### Deliverables checklist (for the submission)

| Deliverable | Path |
|---|---|
| **The document** (Word) | `docs/VietMarket_Insight_Report.docx` |
| The document (Markdown source) | `docs/report.md` |
| Report figures | `docs/figures/fig01…fig09.png` |
| Screenshots of the running system | `docs/screenshots/app_01…app_08.png` |
| User guide (English + Tiếng Việt) | `docs/USER_GUIDE.md` (= the in-app **📖 Guide**) |
| The prototype | `app.py` + `views/` + `lib/` — `python -m streamlit run app.py` |
| The data layer | `data/provinces_34.csv`, `data/wards_3321.csv`, `data/mapping_63_to_34.csv`, `data/geo/` |
| Engineering log / changelog | `AGENT.md` |

---

## 7. Conventions

* **Vietnamese naming**: keep Vietnamese names with diacritics in the data and the UI; add an
  accent-stripped search key (`search_key`, `slug`, `slug_en`) for search.
* **Units in column names**: `_per_month`, `_per_km2`, `_pct`, `_million_vnd`, `_billion_vnd`, `_usd`.
* **New data layer** → add a row to `CATALOG` in `scripts/build_data.py`, a column to `PROVINCES` in the same
  file, and re-run the build. The catalog and the fact table must never disagree.
* **New insight** → append a row to `data/curated/insights_fnb.csv` with `id`, `scope`, `scope_code`,
  `category`, `segment`, `insight`, `implication`, `source`, `source_year`, `confidence`, `tags`.
  Never add an insight without a source.
* **New view** → a module in `views/` exposed as a panel / drawer / expander on the single screen.
  Never add a second page: the map must stay mounted (§5 changelog 025).
* **Instructional copy ships twice.** UI labels stay English, but anything that *teaches* the user
  (guide, captions written as instructions) is written in English **and** Vietnamese, and the
  `views/guide.py` modal plus `docs/USER_GUIDE.md` must say the same thing (changelog 035).

---

## 8. Agent hand-off checklist

Before declaring a task done:

1. `python -X utf8 scripts/test_app.py` → `TOTAL EXCEPTIONS: 0`
2. `python -X utf8 scripts/build_data.py` → `validation OK`
3. `python -X utf8 scripts/scan_geojson.py` → `files with short rings: 0`
4. Re-run `scripts/make_figures.py` and `scripts/capture_screenshots.py` if the data or the UI changed
5. Update **§5 Changelog** (new row, next number) and **§6 Current state** in this file
6. Confirm **nothing was written outside `D:\tmdt\BT cuối kì\vietmarket-insight\`** (Rule R1)
