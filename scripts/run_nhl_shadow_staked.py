"""W68.2: NHL shadow eval + ADR-0072 demo flat stakes. Thin wrapper: the shadow row is written first by
nhl_shadow_eval and never altered; staking runs afterwards via the shared hook (demo-only guard inside).
Kept separate so nhl_shadow_eval.py stays free of any order-code import (tests/test_nhl_shadow_safety.py)."""
from __future__ import annotations

if __name__ == "__main__":   # W163.4: one big job at a time on the 1 GB box; taken before the heavy imports below, so a waiter stays small
    from prediction_market_bot.big_lock import acquire as _big_lock
    _big_lock("nhl_staked")

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import nhl_shadow_eval as ev  # noqa: E402
from prediction_market_bot.c5_execution.shadow_flat_stake import make_on_row  # noqa: E402


def make_adapter():
    from prediction_market_bot.c5_execution.kalshi_client import KalshiMarketClient
    from prediction_market_bot.c5_execution.venue_adapter import KalshiVenueAdapter
    try:
        return KalshiVenueAdapter.from_env()
    except Exception:
        return KalshiVenueAdapter(KalshiMarketClient("public-read-only-no-auth"))


def router_hook(root: Path):
    """W115.3 (GG-1940): NHL rows were written with no router decision, so the arm path logged every one 'unrouted'
    (5,513 skips on the box). The same hook the runner uses, injected here so nhl_shadow_eval imports no router code."""
    from prediction_market_bot.decision_trees.shadow_route import hook_for
    return hook_for(lambda r: ev.cell_path(root, r["market_type"], r["band"]))


LOCK_PATH = "/tmp/run_nhl_shadow_staked.lock"   # one lock for every band: T1 / T2 / T3 share the box's memory, not just their own slot


def _acquire_instance_lock(argv):
    """W152.1 (1b): one runner at a time. Returns the open lock file (hold it until main returns), or None when another instance holds it:
    the caller exits 0 after one counted line in logs/t3_skips.jsonl (scripts/box_memory_read.py counts that file by ``runner``).
    The cron lines' own flock is per band; on 12-07 20Z a T2 run still going at :06 met the T3 run (179 + 132 MB at once)."""
    import fcntl
    path = os.environ.get("NHL_STAKED_LOCK") or LOCK_PATH
    fh = open(path, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fh
    except OSError:
        fh.close()
    band = next((a.split("=", 1)[1] if "=" in a else (argv[i + 1] if i + 1 < len(argv) else None)
                 for i, a in enumerate(argv or []) if a == "--band" or a.startswith("--band=")), None)
    line = json.dumps({"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "runner": "nhl_shadow_staked", "event": "SKIP_LOCKED",
                       "band": band, "reason": "another run_nhl_shadow_staked instance holds %s" % path})
    log = Path(os.environ.get("NHL_STAKED_SKIP_LOG") or ROOT / "logs" / "t3_skips.jsonl")
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as out:
            out.write(line + "\n")
    except OSError:
        pass
    print(line)
    return None


def main(argv=None) -> int:
    lock = _acquire_instance_lock(sys.argv[1:] if argv is None else list(argv))
    if lock is None:
        return 0
    try:
        return ev.main(argv, on_row=make_on_row(make_adapter()), extra_for=router_hook)
    finally:
        lock.close()   # closing releases the flock; the process's other main() calls (tests, the replay harness) can run again


if __name__ == "__main__":
    raise SystemExit(main())
