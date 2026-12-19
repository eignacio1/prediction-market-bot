#!/usr/bin/env python3
"""W164.3: start (or report on) the overnight props collection on the box. Box key `props_collect_nfl_2025` / `props_collect_nba_2025_26`.

A box key has a 900 s ssh limit, so this does not collect in the foreground: it starts ONE detached systemd service
(MemoryMax 250M, MemorySwapMax 0, nice 10, unit name per job, so a second launch finds it active and only reports) running
12_EXPLORATORY/props_collect/collect.py, which loops resumable chunks (<= 55 min each) until the job is done or 16:00Z, whichever is first.
Refuses to START outside 07Z-16Z (the 16Z-04Z blackout plus 04Z-07Z, the evening memory gate's last hours). Always prints the job's status file so the key's result file is the progress report.
Public Kalshi GETs only; writes only 12_EXPLORATORY/props_collect/out/. No order, no stake.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "12_EXPLORATORY" / "props_collect" / "out"
JOBS = {"nfl_2025": "nfl", "nba_2025_26": "nba"}      # job -> sport
MEMORY_MAX = "250M"
CHUNK_S = 3300                                         # 55 min: a chunk never exceeds the 60-minute rule


def in_blackout(now: datetime) -> bool:
    return not (7 <= now.hour < 16)      # 16Z-04Z is the rule; 04Z-07Z also kept clear for the evening memory gate (W163.4)


def unit_name(job: str) -> str:
    return "props-collect-" + job.replace("_", "-")


def command(job: str) -> list:
    sport = JOBS[job]
    return ["systemd-run", "-q", "--collect", f"--unit={unit_name(job)}", "-p", f"MemoryMax={MEMORY_MAX}", "-p", "MemorySwapMax=0",
            "-p", f"WorkingDirectory={ROOT}", "nice", "-n", "10", str(ROOT / "venv" / "bin" / "python"),
            "12_EXPLORATORY/props_collect/collect.py", "--sport", sport, "--until-utc", "16:00", "--chunk-s", str(CHUNK_S)]


def is_active(job: str, runner=subprocess.run) -> bool:
    r = runner(["systemctl", "is-active", unit_name(job)], capture_output=True, text=True)
    return (r.stdout or "").strip() in ("active", "activating")


def status(job: str) -> str:
    p = OUT / f"status_{JOBS[job]}.json"
    return p.read_text() if p.exists() else "no status file yet (nothing collected)"  # ledger-read-ok: a ~1 KB status json the collector writes


def launch(job: str, now: datetime | None = None, runner=subprocess.run) -> str:
    now = now or datetime.now(timezone.utc)
    if job not in JOBS:
        return f"unknown job {job}"
    if is_active(job, runner):
        return f"RUNNING (unit {unit_name(job)} is active; nothing started)\n" + status(job)
    sp = JOBS[job]
    if (OUT / f"status_{sp}.json").exists() and json.loads(status(job)).get("state") == "done":
        return "DONE (collection reports done; nothing started)\n" + status(job)
    if in_blackout(now):
        return f"BLACKOUT ({now:%H:%MZ} is inside 16Z-04Z; nothing started)\n" + status(job)
    r = runner(command(job), capture_output=True, text=True)
    return f"STARTED rc={r.returncode} unit {unit_name(job)} {(r.stderr or '').strip()}\n" + status(job)


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 2 or a[0] != "launch":
        print("usage: props_collect_launch.py launch <job>"); return 2
    print(launch(a[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
