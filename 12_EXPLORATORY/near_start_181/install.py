#!/usr/bin/env python3
"""W181.5: install, read back and remove the near-start board line. Runs ON the box via scripts/box_tasks.py, and only when the operator
approves ``board_near_start_install`` by name. Same mechanics as scripts/w178_4_cron_install.py (budget probe, crontab backup-or-abort, one
BEGIN/END block, no other line touched), with one more refusal first: the 280 MB memory gate, read from the box's own minute samples.

Usage: install.py <install|uninstall|readback>
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import w178_4_cron_install as base  # noqa: E402

GATE_MB = 280
TARGET = {"conf": "cron.board_near_start", "script": "scripts/run_board_near_start.py", "tag": "W181.5 BOARD NEAR START",
          "log": "logs/board_near_start.log", "stores": ("exp_output/BOARD_NEAR",)}


def memory_red(path: Path, now: datetime) -> str:
    """"" when every minute sample of the last 24 hours had GATE_MB or more available; otherwise why not. No samples is red."""
    since = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    low, n = None, 0
    if path.exists():
        with path.open(errors="replace") as f:
            for line in f:                                     # "<ts> <MemAvailable MB> ..."; streamed
                parts = line.split()
                if len(parts) > 1 and parts[0] >= since:
                    try:
                        mb = float(parts[1])
                    except ValueError:
                        continue
                    if mb >= 0:
                        n += 1
                        low = (mb, parts[0]) if low is None or mb < low[0] else low
    if n < 1200:
        return f"only {n} memory samples in the last 24 hours (need 1200)"
    return "" if low[0] >= GATE_MB else f"low of {low[0]:.0f} MB at {low[1]}, gate {GATE_MB} MB"


def main(argv, now=None, sample_log=ROOT / "logs" / "mem_sample.log", **seams) -> int:
    action = argv[0] if len(argv) == 1 else ""
    if action not in ("install", "uninstall", "readback"):
        print(__doc__)
        return 2
    if action == "install":
        red = memory_red(Path(sample_log), now or datetime.now(timezone.utc))
        if red:
            print("REFUSED: memory gate is red -- %s; nothing installed" % red)
            return 0
    return getattr(base, action)(TARGET, **seams)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
