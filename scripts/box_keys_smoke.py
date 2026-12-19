#!/usr/bin/env python3
"""W165.3 stretch: one request shows which of the 04Z chain's box keys are dead.

Runs each key in SMOKE (the keys that exist to produce numbers for the window) for SMOKE_S seconds under its own allowlisted command
(``scripts/box_tasks.py`` TASKS, the very string the key runs) and prints one row per key: exit code, what it means, stdout / stderr bytes,
seconds, and the last stderr / stdout line. A key that is alive but long prints 124 (cut by this script's timeout, not a failure of the key);
137 is a SIGKILL (the key's memory scope: out of memory); 255 / 1 / anything else is dead and the last line says why. Read-only apart from
the caches the keys themselves write under fenced exploratory dirs. Run outside 16Z-04Z.

  python3 scripts/box_keys_smoke.py [--seconds 25] [--keys a,b]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

SMOKE = ("board_draws_nba_dry", "board_draws_nfl_dry", "board_draws_nhl_dry", "board_anchor_accept_nba", "board_anchor_accept_nfl",
         "props_parlays_score_read")
MEANING = {0: "done", 124: "alive at the cut (not a failure)", 137: "SIGKILL: out of memory in the key's scope", 143: "SIGTERM"}


def classify(rc: int) -> str:
    return MEANING.get(rc, "DEAD (exit %d)" % rc)


def run_key(name: str, cmd: str, seconds: float, runner=subprocess.run) -> dict:
    t0 = time.time()
    argv = ["timeout", "-s", "TERM", str(int(seconds)), "bash", "-c", cmd] if shutil.which("timeout") else ["bash", "-c", cmd]
    try:
        r = runner(argv, cwd=ROOT, capture_output=True, text=True, timeout=seconds + 30, stdin=subprocess.DEVNULL)
        rc, out, err = r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired as e:
        rc, out, err = 124, (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "[smoke] hard timeout"
    last = next((ln for ln in reversed((err + "\n" + out).splitlines()) if ln.strip()), "")
    return dict(key=name, rc=rc, meaning=classify(rc), stdout_bytes=len(out.encode()), stderr_bytes=len(err.encode()), seconds=round(time.time() - t0, 1), last=last[:200])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=25)
    ap.add_argument("--keys", default=",".join(SMOKE))
    a = ap.parse_args(argv)
    import box_tasks as BT
    keys = [k.strip() for k in a.keys.split(",") if k.strip()]
    unknown = [k for k in keys if k not in BT.TASKS or k not in SMOKE]
    if unknown:
        print(f"refused: not in the smoke list: {unknown}")
        return 2
    rows = [run_key(k, BT.TASKS[k], a.seconds) for k in keys]
    print("key | exit | meaning | stdout_bytes | stderr_bytes | seconds | last line")
    for r in rows:
        print(f"{r['key']} | {r['rc']} | {r['meaning']} | {r['stdout_bytes']} | {r['stderr_bytes']} | {r['seconds']} | {r['last']}")
    dead = [r["key"] for r in rows if r["rc"] not in (0, 124)]
    print(f"\nSMOKE: {len(rows) - len(dead)} of {len(rows)} keys alive; dead: {dead or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
