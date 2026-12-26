#!/usr/bin/env python3
"""W182.5: install, read back and remove the nightly parlay log. Runs ON the box via scripts/box_tasks.py, and only when the operator approves
``parlay_log_install`` by name. Same mechanics as scripts/w181_5_near_start_install.py: the 280 MB memory gate from the box's own minute
samples first, then the surface budget probe (which holds the disk gate, GG-2049), crontab backup-or-abort, one BEGIN/END block.

Usage: parlay_log_install.py <install|uninstall|readback>
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import w181_5_near_start_install as near  # noqa: E402

base = near.base
TARGET = {"conf": "cron.parlay_log", "script": "scripts/run_parlay_log.py", "tag": "W182.5 PARLAY LOG",
          "log": "logs/parlay_log.log", "stores": ("exp_output/PARLAY_LOG",)}


def main(argv, now=None, sample_log=ROOT / "logs" / "mem_sample.log", **seams) -> int:
    action = argv[0] if len(argv) == 1 else ""
    if action not in ("install", "uninstall", "readback"):
        print(__doc__)
        return 2
    if action == "install":
        red = near.memory_red(Path(sample_log), now or datetime.now(timezone.utc))
        if red:
            print("REFUSED: memory gate is red -- %s; nothing installed" % red)
            return 0
    return getattr(base, action)(TARGET, **seams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
