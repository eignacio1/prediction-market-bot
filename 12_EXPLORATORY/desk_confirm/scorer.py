"""W169.2: forward scorer for the Program DESK timing tests (PREREG_*.md in this folder). READ-ONLY, writes nothing.

The statistic never touches an outcome. For one side held from the first routed decision, paired net of waiting =
(won - p_late - fee_late) - (won - p_first - fee_first) = (p_first + fee_first) - (p_late + fee_late), so ``won`` cancels.
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exec_backfill"))

import backfill as bf  # noqa: E402

FORWARD_START = datetime(2026, 12, 23, 0, 0, 0, tzinfo=timezone.utc)
KEEP = ("market_ticker", "run_id", "ts_utc", "sport", "market_type", "band", "event_ticker", "start_time_utc", "mid", "yes_bid", "yes_ask",
        "p_yes", "horizon_hours_to_start")

# id -> cells (market_type, arm), wait bucket in hours before start [lo, hi), planned looks (games) and z boundaries (O'Brien-Fleming, one-sided 0.05)
TESTS = {
    "H-DESK-LATE-1": {"cells": (("NFL_TEAM_TOTAL", "RIDE"), ("NBA_TEAM_TOTAL", "FADE"), ("NBA_TEAM_TOTAL", "RIDE")),
                      "bucket": (0.0, 2.0), "looks": (77, 153, 229), "z": (2.96, 2.09, 1.71), "effect": 0.0028},
    "H-DESK-MID-1": {"cells": (("NFL_TEAM_TOTAL", "RIDE"), ("NFL_GAME_TOTAL", "RIDE")),
                     "bucket": (6.0, 24.0), "looks": (32, 48), "z": (2.09, 1.71), "effect": 0.0011},
    "H-DESK-LATE-MLB-1": {"cells": (("MLB_TEAM_TOTAL", "RIDE"), ("MLB_RUN_LINE", "RIDE")),
                          "bucket": (0.0, 2.0), "looks": (170,), "z": (1.645,), "effect": 0.0031},
}


def _ts(s: str) -> float:
    from prediction_market_bot.timeparse import parse_ts
    return parse_ts(s).timestamp()


def _cost(series: str, side: str, yes_bid: float, yes_ask: float):
    px = bf.far_touch(side, yes_bid, yes_ask)
    fee = bf.fee_of(series, px, 1, "taker", version="w92")  # W172.6: frozen test, fee table as registered
    return None if fee is None else px + fee


def pairs(rows: Iterable[dict], decide) -> List[dict]:
    """One record per (test, ticker): the ticker's FIRST routed pre-start decision against the first later quote in the bucket.
    Rows need no outcome. A first decision before FORWARD_START, already inside the bucket, or with no later quote in it gives nothing."""
    by_ticker: Dict[str, List[dict]] = defaultdict(list)
    seen = set()
    for r in sorted(rows, key=lambda x: x["ts_utc"]):
        k = (r["market_ticker"], r["run_id"])
        if k in seen or r.get("yes_bid") is None or r.get("yes_ask") is None:
            continue
        if not (0.0 < float(r["yes_bid"]) < float(r["yes_ask"]) < 1.0):
            continue
        seen.add(k)
        by_ticker[r["market_ticker"]].append(r)
    out: List[dict] = []
    for ticker, lst in by_ticker.items():
        first = dec = None
        prev = None
        for r in lst:
            mid = float(r["mid"])
            r["move"] = None if prev is None else mid - prev
            r["move_open"] = None if prev is None else mid - float(lst[0]["mid"])
            prev = mid
            if _ts(r["ts_utc"]) >= _ts(r["start_time_utc"]):
                continue
            d = decide(r)
            if first is None and d and "arm" in d:
                first, dec = r, d
        if first is None or _ts(first["ts_utc"]) < FORWARD_START.timestamp():
            continue
        start, t0 = _ts(first["start_time_utc"]), _ts(first["ts_utc"])
        ev = first["event_ticker"]
        game = first["sport"] + ":" + (ev.split("-", 1)[1] if "-" in ev else ev)
        series = ticker.split("-")[0]
        for name, t in TESTS.items():
            lo, hi = t["bucket"]
            if (first["market_type"], dec["arm"]) not in t["cells"] or lo <= (start - t0) / 3600.0 < hi:
                continue
            late = next((r for r in lst if t0 < _ts(r["ts_utc"]) < start and lo <= (start - _ts(r["ts_utc"])) / 3600.0 < hi), None)
            if late is None:
                continue
            c0 = _cost(series, dec["side"], float(first["yes_bid"]), float(first["yes_ask"]))
            c1 = _cost(series, dec["side"], float(late["yes_bid"]), float(late["yes_ask"]))
            if c0 is None or c1 is None:
                continue
            out.append({"test": name, "game": game, "start": start, "diff": c0 - c1,
                        "spread_first": float(first["yes_ask"]) - float(first["yes_bid"]),
                        "spread_late": float(late["yes_ask"]) - float(late["yes_bid"])})
    return out


def games_of(recs: List[dict], name: str) -> list:
    """[(start, game, mean diff, mean spread narrowing)] oldest game first, the order the looks take games in."""
    g: Dict[str, list] = defaultdict(list)
    for r in recs:
        if r["test"] == name:
            g[r["game"]].append(r)
    return sorted((min(x["start"] for x in v), k, sum(x["diff"] for x in v) / len(v),
                   sum(x["spread_first"] - x["spread_late"] for x in v) / len(v)) for k, v in g.items())


def report(recs: List[dict]) -> dict:
    """Per test: games accrued and, for each look whose game count is reached, the statistic on exactly the first n games.
    Between looks only counts come out. The first look that crosses its boundary ends the test."""
    from prediction_market_bot.quant.inference import cluster_bootstrap
    out = {}
    for name, t in TESTS.items():
        games = games_of(recs, name)
        res = {"games": len(games), "looks_planned": list(t["looks"]), "looks": []}
        for n, z_bound in zip(t["looks"], t["z"]):
            if len(games) < n:
                break
            part = games[:n]
            vals = [x[2] for x in part]
            mean = sum(vals) / n
            sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (n - 1))
            z = mean / (sd / math.sqrt(n)) if sd > 0 else 0.0
            _, lo, hi = cluster_bootstrap({x[1]: [x[2]] for x in part}, alpha=0.10)
            crossed = z >= z_bound
            res["looks"].append({"n": n, "mean": round(mean, 5), "lo90": round(lo, 5), "hi90": round(hi, 5), "z": round(z, 3), "bound": z_bound,
                                 "crossed": crossed, "spread_narrowing": round(sum(x[3] for x in part) / n, 5)})
            if crossed:
                break
        out[name] = res
    return out
