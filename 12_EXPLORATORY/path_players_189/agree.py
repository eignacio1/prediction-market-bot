#!/usr/bin/env python3
"""W189.2: both writers on real rows. For every row the board run answered, the older shadow runner's row (same ticker, book, minute) goes
through ``shadow_route.router_fields`` against the same saved game, and the two ``game_decision`` blocks must be equal. No outcome is read.
usage: agree.py ROWS.jsonl DRAWS_ROOT NOW_ISO [ROWS DRAWS_ROOT NOW ...]"""
import collections
import json
import os
import sys
from pathlib import Path

os.environ["PM_GAME_PATH"] = "players"
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.decision_trees import line_answers as LA, shadow_route as SR  # noqa: E402


def main() -> int:
    for rows_path, root, now in zip(sys.argv[1::3], sys.argv[2::3], sys.argv[3::3]):
        LA.DRAWS = Path(root)
        n, diff, shown = 0, collections.Counter(), 0
        with open(rows_path) as fh:  # ledger-read-ok: this block's own scratch rows
            for line in fh:
                r = json.loads(line)
                g = r.get("game_decision")
                if not g:
                    continue
                t = r.get("market_ticker") or r["ticker"]
                old = {"market_ticker": t, "market_type": r["market_type"], "band": r["band"], "yes_bid": r.get("yes_bid"),
                       "yes_ask": r.get("yes_ask"), "ts_utc": now, "event_ticker": t.rsplit("-", 2)[0], "sport": r.get("sport") or t[2:5].lower(),
                       "horizon_hours_to_start": 5.0, "mid": None if r.get("yes_bid") is None or r.get("yes_ask") is None else (r["yes_bid"] + r["yes_ask"]) / 2}
                got = SR.router_fields(old, t.split("-")[0], prev_mid=0.5, ledger_path=os.devnull).get("game_decision")
                n += 1
                if got != g:
                    key = tuple(sorted(k for k in set(g) | set(got or {}) if g.get(k) != (got or {}).get(k)))
                    diff[key] += 1
                    if shown < 2:
                        shown += 1
                        print(t, {k: (g.get(k), (got or {}).get(k)) for k in key})
        print(Path(rows_path).parent.name, "rows", n, "differ", sum(diff.values()), dict(diff))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
