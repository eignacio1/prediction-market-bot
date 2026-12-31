#!/usr/bin/env python3
"""W189.2: on rows the board run wrote with the part on, how many leans change when (a) our price moves 3 cents, (b) the game itself is pushed
(every game's margin and total moved, its drawn games re-weighted). No outcome is read.
usage: measure.py ROWS.jsonl DRAWS_ROOT [ROWS DRAWS_ROOT ...]"""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.board_draws import legs as L, own_centre as OC, price as P, store  # noqa: E402
from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402
from prediction_market_bot.decision_trees.game_path import players as PL  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

PUSH = {"nba": (3.0, 6.0), "nfl": (3.0, 4.0), "nhl": (0.3, 0.5)}      # (home margin, total) points or goals


def side(p, r):
    bid, ask = r.get("yes_bid"), r.get("yes_ask")
    series = r.get("series_ticker") or r["market_ticker" if "market_ticker" in r else "ticker"].split("-")[0]
    return GP.lean(p, bid, ask, fee_rate(series, ask), fee_rate(series, 1 - bid))["side"]


def main() -> int:
    tot = collections.defaultdict(collections.Counter)
    for rows_path, root in zip(sys.argv[1::2], sys.argv[2::2]):
        cache: dict = {}
        with open(rows_path) as fh:  # ledger-read-ok: this block's own scratch rows
            for line in fh:
                r = json.loads(line)
                g = r.get("game_decision")
                if not g or g.get("our_p") is None or g["answers"].get("price") is None:
                    continue
                gk = g["answers"]["game"]
                if gk not in cache:
                    cache.clear()
                    d = store.load(root, gk)
                    w0 = PL._weights(d)[0]
                    w = np.full(d.n, 1 / d.n) if w0 is None else w0
                    m, t = np.asarray(d.home, float) - np.asarray(d.away, float), np.asarray(d.home, float) + np.asarray(d.away, float)
                    dm, dt = PUSH[d.sport]
                    pushed = {s: OC.reweight(d, float(w @ m) + s * dm, float(w @ t) + s * dt)["w"] for s in (-1, 1)}
                    cache[gk] = (d, pushed)
                d, pushed = cache[gk]
                t = r.get("market_ticker") or r["ticker"]
                leg = L.parse_ticker(t)
                c = tot[f"{r.get('market_type')}|{r.get('band')}"]
                base = g["lean"]["side"]
                p = g["our_p"]
                c["rows"] += 1
                c["lean"] += base is not None
                c["cent3"] += any(side(min(max(p + x, 0.0), 1.0), r) != base for x in (-0.03, 0.03))
                alt = []
                for s in (-1, 1):
                    got = P.price_leg(d, leg, pushed[s])
                    alt.append(p if got["p"] is None else (got["p"] if leg.yes else 1 - got["p"]))
                c["push"] += any(side(a, r) != base for a in alt)
                c["moved2c"] += any(abs(a - p) >= 0.02 for a in alt)
    print("cell | answered | lean to a side | changes on 3 cents | changes on a pushed game | price moves 2c+ on the push")
    for k in sorted(tot):
        c = tot[k]
        n = c["rows"]
        print(f"{k.replace('|', ' ')} | {n} | {c['lean'] / n:.0%} | {c['cent3'] / n:.0%} | {c['push'] / n:.0%} | {c['moved2c'] / n:.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
