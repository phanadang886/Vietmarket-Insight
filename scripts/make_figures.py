"""Render the static figures used in the report (docs/figures/*.png).

The figures are produced straight from the same data layer the app uses, so the
report and the prototype can never drift apart.
"""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon

import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib import config as C  # noqa: E402
from lib.scoring import compute_mai  # noqa: E402

DATA = ROOT / "data"
FIGS = ROOT / "docs" / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#98A2B3",
    "axes.labelcolor": "#344054",
    "text.color": "#101828",
    "xtick.color": "#475467",
    "ytick.color": "#475467",
    "axes.titlesize": 13,
    "figure.dpi": 150,
})

BLUE = "#1B7FA8"
DEEP = "#0F4C81"
ORANGE = "#F16D4A"
GREY = "#98A2B3"

df = pd.read_csv(C.PROVINCES_CSV, dtype={"code": str})
df["code"] = df["code"].str.zfill(2)
geo = json.loads(C.PROVINCES_GEOJSON.read_text(encoding="utf-8"))


def rings(geom: dict) -> list[list]:
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    if gtype == "Polygon":
        return coords
    if gtype == "MultiPolygon":
        out = []
        for poly in coords:
            out.extend(poly)
        return out
    return []


def draw_map(ax, values: dict[str, float], cmap_name: str = "YlGnBu",
             vmin: float | None = None, vmax: float | None = None,
             label: str = "", highlight: list[str] | None = None,
             legend_title: str = "") -> None:
    import matplotlib as mpl

    cmap = mpl.colormaps[cmap_name]
    vals = [v for v in values.values() if v is not None and v == v]
    lo = min(vals) if vmin is None else vmin
    hi = max(vals) if vmax is None else vmax
    hi = hi if hi > lo else lo + 1
    norm = mpl.colors.Normalize(vmin=lo, vmax=hi)
    for feat in geo["features"]:
        code = str(feat["properties"].get("code", "")).zfill(2)
        v = values.get(code)
        color = cmap(norm(v)) if v is not None else "#EEEEEE"
        for ring in rings(feat["geometry"]):
            if len(ring) < 3:
                continue
            ax.add_patch(MplPolygon(ring, closed=True, facecolor=color,
                                     edgecolor="#FFFFFF", linewidth=0.7, zorder=2))
    ax.set_xlim(100.9, 110.0)
    ax.set_ylim(8.3, 23.5)
    ax.set_aspect(1 / 0.961)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    cb = ax.figure.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.045, pad=0.06,
                            aspect=32)
    cb.outline.set_visible(False)
    cb.set_label(legend_title or label, fontsize=8.5, color="#475467")
    cb.ax.tick_params(labelsize=7, colors="#475467", length=0)
    if highlight:
        offsets = {"01": (0, 8), "79": (0, -10), "48": (0, 10), "31": (6, 4), "22": (0, 8)}
        for feat in geo["features"]:
            code = str(feat["properties"].get("code", "")).zfill(2)
            if code in highlight:
                for ring in rings(feat["geometry"]):
                    if len(ring) < 3:
                        continue
                    ax.add_patch(MplPolygon(ring, closed=True, facecolor="none",
                                             edgecolor="#D92D20", linewidth=1.8, zorder=3))
                c = feat["properties"].get("centroid")
                if c:
                    dx, dy = offsets.get(code, (0, 6))
                    ax.annotate(
                        feat["properties"].get("name", ""), (c[0], c[1]),
                        textcoords="offset points", xytext=(dx, dy),
                        fontsize=7, color="#D92D20", ha="center", zorder=4,
                        fontweight="bold",
                        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.78),
                    )


def add_centroids() -> None:
    """Attach a representative label anchor (centroid of the largest ring) to each province."""
    for feat in geo["features"]:
        best, best_area = None, -1
        for ring in rings(feat["geometry"]):
            if len(ring) < 3:
                continue
            xs = [p[0] for p in ring]
            ys = [p[1] for p in ring]
            area = (max(xs) - min(xs)) * (max(ys) - min(ys))
            if area > best_area:
                best_area, best = area, ring
        if best:
            xs = [p[0] for p in best]
            ys = [p[1] for p in best]
            feat["properties"]["centroid"] = [sum(xs) / len(xs), sum(ys) / len(ys)]


add_centroids()


# ---------------------------------------------------------------- 1. population
def fig_population() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 9.4))
    draw_map(ax, df.set_index("code")["population_2025"].to_dict(), "YlGnBu",
             legend_title="People (2025)")
    ax.set_title("Figure 1 — Population by province-level unit, 2025\n"
                 "34 units on the post-2025 administrative map (Resolution 202/2025/QH15)",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig01_population.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 2. digital readiness
def fig_digital() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 9.4))
    draw_map(ax, df.set_index("code")["ebi_2025_score"].to_dict(), "Purples",
             legend_title="EBI 2025 index points")
    ax.set_title("Figure 2 — E-commerce readiness (EBI 2025)\n"
                 "Hanoi 74.7 and HCMC 73.5 versus a national average of 9.3 — the digital gap",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig02_ecommerce_readiness.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 3. growth
def fig_growth() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 9.4))
    draw_map(ax, df.set_index("code")["grdp_growth_2025_pct"].to_dict(), "YlOrRd",
             legend_title="GRDP growth 2025 (%)")
    ax.set_title("Figure 3 — GRDP growth in 2025, the first full year on the new 34-unit map\n"
                 "Quang Ninh +11.89%, Hai Phong +11.81%, Ninh Binh +10.65%",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig03_growth.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 4. income
def fig_income() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 9.4))
    draw_map(ax, df.set_index("code")["income_musd_per_month"].to_dict(), "OrRd",
             legend_title="Million VND / person / month")
    ax.set_title("Figure 4 — Average monthly income per person, 2025\n"
                 "GSO living-standards survey; estimated where the province was not published",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig04_income.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 5. MAI
def fig_mai() -> None:
    scored = compute_mai(df, C.MAI_PRESETS["F&B / Coffee chain"])
    top5 = scored.head(5)["code"].tolist()
    fig, ax = plt.subplots(figsize=(7.4, 9.4))
    draw_map(ax, scored.set_index("code")["mai"].to_dict(), "Oranges",
             legend_title="Market Attractiveness Index (0-100)",
             highlight=top5)
    ax.set_title("Figure 5 — Market Attractiveness Index, F&B / coffee lens\n"
                 "Orange outline = the five recommended entry provinces",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig05_mai_fnb.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    scored.to_csv(DATA / "mai_fnb_lens.csv", index=False, encoding="utf-8-sig")


# ---------------------------------------------------------------- 6. scatter
def fig_scatter() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 6.0))
    for region, g in df.groupby("region"):
        ax.scatter(g["income_musd_per_month"], g["grdp_growth_2025_pct"],
                   s=g["population_2025"] / 1800, alpha=0.72,
                   color=C.REGION_COLORS.get(region, GREY), label=region,
                   edgecolor="white", linewidth=1.1)
    for _, r in df.nlargest(8, "grdp_growth_2025_pct").iterrows():
        ax.annotate(r["name"], (r["income_musd_per_month"], r["grdp_growth_2025_pct"]),
                    textcoords="offset points", xytext=(6, 6), fontsize=7.4, color="#344054")
    ax.set_xlabel("Average monthly income (million VND, 2025)")
    ax.set_ylabel("GRDP growth 2025 (%)")
    ax.set_title("Figure 6 — Where growth and purchasing power meet\n"
                 "Bubble area = population; colour = socio-economic region",
                 loc="left", pad=12)
    ax.grid(alpha=0.25, linestyle=":")
    ax.legend(fontsize=7.6, frameon=False, loc="upper right", title="Region", title_fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGS / "fig06_growth_vs_purchasing_power.png", bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 7. radar
def fig_radar() -> None:
    import numpy as np

    labels = ["Market size", "Spending power", "Growth", "Digital readiness",
              "Business environment", "Logistics access"]
    scored = compute_mai(df, C.MAI_PRESETS["F&B / Coffee chain"])
    picked = ["TP. Hồ Chí Minh", "Hà Nội", "Đà Nẵng", "Hải Phòng"]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]
    fig, ax = plt.subplots(figsize=(7.4, 6.2), subplot_kw={"polar": True})
    colors = ["#0F4C81", "#1B7FA8", "#F16D4A", "#2FB0A8"]
    for (name, color) in zip(picked, colors):
        r = scored[scored["name"] == name]
        if not len(r):
            continue
        row = r.iloc[0]
        vals = [row[f"mai_{k}"] for k in C.MAI_PILLARS] + [row[f"mai_{list(C.MAI_PILLARS)[0]}"]]
        vals = vals[:len(labels)] + [vals[0]]
        ax.plot(angles, vals, linewidth=2, label=name, color=color)
        ax.fill(angles, vals, alpha=0.13, color=color)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 100)
    ax.set_yticklabels([])
    ax.set_title("Figure 7 — Market Attractiveness profile of four candidate cities\n"
                 "(equal-weight normalisation, F&B lens)", loc="left", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.28, 1.12), fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(FIGS / "fig07_radar_candidates.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 8. ward drill-down
def fig_ward_drilldown() -> None:
    code = "48"
    wgeo = json.loads((C.WARD_GEOJSON_DIR / f"{code}.geojson").read_text(encoding="utf-8"))
    w = pd.read_csv(C.WARDS_CSV, dtype={"code": str, "province_code": str})
    w = w[w["province_code"] == code]
    values = w.set_index("code")["areaKm2"].to_dict()
    import matplotlib as mpl

    cmap = mpl.colormaps["YlOrBr"]
    vals = [v for v in values.values() if v == v]
    norm = mpl.colors.Normalize(vmin=min(vals), vmax=max(vals))
    fig, ax = plt.subplots(figsize=(7.4, 8.2))
    for feat in wgeo["features"]:
        c = str(feat["properties"].get("code", ""))
        v = values.get(c)
        color = cmap(norm(v)) if v is not None else "#EEEEEE"
        for ring in rings(feat["geometry"]):
            if len(ring) >= 3:
                ax.add_patch(MplPolygon(ring, closed=True, facecolor=color,
                                         edgecolor="#FFFFFF", linewidth=0.4))
    ax.set_xlim(107.0, 108.6)
    ax.set_ylim(15.35, 16.35)
    ax.set_aspect(1 / 0.94)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap); sm.set_array([])
    cb = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.015)
    cb.outline.set_visible(False)
    cb.set_label("Ward area (km²)", fontsize=8)
    cb.ax.tick_params(labelsize=7, colors="#475467", length=0)
    ax.set_title("Figure 8 — Ward-level drill-down: 94 communes / wards of Da Nang\n"
                 "the third level of the data hierarchy (country → province → ward)",
                 loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig08_ward_drilldown_da_nang.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 9. layer stack
def fig_layer_stack() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.axis("off")
    boxes = [
        ("COUNTRY", "Vietnam\n102.35 m people · 331,326 km²\nGDP ≈ 514 bn USD (2025)",
         DEEP, (0.02, 0.36, 0.96, 0.42)),
        ("PROVINCE — 34 units", "Population · density · GRDP · income · growth · "
         "EBI · PCI · logistics\n+ 63→34 legacy mapping", BLUE, (0.06, 0.06, 0.88, 0.26)),
        ("WARD / COMMUNE — 3,321 units", "Boundary · type (phường / xã / đặc khu) · area · "
         "postal code\ndrill-down target for site selection", "#2FB0A8", (0.10, 0.00, 0.80, 0.0)),
    ]
    for title, body, color, (x, y, w, h) in boxes:
        rect = plt.Rectangle((x, y), w, h, transform=ax.transAxes, facecolor=color,
                             edgecolor="none", alpha=0.92, zorder=2)
        ax.add_patch(rect)
        ax.text(x + 0.02, y + h - 0.05, title, transform=ax.transAxes, color="white",
                fontsize=10.5, fontweight="bold", va="top", zorder=3)
        ax.text(x + 0.02, y + h - 0.11, body, transform=ax.transAxes, color="white",
                fontsize=8.4, va="top", zorder=3)
    ax.text(0.5, 0.99, "Figure 9 — The three-level data hierarchy",
            transform=ax.transAxes, fontsize=13, color="#101828", va="top")
    fig.savefig(FIGS / "fig09_layer_stack.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    fig_population(); print("  fig01")
    fig_digital(); print("  fig02")
    fig_growth(); print("  fig03")
    fig_income(); print("  fig04")
    fig_mai(); print("  fig05")
    fig_scatter(); print("  fig06")
    fig_radar(); print("  fig07")
    fig_ward_drilldown(); print("  fig08")
    fig_layer_stack(); print("  fig09")
    print(f"figures written to {FIGS}")


if __name__ == "__main__":
    main()
