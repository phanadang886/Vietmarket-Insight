"""Capture screenshots of the running Streamlit app for the report.

The prototype is a single screen, so every shot is the same page entered through a
deep link (``?province=&ward=&metric=&panel=&mode=``) rather than a different URL
path. Start the app first:  ``python scripts/restart_app.py``

    python -X utf8 scripts/capture_screenshots.py
    python -X utf8 scripts/capture_screenshots.py app_06_ranking   # re-take one shot only
"""
from __future__ import annotations

import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8512"

# label, query string, wait (ms), mode
SHOTS_SPEC: list[tuple[str, str, int, str]] = [
    ("app_01_country", "/", 15000, "viewport"),
    ("app_02_province", "/?province=48&metric=population_2025", 15000, "viewport"),
    ("app_03_ward", "/?province=48&ward=20194", 15000, "viewport"),
    ("app_04_mai_map", "/?metric=mai_fnb&panel=decide", 16000, "viewport"),
    ("app_05_sizing", "/?province=48&panel=decide&mode=sizing", 16000, "viewport"),
    ("app_06_ranking", "/?province=48", 15000, "expander0"),
    ("app_07_data_method", "/?province=48", 15000, "expander3"),
    ("app_08_guide", "/?province=48", 15000, "guide"),
]

EXPANDER_LABELS = [
    "Ranking, comparison",
    "customer insights",
    "Legacy geography",
    "Data & method",
]


def goto(page, path: str, wait: int) -> None:
    page.goto(BASE + path, wait_until="domcontentloaded")
    page.wait_for_timeout(wait)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:  # noqa: BLE001
        pass


def main() -> int:
    only = [a.lower() for a in sys.argv[1:]]
    spec = [s for s in SHOTS_SPEC if not only or s[0].lower() in only]
    failures = 0
    with sync_playwright() as pw:
        browser = None
        for channel in ("msedge", "chrome", None):
            try:
                browser = pw.chromium.launch(channel=channel, headless=True)
                break
            except Exception:  # noqa: BLE001
                continue
        if browser is None:
            print("Could not launch Edge / Chrome.")
            return 1

        ctx = browser.new_context(viewport={"width": 1600, "height": 1100},
                                  device_scale_factor=1.5, locale="vi-VN")
        page = ctx.new_page()
        page.on("pageerror", lambda e: print("  !! page error:", e))

        for label, path, wait, mode in spec:
            print(f"[shot] {label}  {path}")
            try:
                goto(page, path, wait)
                n_exc = page.locator('[data-testid="stException"]').count()
                if n_exc:
                    print(f"  !! {n_exc} Streamlit exception block(s) on the page")
                    failures += 1

                dest = SHOTS / f"{label}.png"
                if mode == "viewport":
                    page.screenshot(path=str(dest))
                elif mode == "guide":
                    page.get_by_role("button", name="Guide").first.click()
                    page.wait_for_timeout(4000)
                    page.screenshot(path=str(dest))
                else:
                    idx = int(mode.replace("expander", ""))
                    page.get_by_text(EXPANDER_LABELS[idx], exact=False).first.click()
                    page.wait_for_timeout(8000)
                    page.locator('[data-testid="stExpander"]').nth(idx).screenshot(
                        path=str(dest))
                print(f"  saved {dest.name} ({dest.stat().st_size / 1024:,.0f} KB)")
            except Exception as exc:  # noqa: BLE001
                failures += 1
                print(f"  !! failed {label}: {type(exc).__name__}: {str(exc)[:160]}")

        ctx.close()
        browser.close()

    print(f"\n{len(spec) - failures}/{len(spec)} screenshots captured.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
