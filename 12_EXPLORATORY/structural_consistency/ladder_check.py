"""W170.2 (EXPLORATORY): do one game's Kalshi ladders contradict each other after fee and spread?

Price-only and prediction-free. Every check is a static portfolio of BUYS at the touch (YES at yes_ask, NO at 1 - yes_bid, one contract each)
whose payoff is at least ``floor`` dollars in EVERY final score. ``net = floor - sum(price) - sum(fee)``; net > 0 is a violation takeable at
the quoted touch. Nothing here reads a result, a settlement, a shadow row or a ledger.

Notation per game: X is one team, Y the other; X, Y = final scores; M = X - Y; T = X + Y. Strikes are inclusive (``legs.STRIKE_RULE`` = gte):
spread ``X N`` is M >= N, total ``N`` is T >= N, team total ``X N`` is X >= N, the moneyline is M >= 1 (an NFL tie pays 0.50 on each side).

Family pairs (``PAIRS``), each with the portfolio and why its floor is 1:
  mono_spread / mono_total / mono_tt  j < k: YES(j) + NO(k), since (>= k) implies (>= j)
  excl_spread   NO spread_X_j + NO spread_Y_k: both teams cannot win by 1+
  excl_ml       YES ml_X + YES ml_Y, or NO ml_X + NO ml_Y
  ml_spread     YES ml_X + NO spread_X_k, or NO ml_Y + NO spread_X_k: winning by k implies winning
  tt_total      NO tt_X_a + NO tt_Y_b + YES total_t (t <= a+b); or YES tt_X_a + YES tt_Y_b + NO total_t (t >= a+b-1)
  tt_total_margin (team total vs total plus spread / moneyline, the margin x total dependence), with margin strike m:
                YES tt_X_a + NO total_t + NO margin_X_m   (t+m >= 2a-1)
                NO tt_X_a + YES total_t + YES margin_X_m  (t+m <= 2a+1)
                NO tt_X_a + YES total_t + NO margin_Y_m   (t <= 2a+m)
                YES tt_X_a + NO total_t + YES margin_Y_m  (t >= 2a+m-2)
``margin`` is the spreads, plus the moneyline (m = 1) where no tie exists (NBA, NHL). The tests brute-force every portfolio over a score grid.
"""
from __future__ import annotations

from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

import numpy as np

ARM = "STRUCTURE"
YES, NO = 1, 0
PAIRS = ("mono_spread", "mono_total", "mono_tt", "excl_spread", "excl_ml", "ml_spread", "tt_total", "tt_total_margin")
EPS = 1e-9


class C(NamedTuple):
    ticker: str
    series: str
    kind: str                 # ml | spread | total | team_total
    side: Optional[str]       # home | away | None (total)
    line: float
    bid: Optional[float]      # yes bid
    ask: Optional[float]      # yes ask


class Hit(NamedTuple):
    pair: str
    net: float                          # dollars per one contract of every leg, best portfolio of this family pair
    n_combos: int                       # portfolios of this family pair with net > 0
    legs: Tuple[Tuple[str, int], ...]   # (ticker, YES|NO) of the best one


def price_of(c: C, side: int) -> Optional[float]:
    """The touch price to BUY ``side``; None when that side has no offer (ask 1 or 0, bid 0) or the book is crossed."""
    if c.bid is not None and c.ask is not None and c.bid > c.ask + EPS:
        return None
    p = c.ask if side == YES else (None if c.bid is None else 1.0 - c.bid)
    return round(p, 6) if p is not None and EPS < p < 1.0 - EPS else None


class _Col(NamedTuple):
    cost: np.ndarray    # price + fee, +inf where not buyable
    line: np.ndarray
    cs: list            # the contracts
    side: int


def _col(cs: List[C], side: int, fee: Callable[[str, float], float]) -> _Col:
    cost = []
    for c in cs:
        p = price_of(c, side)
        cost.append(np.inf if p is None else p + fee(c.series, p))
    return _Col(np.array(cost, dtype=float), np.array([c.line for c in cs], dtype=float), cs, side)


class _Acc:
    def __init__(self) -> None:
        self.best: Dict[str, Tuple[float, tuple]] = {}
        self.n: Dict[str, int] = {}

    def add(self, pair: str, cols: Tuple[_Col, ...], cond=None) -> None:
        if any(len(c.cs) == 0 for c in cols):
            return
        k = len(cols)
        shape = [[1] * k for _ in range(k)]
        for i, c in enumerate(cols):
            shape[i][i] = len(c.cs)
        cost = sum(c.cost.reshape(shape[i]) for i, c in enumerate(cols))
        net = 1.0 - cost
        if cond is not None:
            net = np.where(cond(*[c.line.reshape(shape[i]) for i, c in enumerate(cols)]), net, -np.inf)
        hit = net > EPS
        n = int(hit.sum())
        if not n:
            return
        self.n[pair] = self.n.get(pair, 0) + n
        idx = np.unravel_index(int(np.argmax(net)), net.shape)
        v = float(net[idx])
        if pair not in self.best or v > self.best[pair][0]:
            self.best[pair] = (v, tuple((c.cs[idx[i]].ticker, c.side) for i, c in enumerate(cols)))

    def hits(self) -> List[Hit]:
        return [Hit(p, self.best[p][0], self.n[p], self.best[p][1]) for p in PAIRS if p in self.best]


def check_snapshot(contracts: List[C], sport: str, fee: Callable[[str, float], float]) -> Tuple[List[Hit], Dict[str, bool]]:
    """(violations per family pair, which family pairs had at least one complete portfolio to test) for one (game, run_ts)."""
    sides = ("home", "away")
    ml = {s: [c for c in contracts if c.kind == "ml" and c.side == s] for s in sides}
    sp = {s: [c for c in contracts if c.kind == "spread" and c.side == s] for s in sides}
    tt = {s: [c for c in contracts if c.kind == "team_total" and c.side == s] for s in sides}
    tot = [c for c in contracts if c.kind == "total"]

    def col(cs, side):
        return _col(cs, side, fee)

    mly = {s: col(ml[s], YES) for s in sides}
    mln = {s: col(ml[s], NO) for s in sides}
    spy = {s: col(sp[s], YES) for s in sides}
    spn = {s: col(sp[s], NO) for s in sides}
    tty = {s: col(tt[s], YES) for s in sides}
    ttn = {s: col(tt[s], NO) for s in sides}
    ty, tn = col(tot, YES), col(tot, NO)
    mar = {s: sp[s] + (ml[s] if sport != "nfl" else []) for s in sides}
    my = {s: col(mar[s], YES) for s in sides}
    mn = {s: col(mar[s], NO) for s in sides}
    acc = _Acc()
    below = lambda j, k: j < k
    acc.add("mono_total", (ty, tn), below)
    for x, y in (("home", "away"), ("away", "home")):
        acc.add("mono_spread", (spy[x], spn[x]), below)
        acc.add("mono_tt", (tty[x], ttn[x]), below)
        acc.add("ml_spread", (mly[x], spn[x]))
        acc.add("ml_spread", (mln[y], spn[x]))
        acc.add("tt_total_margin", (tty[x], tn, mn[x]), lambda a, t, m: t + m >= 2 * a - 1)
        acc.add("tt_total_margin", (ttn[x], ty, my[x]), lambda a, t, m: t + m <= 2 * a + 1)
        acc.add("tt_total_margin", (ttn[x], ty, mn[y]), lambda a, t, m: t <= 2 * a + m)
        acc.add("tt_total_margin", (tty[x], tn, my[y]), lambda a, t, m: t >= 2 * a + m - 2)
    acc.add("excl_spread", (spn["home"], spn["away"]))
    acc.add("excl_ml", (mly["home"], mly["away"]))
    acc.add("excl_ml", (mln["home"], mln["away"]))
    acc.add("tt_total", (ttn["home"], ttn["away"], ty), lambda a, b, t: t <= a + b)
    acc.add("tt_total", (tty["home"], tty["away"], tn), lambda a, b, t: t >= a + b - 1)
    tested = {
        "mono_total": len(tot) > 1,
        "mono_spread": any(len(sp[s]) > 1 for s in sides),
        "mono_tt": any(len(tt[s]) > 1 for s in sides),
        "excl_spread": bool(sp["home"] and sp["away"]),
        "excl_ml": bool(ml["home"] and ml["away"]),
        "ml_spread": any(sp[x] and (ml["home"] or ml["away"]) for x in sides),
        "tt_total": bool(tt["home"] and tt["away"] and tot),
        "tt_total_margin": bool(tot and any(tt[x] and (mar["home"] or mar["away"]) for x in sides)),
    }
    return acc.hits(), tested


def net_of(legs, by_ticker: Dict[str, C], fee: Callable[[str, float], float]) -> Optional[float]:
    """The same portfolio re-priced on another snapshot's quotes; None when a leg is missing or not buyable there."""
    cost = 0.0
    for tk, side in legs:
        c = by_ticker.get(tk)
        p = None if c is None else price_of(c, side)
        if p is None:
            return None
        cost += p + fee(c.series, p)
    return 1.0 - cost
