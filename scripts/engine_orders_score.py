#!/usr/bin/env python3
"""W167.1 look scorer for H-ENGINE-ORDERS-1 (12_EXPLORATORY/engine_orders/PREREG.md). Box key engine_orders_score_read.

READ-ONLY: the engine order log plus the same demo fill / market reads arm_orders_read.py does. Writes nothing.

Always printed: per cell (family x arm) orders, fills (E1) and games with a fill; the stream-wide fills vs non-fills win rate (E3).
A cell's net, sd, z and verdict are printed ONLY for a look that has opened: n games with a fill reached, every order of those
games read, and Tuesday 10:00 UTC passed. Below that, no score is printed (PREREG section 3).

  PYTHONPATH=src:. python3 scripts/engine_orders_score.py [--season-over NFL]

The population starts at the PREREG's "Population start (UTC)" line (the later of freeze and switch-on).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c5_execution.placement import join as pj  # noqa: E402
from prediction_market_bot.decision_trees import engine_arm_orders as eao  # noqa: E402
from prediction_market_bot.quant.inference import benjamini_hochberg, cluster_bootstrap  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

PREREG = ROOT / "12_EXPLORATORY" / "engine_orders" / "PREREG.md"
START_LINE = "**Population start (UTC):**"
LOOKS = ((53, 3.77), (105, 2.54), (158, 2.02), (210, 1.72))  # PREREG section 3; never moved
BH_Q = 0.10
SUPPORTED, NOT_SUPPORTED, COLLECTING, UNDECIDED = "SUPPORTED", "NOT SUPPORTED", "COLLECTING", "UNDECIDED"


def population_start(path: Path = PREREG):
    """The start the window writes into the PREREG at switch-on; None while it reads "not set"."""
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(START_LINE):
                return parse_ts(line[len(START_LINE):].strip().split(" ")[0])
    return None


def population(rows: list, since: datetime) -> list:
    """Accepted engine_v1 orders on games starting at or after `since`, each with game_start."""
    out = []
    for r in rows:
        if r.get("source") != eao.SOURCE or r.get("event") != eao.ORDER_EVENT or not r.get("ok") or not r.get("order_id"):
            continue
        ts, h = parse_ts(r.get("ts")), r.get("hours_to_start_at_order")
        if ts is None or h is None:
            continue
        start = ts + timedelta(hours=float(h))
        if start >= since:
            out.append({**r, "game_start": start})
    return out


def game_of(ticker: str) -> str:
    parts = str(ticker).split("-")
    return parts[1] if len(parts) > 1 else str(ticker)


def look_opens(start: datetime) -> datetime:
    """Tuesday 10:00 UTC on or after the day the n-th game started."""
    d = start.astimezone(timezone.utc).replace(hour=10, minute=0, second=0, microsecond=0)
    return d + timedelta(days=(1 - d.weekday()) % 7)


def cells(orders: list, recs: list) -> dict:
    """(family, arm) -> games in start order, each with its orders' join records."""
    by_oid = {str(r["order_id"]): r for r in recs}
    out: dict = defaultdict(dict)
    for o in orders:
        key = (o.get("family") or str(o["ticker"]).split("-")[0], o.get("arm"))
        g = out[key].setdefault(game_of(o["ticker"]), {"start": o["game_start"], "recs": []})
        g["start"] = min(g["start"], o["game_start"])
        g["recs"].append(by_oid.get(str(o["order_id"])))
    return {k: sorted(v.items(), key=lambda kv: (kv[1]["start"], kv[0])) for k, v in out.items()}


def _unread(rec) -> bool:
    """An order whose fill, or a filled order whose result, is not known yet."""
    if rec is None or rec["filled"] is None:
        return True
    return bool(rec["filled"]) and rec["outcome"] not in ("resolved", "void")


def game_nets(games: list) -> tuple:
    """([(start, game, [net per contract], contracts)], games waiting on a read) over games with at least one scored fill."""
    out, waiting = [], []
    for name, g in games:
        if any(_unread(r) for r in g["recs"]):
            waiting.append((g["start"], name))
            continue
        fs = [r for r in g["recs"] if r["filled"] and r["outcome"] == "resolved" and r["fee_per_contract"] is not None]
        if fs:
            n = sum(r["contracts"] for r in fs)
            net = sum(((1.0 if r["won"] else 0.0) - r["fill_price"] - r["fee_per_contract"]) * r["contracts"] for r in fs) / n
            out.append((g["start"], name, net))
    return out, waiting


def look_stats(nets: list) -> dict:
    n = len(nets)
    mean = sum(nets) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in nets) / (n - 1))
    z = mean / (sd / math.sqrt(n)) if sd > 0 else (math.inf if mean > 0 else -math.inf if mean < 0 else 0.0)
    _, lo, hi = cluster_bootstrap({i: [x] for i, x in enumerate(nets)}, alpha=0.10)
    return {"n": n, "net": round(mean, 4), "sd": round(sd, 4), "z": round(z, 3), "ci90": [round(lo, 4), round(hi, 4)],
            "p": 1 - NormalDist().cdf(z)}


def judge(by_cell: dict, now: datetime, season_over: frozenset = frozenset()) -> dict:
    """Looks in order, once each. BH q = 0.10 across the cells whose look opens the same day."""
    due: dict = defaultdict(list)  # look-open time -> [(cell, look index, stats)]
    res: dict = {}
    for cell, games in by_cell.items():
        scored, waiting = game_nets(games)
        res[cell] = {"games_with_fill": len(scored), "games_waiting_on_a_read": len(waiting), "looks": [],
                     "verdict": COLLECTING}
        for i, (n, _) in enumerate(LOOKS):
            if len(scored) < n:
                break
            nth = scored[n - 1][0]
            if any(start <= nth for start, _ in waiting) or look_opens(nth) > now:
                break
            due[look_opens(nth)].append((cell, i, look_stats([x for _, _, x in scored[:n]])))
    closed: set = set()
    for day in sorted(due):
        batch = [(c, i, s) for c, i, s in due[day] if c not in closed]
        for (cell, i, s), passed in zip(batch, benjamini_hochberg([s["p"] for _, _, s in batch], BH_Q)):
            if cell in closed:
                continue
            if s["z"] >= LOOKS[i][1] and passed:
                v = SUPPORTED
            elif s["ci90"][1] < 0:
                v = NOT_SUPPORTED
            else:
                v = UNDECIDED if i == len(LOOKS) - 1 else COLLECTING
            res[cell]["looks"].append({"look": i + 1, "opened": day.strftime("%Y-%m-%dT%H:%MZ"), "boundary_z": LOOKS[i][1],
                                       "bh_pass": bool(passed), "verdict": v,
                                       **{k: x for k, x in s.items() if k != "p"}})
            res[cell]["verdict"] = v
            if v != COLLECTING:
                closed.add(cell)
    for cell, c in res.items():
        sport = next((s for s in ("NBA", "NFL", "NHL", "MLB") if cell[0].startswith("KX" + s)), None)
        if c["verdict"] == COLLECTING and sport in season_over:
            c["verdict"] = UNDECIDED
            scored, _ = game_nets(by_cell[cell])
            if len(scored) > 1:  # the season ended first: n, sd and the smallest net that n could see at its next boundary
                s = look_stats([x for _, _, x in scored])
                z = next((z for n, z in LOOKS if n >= len(scored)), LOOKS[-1][1])
                c["season_end"] = {"n": s["n"], "sd": s["sd"],
                                   "smallest_net_80pct": round((z + NormalDist().inv_cdf(0.8)) * s["sd"] / math.sqrt(s["n"]), 4)}
    return res


def report(rows: list, recs: list, since: datetime, now: datetime, season_over: frozenset = frozenset()) -> dict:
    orders = population(rows, since)
    by_cell = cells(orders, recs)
    judged = judge(by_cell, now, season_over)
    ids = {str(o["order_id"]) for o in orders}
    mine = [r for r in recs if str(r["order_id"]) in ids]

    def win(filled):
        v = [1.0 if r["won"] else 0.0 for r in mine if r["filled"] is filled and r["won"] is not None]
        return {"n": len(v), "win_rate": round(sum(v) / len(v), 4) if v else None}

    out = {}
    for cell, games in sorted(by_cell.items(), key=lambda kv: str(kv[0])):
        rs = [r for _, g in games for r in g["recs"]]
        out[f"{cell[0]}|{cell[1]}"] = {"E1_orders": len(rs), "E1_fills": sum(1 for r in rs if r and r["filled"]),
                                       **judged[cell]}
    return {"prereg": eao.HYPOTHESIS, "since": since.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "orders": len(orders),
            "E3_stream_wide": {"fills": win(True), "non_fills": win(False)}, "cells": out}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=None, help="override of the PREREG's population start (ISO UTC)")
    ap.add_argument("--log", default=None)
    ap.add_argument("--season-over", nargs="*", default=[])
    a = ap.parse_args(argv)
    since = parse_ts(a.since) if a.since else population_start()
    if since is None:
        print(json.dumps({"prereg": eao.HYPOTHESIS, "read": "population start not set in the PREREG; nothing is scored"}))
        return 0
    now = datetime.now(timezone.utc)
    rows = list(eao.stream(Path(a.log) if a.log else eao.order_log_path()))
    orders = population(rows, since)
    recs: list = []
    if orders:
        spec = importlib.util.spec_from_file_location("arm_orders_read", ROOT / "scripts" / "arm_orders_read.py")
        aor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(aor)
        client, why = aor.demo_client()
        if client is None:
            print(json.dumps({"prereg": eao.HYPOTHESIS, "orders": len(orders), "read": why}))
            return 1
        fills, market_of, candles_of, _ = aor.make_join_inputs(orders, client, now)
        recs = pj.records(orders, fills, market_of, candles_of, now)
    print(json.dumps(report(rows, recs, since, now, frozenset(a.season_over)), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
