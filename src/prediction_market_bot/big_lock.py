"""W163.4: one shared lock for the box's biggest jobs, taken BEFORE their heavy imports so a waiting process stays ~10 MB.

Why: the 00Z-07Z free-memory gate (>= 280 MB on a ~960 MB box) failed because two >120 MB jobs ran at once (nba_combo_shadow 146-381 MB with
run_pregame_shadow / player_points / ride_board / pytest). The jobs are cron-started with their own per-job locks, which never stop two DIFFERENT
jobs overlapping; this does, without touching the crontab (it ships with the code, no install).

``acquire(name)`` waits up to ``wait_s`` for /tmp/pm_big.lock (polling, stdlib only). On timeout it RUNS ANYWAY and prints one BIG_LOCK_TIMEOUT line:
a logging arm is never dropped to save memory.

W165.4: a timeout used to start the job even with the holder still resident (the 12-19 01Z hour: run_pregame 214 MB + NHL staked 160 MB, 218 MB free).
Now, at the timeout, if /proc/meminfo says MemAvailable is below ``room_mb`` (PM_BIG_LOCK_ROOM_MB, default 500 = the 280 MB gate floor + a typical job),
the waiter keeps waiting up to ``extra_wait_s`` more (default 300 s) for the lock or for room, and only then runs anyway. Room at the timeout runs at once. Off with PM_BIG_LOCK=off. The fd lives until the process exits (the kernel releases the lock).
Stdlib only, so importing it costs nothing next to numpy/pandas.
"""
from __future__ import annotations

import json
import os
import sys
import time

LOCK_PATH = os.environ.get("PM_BIG_LOCK_PATH", "/tmp/pm_big.lock")
_HELD = []   # keep the fd referenced for the life of the process


def _mem_available_mb() -> float | None:
    """MemAvailable from /proc/meminfo in MB; None where it does not exist (macOS) or cannot be read."""
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / 1024.0
    except (OSError, ValueError, IndexError):
        pass
    return None


def acquire(name: str, wait_s: float = 240.0, poll_s: float = 1.0, path: str | None = None,
            room_mb: float | None = None, extra_wait_s: float = 300.0) -> str:
    """Returns "off" | "free" (got it at once) | "waited" (got it after a wait) | "timeout" (ran without it) | "nolock" (no fcntl)."""
    if os.environ.get("PM_BIG_LOCK", "on").strip().lower() in ("off", "0", "false"):
        return "off"
    try:
        import fcntl
    except ImportError:   # not Linux/macOS: nothing to lock with
        return "nolock"
    fd = os.open(path or LOCK_PATH, os.O_CREAT | os.O_RDWR, 0o666)
    if room_mb is None:
        try:
            room_mb = float(os.environ.get("PM_BIG_LOCK_ROOM_MB", "500"))
        except ValueError:
            room_mb = 500.0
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
            elapsed = time.monotonic() - t0
            if elapsed >= wait_s:
                free = _mem_available_mb()
                if free is None or free >= room_mb or elapsed >= wait_s + extra_wait_s:
                    os.close(fd)
                    print(json.dumps({"event": "BIG_LOCK_TIMEOUT", "runner": name, "waited_s": round(elapsed, 1),
                                      "mem_available_mb": None if free is None else round(free),
                                      "note": "ran without the lock; the row is not dropped"}), file=sys.stderr)
                    return "timeout"
            time.sleep(poll_s)
