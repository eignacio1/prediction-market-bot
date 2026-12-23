#!/usr/bin/env python3
"""W172.4 late-entry proxy (SPEC.md). Price plus fee for the same side at 24 h / 6 h / 2 h / last quote before start.

`compact RAW.jsonl MILESTONES.jsonl` writes quotes.csv (bid/ask only, no outcome) from the hourly-candle pull.
MILESTONES.jsonl: {"event", "start"} per game from `/milestones`; a game without one keeps the pull's rule start.
`score` reads quotes.csv and writes late_entry.json. EXPLORATORY: it does not replace the frozen H-DESK looks.
"""
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

def taker_fee(price):
    """W172 addendum 12-23: every NBA and MLB series takes 0.07 p (1-p); quant/kalshi_fees.json is stale."""
    return 0.07 * price * (1 - price)

HORIZONS = ("24", "6", "2", "last")
PAIRS = (("24", "6"), ("6", "2"), ("2", "last"), ("24", "last"), ("6", "last"))
QUOTES = safe_out(HERE / "quotes.csv")


def two_sided(bid, ask):
    return bid is not None and ask is not None and 0 < bid <= ask < 1


def compact(raw, milestones):
    real = {}
    with open(milestones) as f:
        for line in f:
            m = json.loads(line)
            real[m["event"]] = datetime.fromisoformat(m["start"].replace("Z", "+00:00")).timestamp()
    with open(raw) as src, open(QUOTES, "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["sport", "series", "game", "ticker", "start_ts", "start_src", "rule_start_ts", "at", "quote_ts", "bid", "ask"])
        for line in src:
            g = json.loads(line)
            st, src = (real[g["game"]], "milestone") if g["game"] in real else (g["start"], "rule")
            for ticker, candles in g["rungs"]:
                good = [c for c in candles if c[0] <= st and two_sided(c[1], c[2])]
                if not good:
                    continue
                picks = {"first": good[0], "last": good[-1]}
                for h in HORIZONS[:-1]:
                    t = st - int(h) * 3600
                    window = [c for c in good if t - 3600 <= c[0] <= t]
                    if window:
                        picks[h] = window[-1]
                for at, (ts, bid, ask) in picks.items():
                    w.writerow([g["sport"], g["series"], g["game"], ticker, int(st), src, int(g["start"]), at, ts, bid, ask])


def interval(values):
    n = len(values)
    mean = statistics.fmean(values)
    if n < 2:
        return mean, None, None
    z = 1.6448536269514722
    t = z + (z ** 3 + z) / (4 * (n - 1))  # first-order t quantile (Cornish-Fisher)
    half = t * statistics.stdev(values) / math.sqrt(n)
    return mean, mean - half, mean + half


def score():
    rungs = defaultdict(dict)
    src = {}
    with open(QUOTES) as f:
        for r in csv.DictReader(f):
            key = (r["sport"], r["series"], r["game"], r["ticker"])
            rungs[key][r["at"]] = (float(r["bid"]), float(r["ask"]))
            src[key] = (r["start_src"], int(r["rule_start_ts"]) - int(r["start_ts"]))
    out = {}
    for sport in ("NBA", "MLB"):
        mine = {k: v for k, v in rungs.items() if k[0] == sport}
        games = {k[2] for k in mine}
        first = [sum(v["first"]) / 2 for v in mine.values()]
        res = {
            "games_with_a_quote": len(games),
            "rungs": len(mine),
            "games_by_start_source": {s: len({k[2] for k in mine if src[k][0] == s}) for s in ("milestone", "rule")},
            "games_rule_start_off_by_1h_or_more": len({k[2] for k in mine if abs(src[k][1]) >= 3600}),
            "first_mid_quartiles": [round(x, 3) for x in statistics.quantiles(first, n=4)],
            "rungs_quoted_at": {h: sum(h in v for v in mine.values()) for h in HORIZONS},
            "median_spread_cents_at": {
                h: round(100 * statistics.median(v[h][1] - v[h][0] for v in mine.values() if h in v), 2) for h in HORIZONS
            },
            "pairs": {},
        }
        for early, late in PAIRS:
            for side in ("favoured", "other"):
                per_game = defaultdict(list)
                for (_, _, game, _), v in mine.items():
                    if early not in v or late not in v:
                        continue
                    yes = (sum(v["first"]) / 2 >= 0.5) == (side == "favoured")
                    parts = []
                    for h in (early, late):
                        bid, ask = v[h]
                        price = ask if yes else 1 - bid
                        mid = (bid + ask) / 2 if yes else 1 - (bid + ask) / 2
                        parts.append((price + taker_fee(price), mid, (ask - bid) / 2, taker_fee(price)))
                    e, l = parts
                    per_game[game].append(tuple(x - y for x, y in zip(e, l)))
                if not per_game:
                    continue
                cols = list(zip(*[[statistics.fmean(c) for c in zip(*rows)] for rows in per_game.values()]))
                mean, lo, hi = interval(cols[0])
                res["pairs"][f"{early}>{late} {side}"] = {
                    "games": len(per_game),
                    "saving_cents": round(100 * mean, 3),
                    "ci90_cents": [None if lo is None else round(100 * lo, 3), None if hi is None else round(100 * hi, 3)],
                    "from_price_drift": round(100 * statistics.fmean(cols[1]), 3),
                    "from_spread_narrowing": round(100 * statistics.fmean(cols[2]), 3),
                    "from_fee": round(100 * statistics.fmean(cols[3]), 3),
                    "game_sd_cents": round(100 * statistics.stdev(cols[0]), 2) if len(per_game) > 1 else None,
                }
        out[sport] = res
    safe_out(HERE / "late_entry.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "compact":
        compact(sys.argv[2], sys.argv[3])
    else:
        score()
