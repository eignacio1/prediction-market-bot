"""W163.4: one shared lock for the box's biggest jobs, taken BEFORE their heavy imports so a waiting process stays ~10 MB.

Why: the 00Z-07Z free-memory gate (>= 280 MB on a ~960 MB box) failed because two >120 MB jobs ran at once (nba_combo_shadow 146-381 MB with
run_pregame_shadow / player_points / ride_board / pytest). The jobs are cron-started with their own per-job locks, which never stop two DIFFERENT
jobs overlapping; this does, without touching the crontab (it ships with the code, no install).

``acquire(name)`` waits up to ``wait_s`` for /tmp/pm_big.lock (polling, stdlib only). On timeout it RUNS ANYWAY and prints one BIG_LOCK_TIMEOUT line:
a logging arm is never dropped to save memory. Off with PM_BIG_LOCK=off. The fd lives until the process exits (the kernel releases the lock).
Stdlib only, so importing it costs nothing next to numpy/pandas.
"""
from __future__ import annotations

import json
import os
import sys
import time

LOCK_PATH = os.environ.get("PM_BIG_LOCK_PATH", "/tmp/pm_big.lock")
_HELD = []   # keep the fd referenced for the life of the process


def acquire(name: str, wait_s: float = 240.0, poll_s: float = 1.0, path: str | None = None) -> str:
    """Returns "off" | "free" (got it at once) | "waited" (got it after a wait) | "timeout" (ran without it) | "nolock" (no fcntl)."""
    if os.environ.get("PM_BIG_LOCK", "on").strip().lower() in ("off", "0", "false"):
        return "off"
    try:
        import fcntl
    except ImportError:   # not Linux/macOS: nothing to lock with
        return "nolock"
    fd = os.open(path or LOCK_PATH, os.O_CREAT | os.O_RDWR, 0o666)
    t0 = time.monotonic()
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _HELD.append(fd)
            waited = time.monotonic() - t0
            if waited >= poll_s:
                print(json.dumps({"event": "BIG_LOCK_WAITED", "runner": name, "waited_s": round(waited, 1)}), file=sys.stderr)
            return "waited" if waited >= poll_s else "free"
        except OSError:
            if time.monotonic() - t0 >= wait_s:
                os.close(fd)
                print(json.dumps({"event": "BIG_LOCK_TIMEOUT", "runner": name, "waited_s": round(time.monotonic() - t0, 1),
                                  "note": "ran without the lock; the row is not dropped"}), file=sys.stderr)
                return "timeout"
            time.sleep(poll_s)
