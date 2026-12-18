"""Market-anchored draws (W161.2): reweight one ``GameDraws`` so its liquid legs land inside their quoted bid/ask bands, keeping the
engine's joint shape. Price = the market's probability + tested adjustments (operator 10-21): the market sets the levels of the liquid
lines, the engine supplies the dependence, so every alternate line, team total, prop and parlay then prices consistently with the market
from ONE draw set. Fair value only; challenger path; places no order.

METHOD ``exp_tilt.v1``. Weights are the minimum-KL (to the uniform draw weights) exponential tilt  w_i ∝ exp(sum_k mu_k s_k(x_i))  subject
to  lo_k <= sum_i w_i s_k(x_i) <= hi_k  for every anchoring leg k. The convex dual (minimise  log mean exp(mu.s) - a.lo + b.hi  over mu = a - b,
a, b >= 0; L-BFGS-B) has the inequality constraints built in: if the raw draws already sit inside every band the tilt is zero and the weights
are exactly uniform (identity).
SMOOTH STATISTICS ONLY. The tilt never sees a step indicator of a discrete outcome. ``s_k`` is the leg's statistic (the leg side's MARGIN for
a moneyline or spread, the TOTAL for a total) passed through a smooth normal CDF centred at the integer threshold minus 1/2 (the market's
x.5 strike), with bandwidth ``max(BW_SD * sd(stat), BW_MIN)`` (standardised by the draws' own spread, never below half a lattice step). The
constraint is on the TRUE leg (the pricer's own boolean array, ``price.leg_array``), so the surrogate's bias is removed by a fixed-point
correction: each round shifts the band by (true p - surrogate p) under the current weights until the true p is inside the band (``TOL``).
Margin and total are the only statistics, so team totals are NOT anchored; they are held-out legs priced from the tilted joint.

WHAT IS ANCHORED. The MAIN lines of the full game: the moneyline(s), the main spread, the main total (``select_main``: tightest two-sided
band, then greatest depth, then mid nearest 1/2). Quotes are first projected onto a consistent set (``quotes.project_consistent``; every
adjustment lands in ``residuals`` as ``proj:<ticker>``). Only point-in-time quotes count (``ts <= decision_ts``, age <= ``max_age_s``).

STATUS. ``ok`` = every anchoring band holds under ``w`` and ESS >= ``ess_floor``; ``no_quotes`` = nothing to anchor on (uniform weights);
``infeasible`` = the bands cannot all be met by any tilt of this family inside ``MU_MAX`` (uniform weights returned, best attempt's
residuals under ``try:`` keys); ``fallback_raw`` = bands met but ESS < ``ess_floor`` (uniform weights returned, the attempt's ESS in
``info:attempt_ess``). Fallback and infeasible rows price as the raw engine and are flagged, never silently anchored.

ESS FLOOR. The weighted probability of a leg near 1/2 has se ~ 0.5 / sqrt(ESS). The caller passes ``ess_floor``; ``default_ess_floor(n)`` =
max(400, 0.10 n): at ESS 400 the worst-case se is 2.5 c, about a typical full width of a main-line band on thin books, so anything weaker
would blur the very bands being matched; the 10% share is a starting point and the acceptance run reports fallback rates at 5% / 10% / 25%.

PUSHES. Legs are the pricer's own (``>= N`` on integers, win = margin >= 1, a tie pays neither side). When the draws contain ties and a
moneyline is anchored, ``residuals["info:tie_mass"]`` records the tie probability (home + away ML then sum to 1 - tie mass; GG-2084
overtime settlement is 161.5's, not changed here).
"""
from __future__ import annotations

from dataclasses import dataclass
from math import erf, sqrt
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as P
from prediction_market_bot.board_draws import quotes as Q
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.quant import sgp as S

BW_SD, BW_MIN = 0.15, 0.5
TOL = 1e-3               # a weighted leg p within TOL of its band counts as inside
MU_MAX = 60.0
MAX_ROUNDS = 25
INNER = 0.10             # aim at the band shrunk by this share of its width each side so the solution is not parked on an edge


@dataclass(frozen=True)
class AnchoredDraws:
    draws: GameDraws
    w: np.ndarray                              # (n,) weights, >= 0, sum to 1, same draw index
    ess: float
    status: str                                # "ok" | "fallback_raw" | "infeasible" | "no_quotes"
    anchored_on: tuple                         # tickers whose quotes set the tilt
    residuals: Mapping[str, float]             # anchored p minus the nearest edge of the quote's band (0 when inside); proj:/info:/try: extras
    quotes_stamp: Mapping[str, str]            # ticker -> "source @ ts"
    method: str = "exp_tilt.v1"


def default_ess_floor(n: int) -> float:
    return max(400.0, 0.10 * n)


def select_main(quotes: Sequence[Q.Quote], g: Optional[GameDraws] = None) -> Dict[str, List[Q.Quote]]:
    """{"ml": [...], "spread": [q], "total": [q]} of one game's full-game quotes. ML: every moneyline with at least one side. Spread and
    total: the tightest two-sided band, ties by greater depth (unknown = -1), then mid nearest 0.5, then ticker."""
    out: Dict[str, List[Q.Quote]] = {"ml": [], "spread": [], "total": []}
    cand: Dict[str, list] = {"spread": [], "total": []}
    for q in quotes:
        l = L.parse_ticker(q.ticker)
        if l.kind is None or l.period is not None or not l.yes:
            continue
        if g is not None and not P._same_game(g, l):
            continue
        if l.kind == "ml":
            out["ml"].append(q)
        elif l.kind in cand and Q.two_sided(q):
            lo, hi = Q.band(q)
            cand[l.kind].append(((hi - lo), -(q.depth if q.depth is not None else -1), abs((lo + hi) / 2 - 0.5), q.ticker, q))
    for k, v in cand.items():
        if v:
            out[k] = [min(v, key=lambda t: t[:4])[4]]
    return out


def _stat(g: GameDraws, l: L.Leg) -> Tuple[np.ndarray, float]:
    h, a = np.asarray(g.home, float), np.asarray(g.away, float)
    if l.kind == "total":
        return h + a, l.line - 0.5
    m = (h - a) if l.side == "home" else (a - h)
    return m, (1.0 if l.kind == "ml" else l.line) - 0.5


def _surrogate(v: np.ndarray, c: float) -> np.ndarray:
    return ndtr((v - c) / max(BW_SD * float(v.std()), BW_MIN))


def _uniform(g: GameDraws, status: str, on: tuple, res: Mapping[str, float], stamp: Mapping[str, str]) -> AnchoredDraws:
    n = g.n
    return AnchoredDraws(g, np.full(n, 1.0 / n), float(n), status, on, dict(res), dict(stamp))


def _solve_dual(Smat: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    n, k = Smat.shape

    def f(z):
        mu = z[:k] - z[k:]
        e = Smat @ mu
        m = e.max()
        ex = np.exp(e - m)
        lz = m + np.log(ex.mean())
        w = ex / ex.sum()
        ps = w @ Smat
        val = lz - z[:k] @ lo + z[k:] @ hi
        return val, np.concatenate([ps - lo, hi - ps])

    z = minimize(f, np.zeros(2 * k), jac=True, method="L-BFGS-B", bounds=[(0.0, MU_MAX)] * (2 * k), options=dict(maxiter=300)).x
    mu = z[:k] - z[k:]
    e = Smat @ mu
    w = np.exp(e - e.max())
    return w / w.sum()


def anchor(g: GameDraws, quotes: Sequence[Q.Quote], *, decision_ts: str, ess_floor: float, max_age_s: int) -> AnchoredDraws:
    t = Q.parse_ts(decision_ts)
    ok = [q for q in quotes if Q.parse_ts(q.ts) <= t and t - Q.parse_ts(q.ts) <= max_age_s]
    latest: Dict[str, Q.Quote] = {}
    for q in ok:
        if q.ticker not in latest or Q.parse_ts(q.ts) >= Q.parse_ts(latest[q.ticker].ts):
            latest[q.ticker] = q
    gq = [q for q in latest.values() if P._same_game(g, L.parse_ticker(q.ticker))]
    stamp = {q.ticker: f"{q.source} @ {q.ts}" for q in gq}
    proj, res = Q.project_consistent(gq, sport=g.sport)
    main = select_main(proj, g)
    chosen = main["ml"] + main["spread"] + main["total"]
    if not chosen:
        return _uniform(g, "no_quotes", (), res, stamp)

    items = []                                  # (ticker, leg, true bool array, stat, centre, lo, hi)
    for q in chosen:
        l = L.parse_ticker(q.ticker)
        arr, why = P.leg_array(g, l)
        if arr is None:
            continue
        v, c = _stat(g, l)
        lo, hi = Q.band(q)
        items.append((q.ticker, l, arr, v, c, lo, hi))
    if not items:
        return _uniform(g, "no_quotes", (), res, stamp)
    on = tuple(i[0] for i in items)
    n = g.n
    if any(i[1].kind == "ml" for i in items):
        res["info:tie_mass"] = float(np.mean(np.asarray(g.home) == np.asarray(g.away)))

    X = np.vstack([i[2] for i in items]).astype(float)               # (k, n) true indicators
    Sm = np.column_stack([_surrogate(i[3], i[4]) for i in items])    # (n, k) smooth surrogates
    LO = np.array([i[5] for i in items])
    HI = np.array([i[6] for i in items])
    wid = HI - LO

    def residual(w: np.ndarray) -> np.ndarray:
        p = X @ w
        return np.maximum(np.maximum(LO - p, p - HI), 0.0)

    u = np.full(n, 1.0 / n)
    if residual(u).max() <= 1e-12:               # raw draws already inside every band: identity
        res.update({tk: 0.0 for tk in on})
        return AnchoredDraws(g, u, float(n), "ok", on, res, stamp)

    delta = X @ u - Sm.T @ u
    best_w, best_r = u, float(residual(u).max())
    w = u
    for _ in range(MAX_ROUNDS):
        lo_t = np.clip(LO + INNER * wid - delta, 1e-6, 1 - 1e-6)
        hi_t = np.clip(HI - INNER * wid - delta, 1e-6, 1 - 1e-6)
        hi_t = np.maximum(hi_t, lo_t)
        w = _solve_dual(Sm, lo_t, hi_t)
        r = float(residual(w).max())
        if r < best_r:
            best_w, best_r = w, r
        if r <= TOL * 0.5:
            break
        delta = X @ w - Sm.T @ w
    w = best_w
    p = X @ w
    r_try = {tk: float(pi - np.clip(pi, lo, hi)) for tk, pi, lo, hi in zip(on, p, LO, HI)}
    a_ess = S.ess(w)
    if best_r > TOL:
        res.update({f"try:{tk}": v for tk, v in r_try.items()})
        return _uniform(g, "infeasible", on, res, stamp)
    if a_ess < ess_floor:
        res["info:attempt_ess"] = a_ess
        res.update({f"try:{tk}": v for tk, v in r_try.items()})
        out = _uniform(g, "fallback_raw", on, res, stamp)
        pu = X @ out.w
        out.residuals.update({tk: float(pi - np.clip(pi, lo, hi)) for tk, pi, lo, hi in zip(on, pu, LO, HI)})
        return out
    res.update(r_try)
    return AnchoredDraws(g, w, a_ess, "ok", on, res, stamp)
