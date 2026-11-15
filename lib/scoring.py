"""Scoring models: Market Attractiveness Index and TAM / SAM / SOM."""
from __future__ import annotations

import math

import pandas as pd

from . import config as C


def _norm_series(s: pd.Series, log: bool = False) -> pd.Series:
    v = pd.to_numeric(s, errors="coerce")
    if log:
        v = v.map(lambda x: math.log10(x) if pd.notna(x) and x > 0 else None)
    vmin, vmax = v.min(), v.max()
    if pd.isna(vmin) or pd.isna(vmax) or vmax == vmin:
        return pd.Series(50.0, index=s.index)
    return ((v - vmin) / (vmax - vmin) * 100).fillna(0).round(2)


def compute_mai(df: pd.DataFrame, weights: dict[str, float]) -> pd.DataFrame:
    """Attach `mai` (0-100) and the per-pillar sub-scores to a province table."""
    out = df.copy()
    total = sum(weights.get(k, 0) for k in C.MAI_PILLARS) or 1
    score = pd.Series(0.0, index=out.index)
    for pillar, meta in C.MAI_PILLARS.items():
        w = weights.get(pillar, 0)
        sub = _norm_series(out[meta["col"]], log=meta["log"])
        out[f"mai_{pillar}"] = sub
        score = score + sub * w
    out["mai"] = (score / total).round(1)
    out["mai_rank"] = out["mai"].rank(ascending=False, method="min").astype(int)
    return out.sort_values("mai", ascending=False).reset_index(drop=True)


def tam_sam_som(
    population: int,
    target_age_share: float,
    urban_share: float,
    chain_reachable_share: float,
    consumption_frequency_per_week: float,
    avg_ticket_vnd: float,
    operating_weeks: float = 50.0,
) -> dict:
    """Top-down market sizing for a single-store-brand F&B entry.

    TAM  = population of the province x the share of people in the target age band
    SAM  = TAM x urban share x share realistically reachable by the format
    SOM  = SAM x annual purchase frequency x average ticket (one year of demand)
    """
    tam_people = population * target_age_share
    sam_people = tam_people * urban_share * chain_reachable_share
    visits_per_person_year = consumption_frequency_per_week * operating_weeks
    som_vnd = sam_people * visits_per_person_year * avg_ticket_vnd
    return {
        "tam_people": tam_people,
        "sam_people": sam_people,
        "som_people_per_year": sam_people * visits_per_person_year,
        "som_revenue_vnd_year": som_vnd,
        "som_revenue_usd_year": som_vnd / 25_000,
        "stores_at_1m_usd": som_vnd / 1_000_000 / 25_000 if som_vnd else 0,
    }


def fmt_vnd(v: float) -> str:
    if v >= 1_000_000_000:
        return f"{v/1_000_000_000:,.1f} bn VND"
    if v >= 1_000_000:
        return f"{v/1_000_000:,.1f} m VND"
    return f"{v:,.0f} VND"
