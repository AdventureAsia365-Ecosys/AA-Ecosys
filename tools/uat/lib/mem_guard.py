"""RAM check before a speech model loads (AA-1425, S313 lesson 267). VieNeu v3 Turbo took about 5.5 GB while it
generated; next to the editor and the agent the WSL machine (about 10 GB) ran out of memory and every lane died (S279).
One model at a time, and only with 6 GiB available. UAT_TTS_MIN_GIB changes the floor for one run (a smaller model).
Stdlib only: the TTS scripts run with `python -I` in their own venvs."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

MIN_AVAILABLE_GIB = 6.0
MEMINFO = Path("/proc/meminfo")


def available_gib(meminfo: Path = MEMINFO) -> float | None:
    """MemAvailable in GiB, or None when it cannot be read (not Linux)."""
    try:
        m = re.search(r"^MemAvailable:\s+(\d+) kB", meminfo.read_text(encoding="ascii", errors="replace"), re.M)
    except OSError:
        return None
    return int(m.group(1)) / 1024 / 1024 if m else None


def require_memory(model: str, meminfo: Path = MEMINFO) -> None:
    """Exit (code 4, as the RAM guard of dryrun.cjs) when less than the floor is available."""
    floor = float(os.environ.get("UAT_TTS_MIN_GIB") or MIN_AVAILABLE_GIB)
    free = available_gib(meminfo)
    if free is not None and free < floor:
        print(f"STOP: {free:.1f} GiB RAM available, {model} needs {floor:g} GiB free first (free -m): stop other heavy "
              "work and generate one voice at a time", file=sys.stderr)
        raise SystemExit(4)
