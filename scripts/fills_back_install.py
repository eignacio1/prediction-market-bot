#!/usr/bin/env python3
"""W183.6: install, read back and remove the nightly demo fill line. Runs ON the box via scripts/box_tasks.py, and only when the
operator approves ``fills_back_install`` by name. Same mechanics as scripts/parlay_log_install.py (memory gate, then the surface
budget probe, crontab backup-or-abort, one BEGIN/END block).

Usage: fills_back_install.py <install|uninstall|readback>
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import parlay_log_install as par  # noqa: E402

base = par.base
TARGET = {"conf": "cron.fills_back", "script": "scripts/run_fills_back_nightly.py", "tag": "W183.6 FILLS BACK",
          "log": "logs/fills_back.log", "stores": ("logs/fills_back",)}


def main(argv, **seams) -> int:
    was, par.TARGET = par.TARGET, TARGET
    try:
        return par.main(argv, **seams)
    finally:
        par.TARGET = was


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
