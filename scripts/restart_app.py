"""Restart the local Streamlit server on port 8512."""
from __future__ import annotations

import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
PORT = "8512"

# stop a previous instance
subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
     "Where-Object { $_.CommandLine -like '*streamlit*' } | "
     "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
    check=False,
)
time.sleep(3)

log = open(ROOT / "data" / "raw" / "streamlit.log", "w", encoding="utf-8")
proc = subprocess.Popen(
    [sys.executable, "-X", "utf8", "-m", "streamlit", "run", "app.py",
     "--server.port", PORT, "--server.headless", "true"],
    cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT,
)
print(f"started streamlit pid={proc.pid} on port {PORT}")
time.sleep(12)
print((ROOT / "data" / "raw" / "streamlit.log").read_text(encoding="utf-8", errors="replace")[-800:])
