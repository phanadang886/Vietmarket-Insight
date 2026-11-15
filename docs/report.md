# VietMarket Insight
### A digital-map system for understanding the Vietnamese marketplace and customer needs

**Assignment:** *Build a system for understanding the Vietnamese Market Place and Customer needs and wants*
**Requirements:** (1) digital maps · (2) data layers: country → provinces → ward/commune → population → … · (3) functions: visualisation, search, decision support
**Deliverables:** this document + a working prototype (`app.py`, Streamlit) + a reproducible data pipeline

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [Problem statement and objectives](#2-problem-statement-and-objectives)
3. [Conceptual framework](#3-conceptual-framework)
4. [System design](#4-system-design)
5. [Data layers and data sourcing](#5-data-layers-and-data-sourcing)
6. [Functions — visualisation, search, decision support](#6-functions--visualisation-search-decision-support)
7. [Use case: an international coffee chain entering Vietnam](#7-use-case-an-international-coffee-chain-entering-vietnam)
8. [Limitations and roadmap](#8-limitations-and-roadmap)
9. [Appendices](#9-appendices)

---

## 1. Executive summary

A foreign company entering Vietnam is asked to make a million-dollar decision with information that is
fragmented across dozens of Vietnamese agencies, published in Vietnamese, on a geography that changed
underneath its feet on **1 July 2025**.

That date matters. Under **Resolution 202/2025/QH15**, Vietnam abolished the district tier and reorganised
the country from **63 province-level units into 34**, with **3,321 communes, wards and special zones**
directly administered by the provinces. Every market report, CRM and distributor database still keyed to
the old grid is now wrong — and no tool tells the user *how* it is wrong.

**VietMarket Insight** is a working digital-map decision system built around that insight. It answers three
questions, in the order a foreign entrant actually asks them:

| # | The question | The system's answer |
|---|---|---|
| ① | *Understand the marketplace and customer needs and wants* | An interactive choropleth map of all 34 units on **10 thematic layers** (population, GRDP, income, growth, e-commerce readiness, business environment, logistics…), a profile for every province, drill-down to all 3,321 wards, and a **customer-insight layer (L9)** that records what people actually want, with sources and confidence grades. |
| ② | *Research customers and the marketplace* | Accent-insensitive **search** that also matches the pre-2025 names still sitting in the user's CRM; faceted filters; side-by-side comparison of up to four provinces; a transparent, weighted **Market Attractiveness Index**; a **TAM–SAM–SOM** calculator; and a one-click **Market Brief** export. |
| ③ | *Manage marketing information and customer data* | A **data catalog** (source, vintage, refresh cycle, licence, data-quality grade for every dataset), a versioned and validated rebuild pipeline (data-as-code), a **CSV import validator**, and a **customer-response store** that captures primary research with consent. |

### What is in the repository

* A **Streamlit prototype** — one map-centric screen, no page navigation — that runs locally with
  `python -m streamlit run app.py`, with a **bilingual in-app guide** (📖 *Guide*, English / Tiếng Việt)
  and the same text in `docs/USER_GUIDE.md`.
* A **reproducible data pipeline** (`scripts/`) that rebuilds the entire data layer from public sources
  and **fails the build** if the geography or the key metrics do not reconcile.
* **34 province records × 56 indicators** and **3,321 ward records**, every figure carrying its source.
* A **63 → 34 legacy mapping table** so pre-2025 customer and market data stays usable.

### Headline findings the system surfaces

| Finding | Evidence |
|---|---|
| The consumer market is extremely concentrated | Ho Chi Minh City (14.0 m) and Hanoi (8.8 m) hold **20% of the population** of the new 34-unit map; the bottom 10 units hold 11%. |
| The *digital* divide is far steeper than the income divide | EBI 2025: Hanoi **74.7**, HCMC **73.5**, Da Nang **28.1** — but a **national average of 9.3**, with 61 of 63 localities below 4.5 on B2C. |
| Growth in 2025 was FDI-driven and coastal | Quảng Ninh **+11.89%**, Hải Phòng **+11.81%**, Ninh Bình **+10.65%** GRDP growth; Hà Nội, HCMC, Hải Phòng, Đồng Nai and Bắc Ninh alone contributed **55.4%** of national growth. |
| The best "first city" for a premium coffee brand is **Da Nang**, not Hanoi | Da Nang is 3rd on digital readiness, has an international airport with direct European flights, 11.9% GRDP growth, and a *year-round* tourism flow — at a third of HCMC's cost base. The system shows this in one map change. |
| Provincial governance quality varies enormously | PCI 2025: 5 provinces "Good", 13 "Fair", **16 below Fair**; HCMC, for all its market size, is only "Fair". This is a location variable, not a footnote. |

---

## 2. Problem statement and objectives

### 2.1 The problem, stated precisely

A foreign SME wanting to open coffee shops in Vietnam faces four blockers simultaneously.

**Blocker 1 — The data is fragmented and the geography just moved.**
Market data in Vietnam is published per province, per agency, per year, in Vietnamese. A would-be entrant
must combine the National Statistics Office (population, GRDP, income), the Ministry of Finance's living
standards survey (income), VECOM's E-Business Index (digital readiness), VCCI's Provincial Competitiveness
Index (business environment) and its own field research. In 2025 the underlying administrative units were
re-cut from 63 to 34 while all of these sources were being re-based — so the numbers a company finds today
do not reconcile with the numbers in its own archive.

**Blocker 2 — Statistics say *how many*, never *what they want*.**
Population, GRDP and income are all published. Occasion, format, price point, flavour, season, channel
preference — the things that actually decide whether a coffee shop works — are not. Companies fill this gap
with intuition, or with a consultant, or with the first three months of trading.

**Blocker 3 — "Da Nang looks interesting" is not a business case.**
Location selection needs to compare 34 units on multiple, conflicting criteria simultaneously: size versus
affluence, growth versus cost, digital readiness versus logistics, governance quality versus rent. Doing
that in a spreadsheet is slow and untransparent; doing it in the head is not defensible to a board.

**Blocker 4 — The supporting data rots.**
Primary research (store observations, exit interviews, trade interviews) is captured in notebooks and lost.
It never reaches the same layer as the published statistics, so the two are never reconciled.

### 2.2 Objectives

| # | Objective | Success measure | Where it is met |
|---|---|---|---|
| O1 | Represent the Vietnamese market on the **current official administrative geography** | All 34 province units and all 3,321 wards present, boundary + attributes, validated | §5, `scripts/build_data.py` |
| O2 | Provide a **harmonised multi-layer data stack** with full provenance | Every indicator has source, vintage, licence and a data-quality grade | §5.3, §6.4 Data & method |
| O3 | Deliver **visualisation** that a non-technical reader can use | 10 switchable thematic layers, drill-down, province profiles | §6.1 The map |
| O4 | Deliver **search** that works on the data a company actually has | Accent- and case-insensitive; resolves **pre-2025 names** to the new unit | §6.2 Jump box, search, comparison |
| O5 | Deliver **decision support** that is transparent and challengeable | A published index with visible weights; a market-sizing calculator; an exportable brief | §6.3 The decision panel |
| O6 | Capture the **"needs and wants"** layer as first-class, sourced data | ≥ 40 structured insight records with source + confidence | §5.2 L9, §6.2 insight panel |
| O7 | **Manage** marketing information and customer data over time | Catalog, versioning, import validation, customer-response store | §6.4, Data & method |
| O8 | Keep the whole thing **reproducible and auditable** | One command rebuilds the layer from public sources and validates it | §9.3 |

---

## 3. Conceptual framework

The brief frames the work as three questions. The system is organised around them. The mapping is
literal — each question is one **zone of the same screen**, not a separate page: the map answers ①, the
right-hand panel answers ②, and the *Data & method* drawer answers ③. A user never leaves the map.

```
┌───────────────────────────────────────────────────────────────────────────────┐
│  ① UNDERSTAND the marketplace & customer needs and wants                      │
│     → "How big is it, where is it, and what do people there actually want?"   │
│     Zone 1 · the map (country → province → ward) + the context panel          │
│     Produces: choropleth maps, province profiles, ward drill-down, L9 insights│
└───────────────────────────────┬───────────────────────────────────────────────┘
                                │ insights feed the research questions
┌───────────────────────────────▼───────────────────────────────────────────────┐
│  ② RESEARCH customers & the marketplace                                       │
│     → "Which of these candidates, and how big is the prize?"                  │
│     Zone 2 · Decide panel + the jump box and the analysis drawers             │
│     Produces: search, comparison, Market Attractiveness Index, TAM–SAM–SOM,   │
│                Market Brief export                                            │
└───────────────────────────────┬───────────────────────────────────────────────┘
                                │ new research generates new data
┌───────────────────────────────▼───────────────────────────────────────────────┐
│  ③ MANAGE marketing information & customer data                               │
│     → "Where did this figure come from, how fresh is it, who gave consent?"   │
│     Zone 3 · the Data & method drawer at the foot of the same screen          │
│     Produces: data catalog, versioned pipeline, import validation,            │
│                customer-response store, CSV export                            │
└───────────────────────────────────────────────────────────────────────────────┘
```

The three zones are stacked on one screen in that order: **map (left) + panel (right)**, then the
**data & method** drawer below. Nothing is more than one click away, and the map is never unmounted.

**Figure 9** in `docs/figures/fig09_layer_stack.png` shows the same idea applied to the *data* hierarchy
(country → province → ward), which is the other half of the requirement.

### How the three modules are implemented

| Brief requirement | Module | Zone (one screen) | Key artefacts |
|---|---|---|---|
| 1. Based on Digital Maps | A | 🗺️ the map, always visible | `lib/loader.py::choropleth`, PyDeck GeoJSON layers, ward-level GeoJSON per province |
| 2. Data Layers: country → provinces → ward/commune → population → … | A + C | 🗺️ map + 🗄️ Data & method | `data/geo/provinces_34.geojson`, `data/geo/wards/<code>.geojson`, `data/provinces_34.csv`, `data/wards_3321.csv`, `data/data_catalog.csv` |
| 3. Functions: visualisation, search, decision support | A + B | map + right-hand panel | `lib/scoring.py` (MAI, TAM–SAM–SOM), `lib/loader.py` (search index, choropleth) |
| ① Understand marketplace & needs/wants | A | 🗺️ + context panel | `data/curated/insights_fnb.csv` (40 records, sourced) |
| ② Research customers & marketplace | B | 🎯 panel: rank · size · brief | `lib/scoring.py`, `views/decide.py` |
| ③ Manage marketing info & customer data | C | 🗄️ Data & method drawer | `views/datamgr.py`, `scripts/build_data.py` (validation) |

---

## 4. System design

### 4.1 Architecture

```
┌───────────────────────────────────────────────────────────────────────────┐
│  PRESENTATION — Streamlit (ONE screen, map-centric)                       │
│  app.py — header · map · right-hand panel · data drawer                   │
│  views/understand.py · decide.py · deepdive.py · datamgr.py               │
└───────────────▲───────────────────────────────────────────────▲───────────┘
                │                                               │
┌───────────────┴───────────────────────────────────────────────┴───────────┐
│  LIBRARY — lib/                                                           │
│  config.py (paths, layer definitions, index presets)                      │
│  mapstate.py (country → province → ward state machine, deep links)        │
│  loader.py (cached loaders, search normalisation, choropleth, camera)     │
│  deck.py (PyDeck country/ward maps, selection highlight, tooltips)        │
│  scoring.py (Market Attractiveness Index, TAM–SAM–SOM)                    │
│  brief.py (Market Brief export) · ui.py (KPI cards, insight cards)        │
└───────────────▲───────────────────────────────────────────────────────────┘
                │
┌───────────────┴───────────────────────────────────────────────────────────┐
│  DATA LAYER — data/  (versioned, CSV + GeoJSON, data-as-code)             │
│  geo/provinces_34.geojson · geo/wards/<code>.geojson (×34)                │
│  provinces_34.csv (34 × 56) · wards_3321.csv · mapping_63_to_34.csv       │
│  curated/insights_fnb.csv · data_catalog.csv · version.json               │
└───────────────▲───────────────────────────────────────────────────────────┘
                │
┌───────────────┴───────────────────────────────────────────────────────────┐
│  PIPELINE — scripts/  (idempotent, validated)                             │
│  fetch_geo.py · fetch_raw.py · fetch_pdfs.py                              │
│  parse_ebi.py · parse_pci.py (inside build_data.py)                       │
│  build_curated.py · build_data.py → validation                            │
│  make_figures.py · test_app.py · capture_screenshots.py                   │
└───────────────────────────────────────────────────────────────────────────┘
```

**Design decisions and why**

| Decision | Rationale |
|---|---|
| **CSV + GeoJSON on disk instead of a database** | The whole dataset is ~18 MB and mostly static. A database would add deployment friction without analytical benefit, and it would make the deliverable harder for a reviewer to inspect. `data-as-code` also gives version control over the data itself. |
| **Ward geometry split per province** (`geo/wards/<code>.geojson`) | A single 3,321-feature file is ~14 MB and slow to parse. Split by province means the drill-down loads only what it needs (≈ 0.4 MB), and the app stays responsive. |
| **PyDeck / deck.gl for the map** | Native vector layers with per-feature colour accessors, hover tooltips, and no Mapbox token required (Carto basemap). |
| **One screen, not five pages** | The map is the workspace: every task starts with "where", so a page switch loses the user's place. Country → province → ward is one continuous zoom, and the analysis / decision / data panels attach to the selected geometry instead of living elsewhere. |
| **Drill-down state is addressable** (`?province=48&ward=20194&panel=decide&mode=sizing`) | Any view can be reopened or shared as a link: the screen prints its own URL in the *How this screen maps to the framework* drawer, and the screenshot pipeline drives the app through exactly the same parameters. |
| **Plotly for charts** | Consistent with the deck.gl styling, and the radar/bar figures can be exported to PNG for the report from the same code. |
| **A transparent, weighted index instead of a black-box score** | A foreign entrant has to defend the location choice to an investment committee. Every pillar is a published statistic, the weights are printed as named presets (F&B, retail, logistics) instead of hidden sliders, and the arithmetic is shown next to the score so the result can be reproduced by hand. |
| **Derived values are flagged, never silently imputed** | `income_is_estimate`, the catalog `quality` column and the in-app badges make it visible which numbers are official and which are computed. |
| **The build fails loudly** | `build_data.py` refuses to finish if the province count, ward count or key metrics do not reconcile. A silent partial build is worse than no build. |

### 4.2 Data model

**`provinces_34.csv` — the master fact table (34 rows × 56 columns).** Key groups:

| Group | Columns |
|---|---|
| Identity | `code`, `name`, `name_en`, `geo_name_en`, `full_name`, `level`, `region`, `capital`, `merged_from` |
| Demographics | `population_2025`, `population_density_per_km2`, `ward_count`, `population_share_pct` |
| Economy | `grdp_2024_billion_vnd`, `grdp_share_pct`, `grdp_per_capita_2024_musd`, `grdp_per_capita_2024_usd`, `grdp_growth_2025_pct` |
| Spending power | `income_musd_per_month`, `income_2025_musd_per_month`, `income_2025_estimate_musd_per_month`, `income_2023_musd_per_month`, `income_source`, `income_is_estimate` |
| Digital | `ebi_2025_score`, `ebi_infra_score`, `ebi_b2c_score`, `ebi_b2b_score` |
| Business environment | `pci_governance_group`, `pci_vs_national_median`, `pci_vs_region_median`, `env_index_0_10`, `pci_cstp01` … `pci_cstp09` |
| Enterprise climate | `new_private_firms_per_1000`, `profitable_firms_pct`, `firms_planning_expansion_pct`, `enterprises_per_1000_2023` |
| Logistics (L7) | `has_seaport`, `ports`, `has_airport`, `airports`, `industrial_zones`, `industrial_zone_count_named`, `logistics_score_0_10`, `logistics_note` |
| Consumer read (L9) | `fnb_context`, `search_key` |

**`wards_3321.csv`** — `code`, `name`, `nameEn`, `fullName`, `type` (Phường / Xã / Đặc khu), `province_code`,
`province_name`, `areaKm2`, `postalCode`, `slug`, `slug_en`, `search_key`.

**`mapping_63_to_34.csv`** — every pre-2025 province mapped to its successor unit with the relation
(`merged` / `unchanged`) and the new code. This is the table that keeps a company's historical CRM,
distributor list and market research usable after 1 July 2025.

**`insights_fnb.csv` (layer L9)** — 40 structured records:
`id, scope, scope_code, category, segment, insight, implication, source, source_year, confidence, tags`.

**`data_catalog.csv`** — one row per dataset with `layer_id, dataset, path, format, source, vintage,
refresh_cycle, licence, coverage, quality`.

---

## 5. Data layers and data sourcing

### 5.1 The hierarchy

The requirement asks for *country → provinces → ward and commune → population → …*. The implementation
extends that chain to nine thematic layers:

![Data hierarchy](figures/fig09_layer_stack.png)

| Layer | Content | Coverage | Quality |
|---|---|---|---|
| **L1** | Administrative boundaries — 34 provinces | 34 polygons | Exact (official post-2025 map) |
| **L1b** | Administrative boundaries — wards / communes / special zones | 3,321 polygons | Exact |
| **L2** | Population, density, ward count | 34 / 3,321 | Official |
| **L3** | GRDP, GRDP per capita, GRDP growth 2025 | 34 | Official |
| **L4** | Average monthly income (2025 published + 2023 baseline + estimate) | 34 | Official for 14, estimated for 20 |
| **L5** | E-commerce readiness (EBI 2025) + infrastructure / B2C / B2B components | 34 | Official, aggregated to the new units |
| **L6** | Business environment (PCI 2025, 9 components) | 34 | Official |
| **L7** | Logistics: ports, airports, industrial clusters | 34 | Curated from public sources |
| **L8** | Enterprise density | 34 | Official, aggregated |
| **L9** | **Customer needs & wants** | 40 records | Analyst-curated, sourced, confidence-graded |
| **L10** | Legacy → post-2025 administrative mapping | 63 → 34 | Official + open data |

### 5.2 Layer L9 — the "needs and wants" layer

This is the layer that distinguishes the system from a statistical dashboard. Each record is a structured,
sourced, confidence-graded statement about what customers want and how a foreign entrant should respond.
The full file is `data/curated/insights_fnb.csv`; the table below is an extract.

| ID | Scope | Insight | Implication | Source | Confidence |
|---|---|---|---|---|---|
| INS-002 | National | Vietnam is a *chat & sit* culture; the third place matters as much as the cup | Design stores with seating and long dwell time, not only grab-and-go counters | Metric Vietnam retail audit, 2024 | High |
| INS-004 | North | The North owns the *phin filter* ritual — black, strong, slow | Launch a phin-style brew as a signature SKU | Analyst field notes; chain formats, 2025 | Medium |
| INS-005 | Central | Central Vietnam prefers sweet, iced and milk-based drinks | Lead with iced latte in Da Nang, Quảng Ngãi and Ninh Bình | Analyst field notes, 2025 | Medium |
| INS-006 | South | The South is the most price-elastic region; local competition sets a low anchor price | Compete on convenience and speed; expect thin margins | Retail audit; VECOM, 2025 | Medium |
| INS-008 | National | Delivery apps are the default discovery channel for F&B in Tier-1 cities | A marketplace-first launch beats building a standalone app | Metric; e-Conomy SEA, 2024 | High |
| INS-010 | National | Social commerce (TikTok Shop, Facebook, Zalo) converts better than a brand site | Build a social-commerce funnel with KOL seeding | e-Conomy SEA; VECOM, 2024 | High |
| INS-013 | Da Nang | Da Nang combines year-round tourism with the 3rd best e-commerce readiness score | Strongest *first city* candidate for a premium international coffee concept | VECOM EBI 2025, 2025 | High |
| INS-015 | Đồng Nai | The largest concentration of foreign factories (Samsung, Foxconn), a young shift-based workforce | Opportunity for shift-change and factory-canteen contracts | Industrial park data; PCI 2025, 2025 | High |
| INS-017 | Quảng Ninh | Highest GRDP per capita in the country (261.2 m VND/person) but a seasonal demand pattern | Wealthiest per head, seasonal; Ha Long drives weekend spikes | Cục Thống kê 2025 | High |
| INS-022 | National | Food labels must comply with Vietnamese declaration rules as well as home-market standards | Budget a Vietnam-specific packaging cycle before launch | Decree 43/2017; Decree 111/2021 | Medium |
| INS-025 | National | Tet is the single largest demand peak for giftable coffee; the Oct–Jan window is the stocking window | Plan inventory and gifting SKUs around Tết; Q1 is the trough | Retail calendar; VECOM, 2025 | Medium |
| INS-033 | National | EBI gap is extreme: Hanoi 74.7, national average 9.3, and 61 of 63 localities below 4.5 on B2C | Online ordering is a Tier-1 tool; smaller cities still rely on store and delivery radius | VECOM EBI 2025, 2025 | High |
| INS-037 | National | The district level was abolished, so legacy market data is keyed to geographies that no longer exist | Re-base every dataset onto 34 provinces and 3,321 wards | NQ 202/2025/QH15, 2025 | High |

**Why this matters for the brief:** the requirement says *customer needs and wants*. Official statistics
cannot answer that; the system therefore treats it as a **first-class, versioned, sourced dataset** with
an explicit confidence grade, not as an afterthought paragraph. A reader can see exactly which statements
are backed by a published survey (High) and which are analyst judgement awaiting primary validation
(Medium / Low).

![The L9 insight surfaces in the map's context panel](screenshots/app_02_province.png)

### 5.3 Sourcing, aggregation and the rules applied

| Source | Used for | Aggregation to the new 34 units |
|---|---|---|
| **Nghị quyết 202/2025/QH15** + Công văn 2896/BNV-CQĐP (2025) | Population, area, administrative centre, 63→34 mapping | Direct (per unit) |
| **Cục Thống kê (NSO)** | GRDP 2024, GRDP growth 2025, income | Direct for GRDP; PCI dossiers supply the 2025 growth for all 34 |
| **GSO — Khảo sát mức sống dân cư 2025** | Average monthly income | Direct for the 14 published provinces; the rest carry an estimate flag |
| **VECOM — Chỉ số Thương mại điện tử Việt Nam 2025** (EBI) | E-commerce readiness + components + Annex 1 (population, enterprises, income 2023) | Population-weighted from the 63 pre-2025 units; unchanged units are exact |
| **VCCI — PCI 2025, hồ sơ 34 tỉnh** | Business environment, 9 components, governance group, new firms per 1,000 people, profitable-firm rate | Direct (published on the new map) |
| **VTA / CAM / Ministry of Transport / provincial portals** | Ports, airports, industrial clusters (L7) | Curated, sourced per unit |
| **thanglequoc/vietnamese-provinces-database** (derived from `sapnhap.bando.com.vn`, MoET/MAE) | Boundaries and administrative codes for 34 provinces and 3,321 wards | Direct |
| **vietmap-company/vietnam_administrative_address** | Bilingual names, slugs, address-level legacy mapping | Direct |

**Two aggregation rules are worth stating explicitly, because they change numbers a reader might
otherwise compare with a published table:**

1. **Index values are population-weighted, not averaged.** EBI 2025 was published for the 63 pre-2025
   provinces. For a merged unit such as Ho Chi Minh City (HCMC 73.5 + Bình Dương 17.8 + Bà Rịa – Vũng Tàu
   12.6), the system computes a population-weighted value (56.4) rather than a simple mean (34.6), because
   a simple mean would treat a 9.5 m city and a 1.2 m city as equals. For the 11 unchanged units the value
   is exact.
2. **Income is marked, never silently imputed.** GSO published 2025 income for 14 of the 34 units (Hanoi
   8.374 → Điện Biên 2.583 m VND/month). For the remaining 20 the system carries a 2025 *estimate* scaled
   from the official 2023 baseline, and every record exposes `income_is_estimate = True` and an in-app
   "income = estimate" badge.

**Population caveat, stated openly.** The provincial population figures come from the reorganisation
dossier and sum to **113.6 m**, while the GSO resident-population figure for 2025 is **102.4 m**. The
system keeps the dossier values (they are the basis on which the units are defined) and flags the
difference in the *Data & method* drawer and on the KPI card rather than mixing the two.

### 5.4 The three headline maps

![Population](figures/fig01_population.png)

![E-commerce readiness](figures/fig02_ecommerce_readiness.png)

![GRDP growth](figures/fig03_growth.png)

![Income](figures/fig04_income.png)

![Growth vs purchasing power](figures/fig06_growth_vs_purchasing_power.png)

---

## 6. Functions — visualisation, search, decision support

### 6.1 Visualisation — the map is the application

![Country view: 34 provinces, ten thematic layers, one screen](screenshots/app_01_country.png)

The screen opens on the country: all 34 provinces as a choropleth, a search box, a row of
**layer pills** and — on the right — the panel for whatever is currently selected. There is no
navigation bar, because there is nowhere else to go.

* **Ten switchable thematic layers** on one choropleth: population, density, GRDP, GRDP per capita,
  GRDP growth, income, e-commerce readiness, business environment, logistics access, enterprise
  density — plus a derived **MAI · F&B** lens that paints the Market Attractiveness Index onto the
  same map.
* **Country → province → ward is one continuous zoom.** Clicking a province refits the camera to that
  province's bounding box (detached archipelagos excluded so the camera never lands in the East Sea)
  and replaces the country polygons with that province's wards. Clicking a ward selects it.
* **Explicit selection, always legible.** The selected unit is repainted dark navy with a gold outline,
  and the breadcrumb (`Việt Nam › Đà Nẵng › Phường Hải Vân`) stays at the top; any crumb is clickable
  to go back up. Coral is reserved for the top of the colour ramp, so selection never disappears into
  it.
* **A legend that states the unit**, a one-line hint that states what clicking does, and a hover
  tooltip carrying the name, the administrative type, the area and the value of the active layer.
* **Ward level is honest about its limits**: it is always coloured by natural area, because no
  comparable ward-level population or income is published — and the caption below the map says so.

![Ward level: 94 wards of Đà Nẵng, the selected ward in navy](screenshots/app_03_ward.png)

* **The map owns the screen, and the split is adjustable.** The map opens at 68 % of the
  canvas width — 720 px tall, the largest element on the page — with the context panel
  taking the remaining third. The **Map width** slider in the top bar re-divides the screen
  live: at 45 % the panel is wide enough for the sizing tables, at 100 % the panel is hidden
  and the map spans the whole window. The setting survives every drill-down, so a reviewer
  can work the way they prefer instead of the way the layout was fixed.

![The bilingual guide, opened from the top bar](screenshots/app_08_guide.png)

* **The instructions live in the app, in both languages.** A **📖 Guide** button opens a
  modal with an *English* and a *Tiếng Việt* tab: the four zones of the screen, five numbered
  steps from country to ward, and the tips that are not discoverable on their own (accents
  are optional, old province names still resolve, the map can be widened, the `ℹ️` button
  prints a shareable deep link). The same text is mirrored in `docs/USER_GUIDE.md`, so the
  guide can be read without running the app.

### 6.2 Search, comparison and the customer-insight panel

**The jump box** (top of the map) is a single search box over **34 provinces, 3,321 wards and the
63 pre-2025 names**. Accents are optional and case never matters: `da nang` finds `Đà Nẵng`, and the
matches are ranked with provinces first. Picking one jumps straight to it — a province, or a ward inside
its province.

Because the index also carries the **pre-2025 names**, typing `ba ria` or `hai duong` returns
`🔁 Ba Ria - Vung Tau · now in TP. Hồ Chí Minh` and `🔁 Hai Duong · now in Hải Phòng` alongside the
current wards — the feature that makes a company's archived CRM and distributor list usable after the
1 July 2025 reorganisation.

**The Understand panel** (right-hand side) is attached to whatever the map is showing:

* **Country level** — the national picture and the top five units on the active layer.
* **Province level** — a profile (population, density, GRDP, growth, income, EBI, logistics), a
  comparison against the national median, the largest commune-level areas in the province, and
  **"What customers here want"**: the L9 insight records scoped to that province plus the national ones,
  each with its source and confidence grade (see the screenshot in §5.2).
* **Ward level** — the ward's full name, type, area, postal code and its parent province's context.

**Analysis drawers** sit directly under the map, so a question raised by the map is answered without
leaving it: *Ranking* (the full 34-row table on the active layer plus a top-12 bar chart), *Compare
provinces* (six-pillar radar for up to four units), *PCI profile* (nine-axis radar against the national
median) and *Wards in selection*. A second drawer exposes **all 40 L9 insight records**, and a third the
**63 → 34 legacy mapping** with a download button.

![Ranking drawer: the active layer as a sortable table](screenshots/app_06_ranking.png)

### 6.3 Decision support — the Decide panel

![Index mode: MAI over the map, pillars for the selected province](screenshots/app_04_mai_map.png)

The panel has three modes — **Index · Sizing · Export** — and it never covers the map, so a ranking and
the geography behind it are read at the same time.

**Market Attractiveness Index (MAI).** Six pillars, each a published statistic, normalised 0–100 across
the 34 units and combined with the weights of a named industry lens:

| Pillar | Underlying statistic | Why it matters for market entry |
|---|---|---|
| Market size | log(population 2025) | Ceiling on the volume opportunity |
| Spending power | average monthly income | Whether demand converts at a premium price |
| Growth momentum | GRDP growth 2025 | Direction of travel; growth cities need less marketing spend |
| Digital readiness | EBI 2025 | Whether delivery / app / social commerce can work |
| Business environment | mean of the nine PCI components | Regulatory and administrative friction |
| Logistics & access | ports + airports + industrial clusters (L7) | Cost of moving goods in and out |

Six lenses are provided (F&B / coffee, FMCG, e-commerce, manufacturing, retail, balanced); the weight
vectors live in `lib/config.py::MAI_PRESETS` and are re-applied on every rerun, so the model is auditable
rather than a black box. For the selected province the panel shows the score, the national rank and a
pillar-by-pillar bar chart against the national median, and then states *why* the leader wins.

**TAM – SAM – SOM calculator.** A transparent top-down sizing for a single-brand F&B concept:

* **TAM** = province population × share in the target age band
* **SAM** = TAM × urban share × share realistically reachable by the format (footfall + delivery radius)
* **SOM** = SAM × annual purchase frequency × average ticket, expressed as visits and as VND/USD per year

All five assumptions are sliders inside an *Assumptions* drawer, and the panel states plainly that the
result is a *ceiling for one brand*, not a forecast.

![Sizing mode: TAM–SAM–SOM for the selected province](screenshots/app_05_sizing.png)

**Market Brief export.** One click generates a Markdown brief for the selected province — identification,
market snapshot, infrastructure and access, the consumer read with sourced insights, a legacy-data note
and a full source list — the artefact an analyst actually hands to a decision maker.

### 6.4 Managing marketing information & customer data — the Data & method drawer

![Data & method drawer: catalog, versions, import validation, response store](screenshots/app_07_data_method.png)

The third block of the framework is a drawer at the foot of the same screen, opened on demand so it
never competes with the map:

* **Data catalog** — every dataset with source, vintage, refresh cycle, licence, coverage and a
  data-quality grade (*Official* / *Derived* / *Estimated* / *Curated*).
* **Refresh calendar** and the seven **data-quality rules** enforced by the pipeline.
* **Dataset versions** — the current build stamp, a live inventory of the data directory, and the exact
  command sequence that rebuilds the layer.
* **Import & validate** — upload a CSV (or start from a template) and receive a validation report:
  unresolved join keys, negative values, non-numeric cells, missing source column. Validation happens in
  memory; nothing is written.
* **Customer-response store** — capture a store observation, exit interview, survey or trade interview
  with province, channel, segment, willingness to pay, preferred format, notes and **explicit consent**.
  Records are stored locally and exportable as CSV; they are designed to be promoted into layer L9 with
  a traceable origin.

---

## 7. Use case: an international coffee chain entering Vietnam

*Scenario: "SeoulBrew", a mid-premium international coffee brand, wants to pick its first three cities in
Vietnam. It has a €2.5 m budget, 18 months to first profitable store, and a board that wants a defensible
location argument.*

### Step 1 — Understand the marketplace (module A)

Open the map, switch the layer to *Income* and read the shape of the country: the
spendable mass is not spread evenly. Hanoi (8.37 m VND/month) and HCMC (8.06) are far above the 6.0
national average; Điện Biên (2.58) and Cao Bằng (2.69) are a third of it.

Switch to *E-commerce readiness* and the picture changes completely — Hanoi 74.7 and HCMC 73.5 against a
national average of 9.3 (Figure 2). For a brand whose store economics depend on delivery marketplaces,
that single layer removes most of the country from consideration.

Switch to *GRDP growth 2025* and Quảng Ninh (+11.89%), Hải Phòng (+11.81%) and Ninh Bình (+10.65%) light up
(Figure 3) — all three driven by FDI industrial parks.

### Step 2 — Research (module B)

Type `da nang` into the jump box → Đà Nẵng. Type `Ba Ria` → *Bà Rịa – Vũng Tàu*, now inside
**TP. Hồ Chí Minh** — the search tells the analyst that the old Bà Rịa data belongs to HCMC, not to a
separate "coastal province".

Put HCMC, Hanoi, Đà Nẵng and Hải Phòng side by side in the *Compare provinces* drawer (Figure 7) and the
trade-off is explicit: Hanoi and HCMC win on size, spending power and digital readiness; Đà Nẵng and
Hải Phòng win on growth, cost and logistics.

![Candidate comparison radar](figures/fig07_radar_candidates.png)

### Step 3 — Decide (module B)

Colour the map by **MAI · F&B** and open the panel's **Decide › Index** mode with the
**F&B / Coffee chain** lens:

| Rank | Province | MAI | Population | Income / month | GRDP growth | EBI | Business env. | Logistics |
|---|---|---|---|---|---|---|---|---|
| 1 | Hà Nội | 84.8 | 8.81 m | 8.37 m VND | +8.16% | 74.7 | 6.15 | 10.0 |
| 2 | TP. Hồ Chí Minh | 82.4 | 14.00 m | 8.06 m VND | +7.53% | 56.4 | 6.27 | 10.0 |
| 3 | Hải Phòng | 71.7 | 4.66 m | 7.14 m VND | +11.81% | 11.8 | 6.55 | 10.0 |
| 4 | Đồng Nai | 70.3 | 4.49 m | 7.17 m VND | +9.63% | 11.8 | 6.80 | 10.0 |
| 5 | **Đà Nẵng** | **61.0** | **3.07 m** | **5.34 m VND** | **+9.18%** | **16.6** | **6.84** | **10.0** |

![MAI map](figures/fig05_mai_fnb.png)

Hanoi and HCMC win the index on scale. But the F&B lens is deliberately weighted toward *reachable spending
power, growth and logistics* rather than raw population, and that is what produces the recommendation:

* **Hanoi** — highest ceiling per store and the deepest premium coffee culture (INS-011), but the highest
  rent and the most crowded competitive set (INS-019).
* **HCMC** — largest volume, the deepest delivery-app marketplace (INS-008) and the best supply chain
  (Cảng Sài Gòn); but a "Fair" governance score (INS-034) and fierce competition.
* **Đà Nẵng** — **the recommended first city**: 3rd on digital readiness nationally, an international
  airport with direct European flights, 11.9 k km² of the new province, 9.18% GRDP growth, the highest
  business-environment score of the top ten (6.84), a year-round tourism flow and a university population
  that gives weekday footfall (INS-013, INS-027). Rent and labour are a fraction of HCMC's.
* **Hải Phòng** — the highest growth of the candidates (11.81%) with the country's second-largest northern
  port; the premium-coffee scene is still thin relative to demand (INS-016). A strong *second* city.
* **Đồng Nai** — an industrial-catchment play rather than a tourist one: a shift-based factory workforce
  (Samsung, Foxconn) buys coffee by the hour, not by the occasion (INS-015).

### Step 4 — Size the prize

In the panel's **Sizing** mode, for Đà Nẵng with the default assumptions (25% of the population in the
target age band, 60% urban, 35% reachable by the format, 2 purchases per week, a 45,000 VND ticket, 50
trading weeks):

* TAM ≈ **0.77 m** people in the target band
* SAM ≈ **0.16 m** people realistically reachable
* SOM ≈ **8.2 m** visits a year ≈ **370 bn VND (≈ 14.8 m USD)** of addressable revenue for one brand

The page then says what it should say: this is a ceiling for one brand, before competition, site plan and
ramp-up. **A €2.5 m budget buys the first three stores in Đà Nẵng and Hải Phòng, not a national roll-out**
— which is exactly the conversation the board needs to have before the market map turns into a capex plan.

### Step 5 — Produce the artefact

One click on **Export** in the panel produces a three-part Markdown brief for Đà Nẵng: identification
(new unit, code 48, formed from Đà Nẵng + Quảng Nam, 94 wards), market snapshot, infrastructure and
access (ports, airport, industrial clusters), the consumer read with six sourced insights, and a
legacy-data note so the CRM migration is not forgotten. The brief carries its own source list.

### Step 6 — Close the loop (module C)

The store observations from the pilot stores are captured directly in the **Data & method → Customer data
store** tab of the same screen (channel, segment, willingness to pay, preferred format, consent).
They are exported as CSV and, once validated, promoted into layer L9 — so the "needs and wants" layer
becomes the company's own, not a consultant's.

---

## 8. Limitations and roadmap

### 8.1 Limitations of this prototype

| # | Limitation | Consequence | Mitigation in the system |
|---|---|---|---|
| L1 | Ward-level population is not published on a comparable basis for all 3,321 units | The quantitative layers stop at province level; the ward level carries boundary, type, area and postal code | Stated in the app and in this document; listed as roadmap item R1 |
| L2 | EBI 2025 was published on the **63-unit** geography | A merged unit's value is a population-weighted derivation, not a published figure | Aggregation rule documented; unchanged units are exact |
| L3 | GSO published 2025 income for only **14 of 34** units | 20 units carry an estimate | `income_is_estimate` flag, in-app badge, catalog `quality` column |
| L4 | Population totals differ by basis (113.6 m dossier vs 102.4 m resident) | National totals on the map and in the press do not match | Difference flagged on the population KPI card and in the data drawer; both bases named |
| L5 | L7 (ports/airports/industrial zones) and L9 (insights) are **analyst-curated** | Qualitative risk; coverage is not exhaustive | Every record carries a source and a confidence grade; *Medium*/*Low* records are badged |
| L6 | The index is **normalised within the 34 units**, so it is relative, not absolute | A province can score 80 simply because it is the largest of a small set | The underlying raw statistic is always shown next to the score |
| L7 | Prices, rent and labour cost are **not** in the data layer | The TAM–SAM–SOM result is a revenue ceiling, not a profit model | Stated in the UI; a cost layer is roadmap item R3 |
| L8 | TAM–SAM–SOM is a **static top-down** model | No cannibalisation, no ramp-up, no seasonality | Parameters exposed; the assumptions are the analyst's to replace |
| L9 | The prototype is a **local Streamlit app** | No multi-user access, no authentication, no write-back to a central store | The data drawer already models catalog + version + validation, which is the schema a central store would need |
| L10 | Some sources are secondary aggregations (thuvienphapluat, danviet) where the primary PDF was not machine-readable | Transcription risk | Every derived figure was reconciled against at least two independent presentations of the same table |

### 8.2 Roadmap

| # | Item | Value | Effort |
|---|---|---|---|
| R1 | Ward-level population and household data from the GSO census release | Completes the third level of the hierarchy | M |
| R2 | E-commerce platform data (seller counts, GMV by platform) per ward | Turns L5 from province-level to operational | L |
| R3 | A cost layer: rent per m², minimum wage by region, duty and tax rates | Converts the revenue ceiling into a P&L | M |
| R4 | Consumer survey ingestion (L9 promoted from CSV to a form + store) | The "needs and wants" layer becomes first-party and continuous | M |
| R5 | An AI assistant over the catalog + insights ("which Tier-2 city has a premium gap and no chain competitor?") | Makes the system usable without knowing what to ask | L |
| R6 | PostGIS + PostGIS-backed API for enterprise deployment | Multi-user, versioning, write-back | L |
| R7 | Automated refresh checks against the source portals | Removes the manual rebuild step | S |
| R8 | Franchise/partner economics as a configurable scenario | Supports the partnership entry mode | M |

---

## 9. Appendices

### 9.1 Repository layout

```
vietmarket-insight/
├── app.py                      The one screen: header · map · right panel · drawers
├── views/
│   ├── understand.py           Understand panel (country / province / ward profiles, L9 reads)
│   ├── decide.py               Decide panel (MAI · TAM–SAM–SOM · Market Brief)
│   ├── deepdive.py             Ranking / compare / PCI / wards + insights + legacy drawers
│   ├── datamgr.py              Data & method drawer (catalog, versions, import, customer store)
│   └── guide.py                Bilingual in-app guide (English / Tiếng Việt modal)
├── lib/                        config · mapstate · loader · deck · scoring · brief · ui
├── scripts/                    fetch · parse · build · validate · figures · screenshots
├── data/
│   ├── geo/provinces_34.geojson, geo/wards/<code>.geojson
│   ├── provinces_34.csv · wards_3321.csv · mapping_63_to_34.csv
│   ├── curated/insights_fnb.csv · curated/logistics_and_fnb_context.csv
│   ├── data_catalog.csv · version.json
│   └── raw/                    downloaded sources (PDFs, source GeoJSON, logs)
├── docs/                       this report, USER_GUIDE.md, figures/, screenshots/
├── AGENT.md                    engineering log / changelog
├── requirements.txt
└── README.md
```

### 9.2 Running it

```bash
pip install -r requirements.txt

# rebuild the whole data layer from public sources (optional - the data is committed)
python scripts/fetch_geo.py
python scripts/fetch_raw.py
python scripts/fetch_pdfs.py
python scripts/build_curated.py
python scripts/build_data.py       # prints the validation report

# run the prototype
python -m streamlit run app.py      # http://localhost:8501
```

Quality gates: `python scripts/test_app.py` (headless smoke test of the whole screen at country,
province and ward level, 0 exceptions) and `python scripts/scan_geojson.py` (geometry integrity).

User documentation: `docs/USER_GUIDE.md` — the same English / Vietnamese text that the in-app
**📖 Guide** button shows, so it can be read without running the app.

### 9.3 The data-quality rules enforced by the pipeline

| Rule | Enforced in |
|---|---|
| Exactly 34 province-level units, unique official codes | `build_data.py` validation |
| Exactly 3,321 wards / communes / special zones | `build_data.py` validation |
| Every province has population, GRDP growth and an EBI value | `build_data.py` validation |
| Province and ward GeoJSON share one code space (`01`, `01001`, …) | `build_data.py` |
| Every legacy province maps to exactly one new unit | `data/mapping_63_to_34.csv` (63 unique rows) |
| Derived / estimated figures are flagged, never silently imputed | `income_is_estimate`, catalog `quality` |
| No malformed geometry (rings < 4 points) | `scripts/scan_geojson.py` |
| No runtime exception at any drill-down level | `scripts/test_app.py` |

### 9.4 Data dictionary (selected fields)

| Field | Type | Unit | Source | Quality |
|---|---|---|---|---|
| `population_2025` | int | people | NQ 202/2025/QH15 + CV 2896/BNV-CQĐP | Official |
| `grdp_2024_billion_vnd` | float | billion VND | Cục Thống kê | Official |
| `grdp_growth_2025_pct` | float | % | VCCI PCI 2025 dossiers | Official |
| `grdp_per_capita_2024_usd` | float | USD/person/year | Derived (GRDP ÷ population) | Derived |
| `income_musd_per_month` | float | million VND/person/month | GSO KSMS 2025 / estimate | Official (14) · Estimated (20) |
| `ebi_2025_score` | float | index points | VECOM EBI 2025, population-weighted | Derived |
| `env_index_0_10` | float | 0–10 | Mean of PCI 2.0 CSTP 01–09 | Derived (official components) |
| `logistics_score_0_10` | float | 0–10 | Ports (3) + airports (2.5) + KCN (2) + ≥3 KCN (2.5) | Curated |
| `mai` | float | 0–100 | Weighted normalisation of six pillars | Model output |
| `pci_cstp01…09` | float | 1–10 | VCCI PCI 2025 | Official |

### 9.5 Sources

* Nghị quyết 202/2025/QH15 (Quốc hội, 12/06/2025) — the 34 province-level units.
* 34 nghị quyết của Ủy ban Thường vụ Quốc hội (16/06/2025) — the 3,321 commune-level units.
* Cục Thống kê (NSO) — Niên giám thống kê 2025 (phụ lục 34 tỉnh); GRDP 2024 by province.
* GSO (Bộ Tài chính) — Khảo sát mức sống dân cư 2025.
* VECOM — Báo cáo Chỉ số Thương mại điện tử Việt Nam 2025 (EBI), incl. Figures 31–34 and Annex 1.
* VCCI — Báo cáo Kinh tế tư nhân Việt Nam 2025 (PCI 2025), hồ sơ 34 tỉnh.
* e-Conomy SEA 2024 (Google / Temasek / Bain); Metric Vietnam retail audits.
* thanglequoc/vietnamese-provinces-database (GIS, derived from `sapnhap.bando.com.vn`, MoET/MAE).
* vietmap-company/vietnam_administrative_address (CC-BY, bilingual names + legacy address mapping).

---

### Licence and attribution

Prototype and documentation © the author. Boundary and reference data remain under the licences of their
original publishers (see `data/data_catalog.csv`). Every figure in this report is reproducible from the
committed pipeline; every figure's provenance is stated in the data & method drawer.
