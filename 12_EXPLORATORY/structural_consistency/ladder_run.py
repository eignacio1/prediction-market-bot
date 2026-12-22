"""W170.2 runner: stream the price archive day by day and run ``ladder_check`` on every (game, run_ts) inside 24 h before start.

    python3 ladder_run.py --repo <repo> --data <tree holding exp_output/> --from 2026-11-06 --to 2026-12-22 > <json>

Legs of one check share one ``run_ts`` (one cron invocation; skew inside an invocation is not recorded). Reads prices, depth and start times
only. ``placebo`` re-runs each snapshot with every contract's quote drawn from the previous or next snapshot of the same game (fair coin,
fixed seed): the rate at which non-simultaneous quotes alone manufacture violations. The result JSON goes to stdout, progress to stderr
(the fence allows no write outside 12_EXPLORATORY).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
NEXT_MAX_S = 40 * 60          # "the next snapshot" must be within this of the violating one
WINDOW_S = 24 * 3600
FAMS = ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL")
SPORTS = ("NBA", "NFL", "NHL", "MLB")
SERIES = {"KX%s%s" % (s, f) for s in SPORTS for f in FAMS}
# schedule code -> Kalshi code
NBA_KALSHI = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}
NFL_KALSHI = {"LA": "LAR", "JAX": "JAC"}
NHL_KALSHI = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}


def start_times(repo: Path, data: Path) -> dict:
    """(sport, ET date, away, home) in Kalshi codes -> start, epoch seconds."""
    out = {}

    def iso(s):
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()

    for d, home, away, tip in json.loads((repo / "data/reference/nba_schedule_2026_27.json").read_text())["games"]:
        out[("nba", d, NBA_KALSHI.get(away, away), NBA_KALSHI.get(home, home))] = iso(tip)
    et = ZoneInfo("America/New_York")
    for g in json.loads((repo / "data/schedules/nfl_2026.json").read_text())["games"]:
        t = datetime.strptime(g["gameday"] + " " + g["gametime"], "%Y-%m-%d %H:%M").replace(tzinfo=et)
        out[("nfl", g["gameday"], NFL_KALSHI.get(g["away"], g["away"]), NFL_KALSHI.get(g["home"], g["home"]))] = t.timestamp()
    import pandas as pd
    h = pd.read_parquet(data / "exp_output/NHL_EVENTS/games_2026.parquet")
    for r in h.itertuples():
        out[("nhl", str(r.game_date_et)[:10], NHL_KALSHI.get(r.away, r.away), NHL_KALSHI.get(r.home, r.home))] = iso(r.start_time_utc)
    return out


def event_date(game_key: str) -> str:
    return datetime.strptime(game_key.split(":", 1)[1][:7], "%y%b%d").strftime("%Y-%m-%d")


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def new_cell():
    return {"tested": 0, "snaps": 0, "combos": 0, "games": set(), "nets": [], "depth_ok": 0, "depth_short": 0, "depth_unknown": 0,
            "next_seen": 0, "next_still": 0, "lag": defaultdict(list), "episodes": [], "placebo_snaps": 0, "placebo_tested": 0,
            "hours": [], "examples": []}


def run_game(gk, snaps, start, depth, cells, lc, fee, rng):
    """One game's snapshots {epoch: [C]} -> accumulate into ``cells[(sport, pair)]``."""
    sport = gk.split(":")[0]
    ts = sorted(snaps)
    by = {t: {c.ticker: c for c in snaps[t]} for t in ts}
    open_eps = {}                       # pair -> [first_ts, last_ts]
    for i, t in enumerate(ts):
        hits, tested = lc.check_snapshot(snaps[t], sport, fee)
        nxt = ts[i + 1] if i + 1 < len(ts) and ts[i + 1] - t <= NEXT_MAX_S else None
        for p, ok in tested.items():
            if ok:
                cells[(sport, p)]["tested"] += 1
        hit_pairs = {h.pair for h in hits}
        for p in list(open_eps):
            if p not in hit_pairs or t - open_eps[p][1] > NEXT_MAX_S:
                a, b = open_eps.pop(p)
                cells[(sport, p)]["episodes"].append(b - a)
        for h in hits:
            c = cells[(sport, h.pair)]
            c["snaps"] += 1
            c["combos"] += h.n_combos
            c["games"].add(gk)
            c["nets"].append(h.net)
            c["hours"].append((start - t) / 3600.0)
            open_eps.setdefault(h.pair, [t, t])[1] = t
            sizes = []
            for tk, side in h.legs:
                d = depth.get((t, tk))
                sizes.append(None if d is None else d[1] if side == lc.YES else d[0])   # buying YES takes the NO bid, and the reverse
            if any(s is not None and s < 1 for s in sizes):
                c["depth_short"] += 1
            elif any(s is None for s in sizes):
                c["depth_unknown"] += 1
            else:
                c["depth_ok"] += 1
            if len(c["examples"]) < 400:
                c["examples"].append((round(h.net, 4), gk, t, [(tk, "Y" if s else "N", lc.price_of(by[t][tk], s)) for tk, s in h.legs]))
            if nxt is not None:
                v = lc.net_of(h.legs, by[nxt], fee)
                if v is not None:
                    c["next_seen"] += 1
                    c["next_still"] += v > lc.EPS
                    c["lag"][gk].append(v)
        # timing placebo
        lo = ts[i - 1] if i > 0 and t - ts[i - 1] <= NEXT_MAX_S else None
        near = [x for x in (lo, nxt) if x is not None]
        if near:
            mixed = []
            for tk in by[t]:
                q = by[rng.choice(near)].get(tk)
                if q is not None:
                    mixed.append(q)
            ph, ptested = lc.check_snapshot(mixed, sport, fee)
            for p, ok in ptested.items():
                if ok:
                    cells[(sport, p)]["placebo_tested"] += 1
            for h in ph:
                cells[(sport, h.pair)]["placebo_snaps"] += 1
    for p, (a, b) in open_eps.items():
        cells[(sport, p)]["episodes"].append(b - a)


def sign_flip_p(game_means, rng, n=20000) -> float:
    """One-sided p for mean > 0, flipping each game's sign. Game is the cluster."""
    import numpy as np
    x = np.array(game_means, dtype=float)
    if len(x) == 0:
        return 1.0
    flips = np.random.default_rng(rng).choice((-1.0, 1.0), size=(n, len(x)))
    return float((1 + (flips @ x / len(x) >= x.mean() - 1e-12).sum()) / (n + 1))


def boot_ci(game_means, seed=0, n=5000):
    import numpy as np
    x = np.array(game_means, dtype=float)
    if len(x) < 2:
        return None
    m = x[np.random.default_rng(seed).integers(0, len(x), size=(n, len(x)))].mean(axis=1)
    return [float(np.quantile(m, 0.05)), float(np.quantile(m, 0.95))]


def bh(pvals: dict, q=0.10) -> set:
    order = sorted(pvals, key=pvals.get)
    m, k = len(order), 0
    for i, key in enumerate(order, 1):
        if pvals[key] <= q * i / m:
            k = i
    return set(order[:k])


def quantile(xs, q):
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * (len(s) - 1) + 0.5))]


def summarise(cells) -> list:
    rows, pv = [], {}
    for (sport, pair), c in sorted(cells.items()):
        means = [sum(v) / len(v) for v in c["lag"].values()]
        r = {"sport": sport, "pair": pair, "tested": c["tested"], "viol_snaps": c["snaps"], "viol_combos": c["combos"], "games": len(c["games"]),
             "net_p50": quantile(c["nets"], 0.5), "net_p90": quantile(c["nets"], 0.9), "net_max": max(c["nets"]) if c["nets"] else None,
             "net_ge_1c": sum(v >= 0.01 for v in c["nets"]), "net_ge_3c": sum(v >= 0.03 for v in c["nets"]),
             "hours_p50": quantile(c["hours"], 0.5), "depth": [c["depth_ok"], c["depth_short"], c["depth_unknown"]],
             "next_seen": c["next_seen"], "next_still": c["next_still"], "episodes": len(c["episodes"]),
             "episodes_multi": sum(d > 0 for d in c["episodes"]), "episode_max_min": max(c["episodes"]) / 60 if c["episodes"] else None,
             "placebo_rate": c["placebo_snaps"] / c["placebo_tested"] if c["placebo_tested"] else None,
             "rate": c["snaps"] / c["tested"] if c["tested"] else None,
             "lag_games": len(means), "lag_mean": sum(means) / len(means) if means else None, "lag_ci90": boot_ci(means)}
        if c["snaps"]:
            pv[(sport, pair)] = sign_flip_p(means, rng=len(rows))
            r["lag_p"] = pv[(sport, pair)]
        rows.append(r)
    passed = bh(pv) if pv else set()
    for r in rows:
        r["bh_pass"] = (r["sport"], r["pair"]) in passed
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=HERE.parents[1])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--from", dest="d0", default="2026-11-06")
    ap.add_argument("--to", dest="d1", default="2026-12-22")
    ap.add_argument("--no-fee", action="store_true", help="gross contradictions at the touch, before any fee")
    a = ap.parse_args(argv)
    sys.path[:0] = [str(a.repo / "src"), str(HERE)]
    import ladder_check as lc
    from prediction_market_bot.board_draws import legs
    from prediction_market_bot.io_jsonl import open_jsonl
    from prediction_market_bot.quant import money

    @lru_cache(maxsize=None)
    def fee(series, price):
        return 0.0 if a.no_fee else float(money.fee(series, price, 1, side="taker", phase="prelive"))

    @lru_cache(maxsize=None)
    def parsed(tk):
        leg = legs.parse_ticker(tk)
        if leg.kind not in ("ml", "spread", "total", "team_total") or leg.period:
            return None
        return leg

    starts = start_times(a.repo, a.data)
    rng = random.Random(170)
    cells = defaultdict(new_cell)
    pa = a.data / "exp_output/PRICE_ARCHIVE"
    games, depth = defaultdict(dict), {}       # game_key -> {epoch: [C]}
    stats = defaultdict(int)
    unmatched, matched, days_seen = set(), set(), []
    day, end = datetime.fromisoformat(a.d0).date(), datetime.fromisoformat(a.d1).date()
    while day <= end:
        ds = day.isoformat()
        day += timedelta(days=1)
        try:
            fh = open_jsonl(pa / ("prices_%s.jsonl" % ds))
        except FileNotFoundError:
            stats["days_missing"] += 1
            continue
        days_seen.append(ds)
        epoch = lru_cache(maxsize=None)(lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
        with fh:
            for line in fh:
                if '"KXNBA' not in line and '"KXNFL' not in line and '"KXNHL' not in line and '"KXMLB' not in line:
                    continue
                r = json.loads(line)
                if r.get("series_ticker") not in SERIES or r.get("status") != "active":
                    continue
                leg = parsed(r["ticker"])
                if leg is None:
                    stats["rows_unparsed"] += 1
                    continue
                key = (leg.sport, event_date(leg.game_key), leg.away, leg.home)
                start = starts.get(key)
                if start is None and leg.sport == "nba" and leg.away:
                    # NBA Cup knockout games are not in the schedule file: 22:00Z of the event date is before any ET evening tip
                    start = datetime.fromisoformat(key[1] + "T22:00:00+00:00").timestamp()
                    stats["rows_nba_start_assumed"] += 1
                if start is None:
                    unmatched.add(key if leg.away else leg.game_key)
                    continue
                t = epoch(r["run_ts"])
                if not 0 < start - t <= WINDOW_S:
                    continue
                matched.add(key)
                stats["rows_" + leg.sport] += 1
                games[(leg.game_key, start)].setdefault(t, []).append(lc.C(r["ticker"], r["series_ticker"], leg.kind, leg.side, leg.line,
                                                                       _f(r.get("yes_bid")), _f(r.get("yes_ask"))))
        try:
            with open_jsonl(pa / ("depth_%s.jsonl" % ds)) as dh:
                for line in dh:
                    r = json.loads(line)
                    top = r.get("top_of_book_contracts") or {}
                    if r.get("usable") and r.get("series_ticker") in SERIES and r.get("run_ts"):
                        t = datetime.fromisoformat(r["run_ts"].replace("Z", "+00:00")).timestamp()
                        depth[(t, r["ticker"])] = (_f(top.get("yes")), _f(top.get("no")))
        except FileNotFoundError:
            pass
        # a game whose start is before the next file's first stamp can get no more rows
        horizon = datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp()
        for k in [k for k in games if k[1] <= horizon]:
            run_game(k[0], games.pop(k), k[1], depth, cells, lc, fee, rng)
        depth = {k: v for k, v in depth.items() if k[0] >= horizon - WINDOW_S}
        print(ds, "open games", len(games), "violating snaps", sum(c["snaps"] for c in cells.values()), file=sys.stderr, flush=True)
    for k in list(games):
        run_game(k[0], games.pop(k), k[1], depth, cells, lc, fee, rng)
    out = {"fee": not a.no_fee, "from": a.d0, "to": a.d1, "days": len(days_seen), "stats": dict(stats), "games": len(matched),
           "games_by_sport": {s: sum(k[0] == s for k in matched) for s in ("nba", "nfl", "nhl", "mlb")},
           "unmatched": sorted(map(str, unmatched)), "cells": summarise(cells),
           "examples": {"%s|%s" % k: sorted(c["examples"], reverse=True)[:8] for k, c in cells.items() if c["examples"]}}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
