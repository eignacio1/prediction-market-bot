"""Paired replay (W167.6, Program DESK). Every policy sees the SAME opportunities as its baseline; the statistic is the per-opportunity
difference, clustered by game. A policy is ``f(opp) -> Order | None``. Fills and fees come from 12_EXPLORATORY/exec_backfill/backfill.py;
rows in the frozen tests' populations (exec_backfill/sealed.py SEALS) never enter. Theoretical replay, not execution evidence (GG-527).

An opportunity is a dict: ticker, series, side ('yes'|'no'), ts (epoch s), yb, ya, p_yes, y, game, family, arm, market_type, start (datetime).
Policy value per opportunity is a pair (sure, maybe): a resting order whose only prints are AT its limit counts 0 in ``sure`` and as filled
in ``maybe`` (two readings, not bounds). None = the data cannot say (no tape / no model p): the pair is dropped and counted, never a "no fill".
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist
from typing import Callable, Dict, List, NamedTuple, Optional

from prediction_market_bot.quant.inference import benjamini_hochberg, cluster_bootstrap

_EB = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "exec_backfill"
if str(_EB) not in sys.path:
    sys.path.append(str(_EB))

import backfill as bf  # noqa: E402
import sealed as sl  # noqa: E402

LABEL = "EXPLORATORY"
MIN_GAMES = 15
Q = 0.10
READINGS = ("sure", "maybe")
UNKNOWN = "unknown"


class Order(NamedTuple):
    limit: Optional[float]   # own-side dollars; None = cross at the far touch
    lifetime: int = 60
    quote: Optional[tuple] = None   # (ts, yes_bid, yes_ask) to act on instead of the decision's own (W168.3 timing)


Policy = Callable[[dict], object]   # -> Order | None (no order) | UNKNOWN


def unsealed(arm: Optional[str], market_type: str, start) -> bool:
    return sl.seal_of(arm, market_type, start) is None


def _own_bid(o: dict) -> float:
    return o["yb"] if o["side"] == "yes" else 1.0 - o["ya"]


def taker(o: dict):
    return Order(None)


def rest_touch(seconds: int) -> Policy:
    return lambda o: Order(round(_own_bid(o), 4), seconds)


def rest_inside(seconds: int) -> Policy:
    """One tick better than our touch; a one-tick spread has no inside, so it joins the touch."""
    def f(o: dict):
        own = _own_bid(o)
        if round((o["ya"] - o["yb"]) / bf.TICK) >= 2:
            own += bf.TICK
        return Order(round(own, 4), seconds)
    return f


def cross_if_edge(o: dict):
    """Cross only when the model probability beats the far touch plus the taker fee."""
    if o.get("p_yes") is None:
        return UNKNOWN
    price = bf.far_touch(o["side"], o["yb"], o["ya"])
    p = float(o["p_yes"]) if o["side"] == "yes" else 1.0 - float(o["p_yes"])
    return Order(None) if p - price - bf.fee_of(o["series"], price, 1, "taker") > 0 else None


HOW_BASELINE: Policy = taker
HOW_CANDIDATES: Dict[str, Policy] = {"rest_touch_20": rest_touch(20), "rest_touch_60": rest_touch(60), "rest_touch_300": rest_touch(300),
                                     "rest_inside_60": rest_inside(60), "cross_if_edge": cross_if_edge}


def value(policy: Policy, o: dict, prints: Optional[list], covered: Callable[[int], bool]):
    """(sure, maybe) net per contract of one policy on one opportunity, or None when unknown. ``covered(lifetime_s)`` says tape exists."""
    order = policy(o)
    if order == UNKNOWN:
        return None
    if order is None:
        return (0.0, 0.0)
    ts, yb, ya = order.quote or (o["ts"], o["yb"], o["ya"])
    d = bf.Decision(o["ticker"], o["side"], order.limit, o["arm"], ts, order.lifetime, 1)
    cov = order.limit is not None and covered(order.lifetime)
    res = bf.backfill(d, [(ts, yb, ya)], [], prints or [], tape_covered=cov)
    won = float(o["y"]) if o["side"] == "yes" else 1.0 - float(o["y"])
    if order.limit is None:
        if res["taker_fill"] != bf.YES:
            return None
        n = bf.net_per_contract(won, res["taker_price"], res["fee"], 1)
        return (n, n)
    state = res["resting"]
    if state == bf.NO:
        return (0.0, 0.0)
    if state not in (bf.SURE, bf.MAYBE):
        return None
    n = bf.net_per_contract(won, res["resting_price"], res["resting_fee"], 1)
    return (n, n) if state == bf.SURE else (0.0, n)


class Acc:
    """Per cell x candidate: game -> [n, sum diff sure, sum diff maybe], plus candidate / baseline totals."""

    def __init__(self) -> None:
        self.cells: Dict[tuple, dict] = {}

    def add(self, key: tuple, game: str, cand, base) -> None:
        c = self.cells.setdefault(key, {"g": defaultdict(lambda: [0, 0.0, 0.0]), "n": 0, "dropped": 0, "cand": [0.0, 0.0], "base": 0.0,
                                        "taken": 0})
        if cand is None or base is None:
            c["dropped"] += 1
            return
        g = c["g"][game]
        g[0] += 1
        g[1] += cand[0] - base[0]
        g[2] += cand[1] - base[1]
        c["n"] += 1
        c["cand"][0] += cand[0]
        c["cand"][1] += cand[1]
        c["base"] += base[0]

    def took(self, key: tuple) -> None:
        self.cells[key]["taken"] += 1


def run(opps, candidates: Dict[str, Policy], prints_of: Callable[[dict], Optional[list]], covered_of: Callable[[dict, int], bool],
        acc: Optional[Acc] = None, baseline: Policy = HOW_BASELINE) -> Acc:
    """Replay every candidate against the baseline on each unsealed opportunity."""
    acc = acc or Acc()
    for o in opps:
        if not unsealed(o["arm"], o["market_type"], o["start"]):
            continue
        prints = prints_of(o)
        cov = lambda s, o=o: covered_of(o, s)   # noqa: E731
        base = value(baseline, o, prints, cov)
        for name, pol in candidates.items():
            v = value(pol, o, prints, cov)
            order = pol(o)
            for cell in ("%s|%s" % (o["family"], o["arm"]), "ALL|%s" % o["arm"], "ALL|ALL"):
                acc.add((name, cell), o["game"], v, base)
                if v is not None and base is not None and order is not None:
                    acc.took((name, cell))
    return acc


def _p_value(games: list, i: int) -> float:
    """Two-sided normal p for the row mean being 0, cluster-robust (ratio estimator over games)."""
    n = sum(g[0] for g in games)
    m = sum(g[i] for g in games) / n
    G = len(games)
    se = math.sqrt(G / (G - 1) * sum((g[i] - m * g[0]) ** 2 for g in games)) / n
    if se <= 0:
        return 1.0 if m == 0 else 0.0
    return 2 * (1 - NormalDist().cdf(abs(m) / se))


def summarise(acc: Acc, q: float = Q, subsets: bool = False) -> List[dict]:
    """One row per candidate x cell. BH at ``q`` runs over every family x arm cell with >= MIN_GAMES games, per reading; ALL rows are
    description only. ``survivor`` needs a BH rejection and a positive difference under BOTH readings.
    ``subsets`` (W168.3 DESK-WHAT: a candidate trades a subset): pooled ALL cells are tested too (a family-level subset only exists
    there), and a cell where the subset is empty or is everything is not a comparison and is not tested."""
    rows = []
    for (name, cell), c in sorted(acc.cells.items()):
        games = list(c["g"].values())
        r = {"label": LABEL, "candidate": name, "cell": cell, "n": c["n"], "games": len(games), "dropped_unknown": c["dropped"],
             "taken": c["taken"]}
        if c["n"]:
            r["baseline_net"] = round(c["base"] / c["n"], 4)
            for i, reading in enumerate(READINGS):
                by = {k: [g[i + 1] / g[0]] * g[0] for k, g in c["g"].items()}   # same mean and same game resampling as the raw diffs
                d = {"net": round(c["cand"][i] / c["n"], 4), "diff": round(sum(g[i + 1] for g in games) / c["n"], 4)}
                if len(games) >= MIN_GAMES:
                    _, lo, hi = cluster_bootstrap(by)
                    d.update(lo=round(lo, 4), hi=round(hi, 4), p=_p_value(games, i + 1))
                r[reading] = d
        rows.append(r)
    tested = [r for r in rows if r["games"] >= MIN_GAMES
              and (0 < r["taken"] < r["n"] if subsets else not r["cell"].startswith("ALL|"))]
    for reading in READINGS:
        for r, rej in zip(tested, benjamini_hochberg([r[reading]["p"] for r in tested], q)):
            r[reading]["bh_reject"] = bool(rej)
    for r in tested:
        r["survivor"] = all(r[k]["bh_reject"] and r[k]["diff"] > 0 for k in READINGS)
    return rows
