"""Shared configuration, paths and constants for VietMarket Insight."""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GEO = DATA / "geo"
CURATED = DATA / "curated"
RAW = DATA / "raw"

PROVINCES_CSV = DATA / "provinces_34.csv"
WARDS_CSV = DATA / "wards_3321.csv"
MAPPING_CSV = DATA / "mapping_63_to_34.csv"
WARD_MAPPING_CSV = DATA / "mapping_wards_old_to_new.csv"
CATALOG_CSV = DATA / "data_catalog.csv"
VERSION_JSON = DATA / "version.json"
INSIGHTS_CSV = CURATED / "insights_fnb.csv"
CUSTOMER_CSV = DATA / "customer_responses.csv"
PROVINCES_GEOJSON = GEO / "provinces_34.geojson"
WARD_GEOJSON_DIR = GEO / "wards"

APP_NAME = "VietMarket Insight"
APP_TAGLINE = (
    "A digital-map decision system for foreign companies entering the Vietnamese market"
)
DATA_AS_OF = "2026-11-14"

# --- map layers the user can switch on the choropleth -----------------------------------
LAYERS: dict[str, dict] = {
    "population_2025": {
        "label": "Population (2025)",
        "unit": "people",
        "format": "{:,.0f}",
        "help": "Total population of the province-level unit (NQ 202/2025/QH15).",
    },
    "population_density_per_km2": {
        "label": "Population density",
        "unit": "people / km²",
        "format": "{:,.0f}",
        "help": "Population divided by natural area.",
    },
    "grdp_2024_billion_vnd": {
        "label": "GRDP (2024)",
        "unit": "billion VND",
        "format": "{:,.0f}",
        "help": "Gross regional domestic product, 2024 (Cục Thống kê).",
    },
    "grdp_per_capita_2024_musd": {
        "label": "GRDP per capita (2024)",
        "unit": "million VND / person / year",
        "format": "{:,.0f}",
        "help": "GRDP 2024 divided by the 2025 population - a market-size proxy.",
    },
    "grdp_growth_2025_pct": {
        "label": "GRDP growth (2025)",
        "unit": "%",
        "format": "{:,.2f}",
        "help": "First full year of growth measured on the new 34-province map.",
    },
    "income_musd_per_month": {
        "label": "Average monthly income",
        "unit": "million VND / person / month",
        "format": "{:,.2f}",
        "help": "GSO living-standards survey 2025 where published, otherwise an estimate "
                "from the 2023 baseline (see the Data Manager page).",
    },
    "ebi_2025_score": {
        "label": "E-commerce readiness (EBI 2025)",
        "unit": "index points",
        "format": "{:,.1f}",
        "help": "VECOM E-Business Index, population-weighted to the new provinces.",
    },
    "env_index_0_10": {
        "label": "Business environment (PCI 2025)",
        "unit": "score 0-10",
        "format": "{:,.2f}",
        "help": "Mean of the nine PCI 2.0 component scores.",
    },
    "logistics_score_0_10": {
        "label": "Logistics access",
        "unit": "score 0-10",
        "format": "{:,.1f}",
        "help": "Ports, airports and named industrial clusters (curated layer L7).",
    },
    "enterprises_per_1000_2023": {
        "label": "Enterprises per 1,000 people",
        "unit": "enterprises / 1,000 people",
        "format": "{:,.1f}",
        "help": "VECOM EBI Annex 1, weighted to the new provinces.",
    },
}

# --- derived layers that are computed at run time, not stored as a CSV column ------------
MAI_LAYER_KEY = "mai_fnb"

EXTRA_LAYERS: dict[str, dict] = {
    MAI_LAYER_KEY: {
        "label": "Market Attractiveness (F&B)",
        "short": "MAI · F&B",
        "unit": "index 0-100",
        "format": "{:,.1f}",
        "help": "Weighted index of the six pillars under the F&B / coffee-chain lens "
                "(see the model panel on the right).",
    },
}


_SHORT = {
    "population_2025": "Population",
    "population_density_per_km2": "Density",
    "grdp_2024_billion_vnd": "GRDP",
    "grdp_per_capita_2024_musd": "GRDP / capita",
    "grdp_growth_2025_pct": "Growth",
    "income_musd_per_month": "Income",
    "ebi_2025_score": "E-commerce",
    "env_index_0_10": "PCI",
    "logistics_score_0_10": "Logistics",
    "enterprises_per_1000_2023": "Firm density",
}


def layer_meta(key: str) -> dict:
    """Metadata for a map metric, whether stored in the CSV or derived."""
    meta = dict(LAYERS[key]) if key in LAYERS else dict(EXTRA_LAYERS[key])
    meta.setdefault("short", _SHORT.get(key, meta["label"]))
    return meta


def layer_keys() -> list[str]:
    return list(LAYERS.keys()) + list(EXTRA_LAYERS.keys())


# --- Market Attractiveness Index ---------------------------------------------------------
MAI_PILLARS: dict[str, dict] = {
    "market_size": {"label": "Market size", "col": "population_2025", "log": True},
    "spending_power": {"label": "Spending power", "col": "income_musd_per_month", "log": False},
    "growth": {"label": "Growth momentum", "col": "grdp_growth_2025_pct", "log": False},
    "digital": {"label": "Digital readiness", "col": "ebi_2025_score", "log": False},
    "business_env": {"label": "Business environment", "col": "env_index_0_10", "log": False},
    "logistics": {"label": "Logistics & access", "col": "logistics_score_0_10", "log": False},
}

MAI_PRESETS: dict[str, dict[str, float]] = {
    "F&B / Coffee chain": {
        "market_size": 20, "spending_power": 24, "growth": 10, "digital": 16,
        "business_env": 12, "logistics": 18,
    },
    "FMCG / Consumer goods": {
        "market_size": 30, "spending_power": 20, "growth": 10, "digital": 14,
        "business_env": 12, "logistics": 14,
    },
    "E-commerce / Marketplace": {
        "market_size": 18, "spending_power": 16, "growth": 16, "digital": 32,
        "business_env": 10, "logistics": 8,
    },
    "Manufacturing / Supply chain": {
        "market_size": 14, "spending_power": 10, "growth": 24, "digital": 6,
        "business_env": 22, "logistics": 24,
    },
    "Retail (own stores)": {
        "market_size": 26, "spending_power": 24, "growth": 12, "digital": 10,
        "business_env": 14, "logistics": 14,
    },
    "Balanced / diversified": {
        "market_size": 20, "spending_power": 20, "growth": 15, "digital": 15,
        "business_env": 15, "logistics": 15,
    },
}

# --- colour scale for the choropleth (RGB stops) ----------------------------------------
COLOR_STOPS: list[tuple[float, tuple[int, int, int]]] = [
    (0.00, (33, 102, 172)),
    (0.35, (67, 147, 195)),
    (0.65, (146, 197, 222)),
    (0.85, (254, 224, 139)),
    (1.00, (244, 109, 67)),
]

REGION_COLORS = {
    "Đồng bằng sông Hồng": "#2E86AB",
    "Trung du và miền núi phía Bắc": "#5B8C5A",
    "Bắc Trung Bộ": "#C77D3B",
    "Duyên hải Nam Trung Bộ và Tây Nguyên": "#7B6CA8",
    "Đông Nam Bộ": "#C75146",
    "Đồng bằng sông Cửu Long": "#3F8F87",
}
