"""Headless smoke test for the single-screen explorer.

The app is now one script, so instead of walking pages we walk *states*: the
same script is executed once per level of the drill-down, once per panel mode
and once for the derived MAI layer. Any exception anywhere fails the gate.
"""
from __future__ import annotations

import pathlib
import sys

from streamlit.testing.v1 import AppTest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"

# (label, session-state overrides)
SCENARIOS: list[tuple[str, dict]] = [
    ("country · default metric", {}),
    ("country · MAI layer", {"vm_metric": "mai_fnb"}),
    ("province · Đà Nẵng (48)", {"vm_level": "province", "vm_province": "48"}),
    ("ward · Hải Vân (20194)", {"vm_level": "ward", "vm_province": "48", "vm_ward": "20194"}),
    ("province · Hà Nội + Decide panel",
     {"vm_level": "province", "vm_province": "01", "vm_panel_mode": "🎯 Decide"}),
    ("province · TP.HCM + Export panel",
     {"vm_level": "province", "vm_province": "79", "vm_panel_mode": "🎯 Decide",
      "vm_decide_mode": "Export"}),
]


def run(label: str, overrides: dict) -> int:
    print(f"\n=== {label}")
    try:
        at = AppTest.from_file(str(APP), default_timeout=240)
        for k, v in overrides.items():
            at.session_state[k] = v
        at.run()
    except Exception as exc:  # noqa: BLE001
        print(f"  !! CRASH while loading: {type(exc).__name__}: {exc}")
        import traceback

        traceback.print_exc()
        return 1

    failures = 0
    if at.exception:
        for e in at.exception:
            failures += 1
            print(f"  !! EXCEPTION: {e.value}")
            print("     " + "\n     ".join(str(e.stack_trace).splitlines()[-25:]))

    print(f"  ok: markdown={len(at.markdown)} | dataframes={len(at.dataframe)} "
          f"| selectboxes={len(at.selectbox)} | errors={failures}")
    return failures


def main() -> int:
    if not APP.exists():
        print(f"missing {APP}")
        return 1
    total = 0
    for label, overrides in SCENARIOS:
        total += run(label, overrides)
    print(f"\nTOTAL EXCEPTIONS: {total}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
