"""W160.1 item 6: the ONE challenger runner. Default OFF (PM_BOARD_CHALLENGER=on to run); installs nothing, schedules nothing.

Reads the tail of a shadow ledger (``--rows``, bounded), loads each game's GameDraws from the store the sport engines write
(``--draws-root``, board_draws/store.py), and appends one ledger row per shadow row to exp_output/BOARD_CHALLENGER/ (board_draws/challenger.py).
Orders nothing, sizes nothing (Kelly 0). Memory: one GameDraws in hand at a time per distinct game, rows streamed from the tail.
Usage: PM_BOARD_CHALLENGER=on python3 scripts/run_board_challenger.py --rows LEDGER.jsonl --draws-root DIR [--tail 500] [--out PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees import ride  # noqa: E402
from prediction_market_bot.decision_trees.router import Evidence  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--draws-root", required=True)
    ap.add_argument("--tail", type=int, default=500)
    ap.add_argument("--out", default=str(ROOT / C.LEDGER))
    a = ap.parse_args(argv)
    if not C.enabled():
        print(f"{C.SWITCH} is not 'on': nothing read, nothing written.")
        return 0
    rows = [json.loads(l) for l in io_jsonl.ledger_tail_lines(a.rows, a.tail) if l.strip()]
    cache: dict = {}

    def draws_for(gk):
        if gk not in cache:
            cache.clear()                                   # one game in hand at a time
            cache[gk] = store.load(a.draws_root, gk)
        return cache[gk]

    rows.sort(key=lambda r: str(r.get("event_ticker")))      # same game together, so the one-game cache hits
    ev = Evidence(ride=ride.load(), leaf_map=lm.default_map())
    out = C.run(rows, draws_for, ev, tier_for=lambda r: tier_for_hours(r.get("horizon_hours_to_start")),
                now_iso=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), append=C.append_jsonl(a.out))
    print(f"{len(out)} rows -> {a.out}; engine priced {sum(1 for r in out if r.get('engine_p') is not None)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
