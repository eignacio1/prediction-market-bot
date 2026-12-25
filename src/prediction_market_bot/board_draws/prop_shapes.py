"""W165.5 (updated W166.1) — the frozen route table (sport, stat) -> the measured SHAPE that prices a player-prop ladder, and the selector that applies it.

Why. Four waves measured, per stat, which shape prices a prop ladder best at the market's own level (W163.2 NFL, W164.4 NHL, W165.4 NBA; W162.2 first; report
only, no verdicts). "Does not beat the market" is a routing result: it tells the tree which pricing shape a leaf gets. Until now nothing used those
findings. ``ROUTES`` is that table, frozen, with the evidence id on every row; ``price_prop_ladder`` is the selector that prices a ladder by the
row of its (sport, stat). Challenger only: it logs, it places nothing, Kelly 0, default OFF (``PM_BOARD_PROP_SHAPES``).

Shapes (every generic shape takes its LEVEL from the ladder's main rung, exactly as 163.2 / 164.4 did: the two-sided rung whose mid is nearest 0.5, ties
to the lower line; the family's mean is solved so that P(stat >= main line) equals that mid, then every other rung is priced from the family):
  engine_rung       the engine's own player draws, tilted to the main rung's mid (engine SHAPE at the market's LEVEL), through
                    ``anchor(..., player_rungs=True)`` fed ONE point quote (bid = ask = the clipped mid): that is the version 163.2 scored and 164.2 proved
                    equal to it to 1e-8. Needs a ``GameDraws`` that carries the player; else the row's ``fallback`` generic prices it, and says so.
  hurdle_lognormal  P(0) = pi0, body lognormal(sigma).            hurdle_gamma   P(0) = pi0, body gamma(k).
  poisson           the plain count family, untuned.              nb             zero-inflated negative binomial; ``alpha`` (var = mu + alpha mu^2) or
                                                                                 ``cv`` (162.2's stand-in: var = max(mu, (cv mu)^2)).
  normal            162.2's truncated normal on yards with a fixed CV.
  engine_raw        the engine's own player draws, uniform weights, no quote used (NFL anytime TD: one rung per player, W175.1).

Frozen. A row of ``ROUTES`` is never edited: changing one means a NEW evidence id (a test pins every row's id and params to this file's digest).
A (sport, stat) with no row is ``unmeasured``: the generic at market level (``DEFAULT``), flagged, with the next measurement it needs in ``NEXT_MEASUREMENT``.
No fee, spread or fill is applied here: this is a probability, not a trade.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Callable, Dict, Iterable, Mapping, Optional, Sequence

import numpy as np
from scipy.optimize import brentq
from scipy.special import betainc, gammaincc, gammainccinv, ndtr, ndtri, pdtrc  # W178.4: scipy.stats cost 16 MB on the box

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import quotes as Q

SWITCH = "PM_BOARD_PROP_SHAPES"        # "on" = the challenger prices prop rows by their route and fills the shape columns. Default OFF.
CLIP = 0.005                          # 163.2's clip on the level probability, and the scoring clip
SHAPES = ("engine_rung", "hurdle_lognormal", "hurdle_gamma", "poisson", "nb", "normal", "engine_raw")
YARDS_SHAPES = ("hurdle_lognormal", "hurdle_gamma", "normal")
COUNT_SHAPES = ("poisson", "nb")

# --- the frozen table -------------------------------------------------------------------------------------------------------------------------------
# key (sport, leg stat as legs.py names it). value: shape, params, fallback (a generic row, used only by engine_rung when the draws cannot carry the
# player), evidence {id, games, ...}, routing (the words), measured True.
ROUTES: Dict[tuple, dict] = {
    # --- NFL, W163.2 (30 held-out games, 2025 weeks 15-17; parameters picked on weeks 13-14 only; RESULT_W163_2.md, result_w163_2.json) -------------
    ("nfl", "RECYDS"): dict(
        shape="engine_rung", params={}, fallback=dict(shape="hurdle_lognormal", params=dict(pi0=0.08, sigma=1.1)), status="routed",
        evidence=dict(id="W163.2", games=30, rows=1178, logloss="engine_rung .6023 / best generic .6207 / mid .5944; engine_rung - better -0.018 [-0.033, -0.004]"),
        vs_mid=dict(delta=0.008, lo=-0.009, hi=0.025),
        routing="engine shape at the market's level (beats the best generic family by 0.018, interval off zero; engine_rung - mid +0.008 [-0.009, +0.025])"),
    ("nfl", "REC"): dict(
        shape="engine_rung", params={}, fallback=dict(shape="nb", params=dict(pi0=0.10, alpha=0.0)), status="routed",
        evidence=dict(id="W163.2", games=30, rows=821, logloss="engine_rung .5396 / best generic .5684 / mid .5437; engine_rung - better -0.029 [-0.058, -0.002]"),
        vs_mid=dict(delta=-0.004, lo=-0.022, hi=0.014),
        routing="engine shape at the market's level (leads the generic zero-inflated Poisson by 0.029, interval off zero; engine_rung - mid -0.004 [-0.022, +0.014])"),
    ("nfl", "RSHYDS"): dict(
        shape="hurdle_lognormal", params=dict(pi0=0.0, sigma=1.1), fallback=None, status="provisional",
        evidence=dict(id="W163.2", games=29, rows=633, logloss="hurdle .5978 / mid .5973; hurdle - mid +0.0005 [-0.022, +0.022]"),
        vs_mid=dict(delta=0.0005, lo=-0.022, hi=0.022),
        routing="the generic zero-inflated lognormal suffices (equals the market; engine_rung - better -0.021 [-0.046, +0.002] touches zero, so the engine is not yet separable)"),
    ("nfl", "PASSYDS"): dict(
        shape="hurdle_gamma", params=dict(pi0=0.0, k=7.0), fallback=None, status="provisional",
        evidence=dict(id="W163.2", games=30, rows=445, logloss="gamma .5021 / mid .5132; gamma - mid -0.011 [-0.055, +0.029]; everything within noise"),
        vs_mid=dict(delta=-0.011, lo=-0.055, hi=0.029),
        routing="the generic shape suffices (all columns within noise of the mid; k = 7 is the selection grid's edge)"),
    # --- NFL anytime TD, W175.1 (133 judge games of 2025, alternate games fit/judge; 12_EXPLORATORY/nfl_props_live/td_score.py, td_score.json) ------
    # One rung per player, so there is no main rung to take a level from without handing back the TD mid: the row is the engine's own P(x >= line),
    # never tilted to any quote. It loses to the mid. Provisional = never ordered by H-PROPS-SHAPE-1.
    ("nfl", "TD"): dict(
        shape="engine_raw", params={}, fallback=None, status="provisional",
        evidence=dict(id="W175.1", games=133, rows=274, logloss="engine raw .5389 / anchored to game lines .5391 / two-number calibrations .5421-.5437 / mid .5085; raw - mid +0.0305 [+0.0060, +0.0535]"),
        vs_mid=dict(delta=0.0305, lo=0.0060, hi=0.0535),
        routing="the engine's own touchdown probability, logged beside the mid; it is worse than the mid, so it routes to no bet"),
    # --- NHL, W164.4 (227 scoring games 2026-11-18 .. 12-18; parameters picked on the first 224; RESULT_W164_4.md) ---------------------------------
    ("nhl", "goals"): dict(
        shape="poisson", params={}, fallback=None, status="routed",
        evidence=dict(id="W164.4", games=227, rows=3611, logloss="poisson .1365 / mid .1364; poisson - mid +0.0001 [-0.0010, +0.0012]"),
        vs_mid=dict(delta=0.0001, lo=-0.0010, hi=0.0012),
        routing="the generic Poisson at the 1+ level suffices (equals the market; a tuned NB and the engine shape add nothing)"),
    ("nhl", "points"): dict(
        shape="poisson", params={}, fallback=None, status="routed",
        evidence=dict(id="W164.4", games=227, rows=5374, logloss="poisson .3390 / mid .3409; poisson - mid -0.0018 [-0.0028, -0.0008]"),
        vs_mid=dict(delta=-0.0018, lo=-0.0028, hi=-0.0008),
        routing="the generic Poisson at the market's main-rung level (a small shape the 2+/3+ rungs do not carry; engine shape does not add to it)"),
    # --- NBA, W165.4 (92 games, 1-13 Apr 2026; family chosen on the earlier 46 games, scored on the later 46; RESULT_W165_4_NBA.md) -----------------
    # The shape slot only: every NBA stat is "ride the market" (no column beats the mid on any stat). One fortnight of one season: provisional everywhere.
    ("nba", "points"): dict(
        shape="hurdle_lognormal", params=dict(pi0=0.08, sigma=0.35), fallback=None, status="provisional",
        evidence=dict(id="W165.4", games=46, rows=510, logloss="better .016 above the mid [+0.002, +0.030]; engine_rung - better -0.001 [-0.020, +0.021]; engine - mid +0.060 [+0.018, +0.110]"),
        vs_mid=dict(delta=0.016, lo=0.002, hi=0.030),
        routing="ride the market; the shape slot is the generic lognormal at the main-rung level (engine and generic both lose to the mid; the engine's own level is +0.060 behind)"),
    ("nba", "rebounds"): dict(
        shape="engine_rung", params={}, fallback=dict(shape="nb", params=dict(pi0=0.05, alpha=0.05)), status="provisional",
        evidence=dict(id="W165.4", games=42, rows=486, logloss="engine_rung - better -0.041 [-0.099, +0.001] (Brier -0.009 [-0.020, -0.0003]); engine_rung - mid +0.012 [-0.012, +0.043]"),
        vs_mid=dict(delta=0.012, lo=-0.012, hi=0.043),
        routing="ride the market with the engine shape at the market's level as the shape slot (best shape tested, borderline on log loss, clear on Brier; does not beat the mid)"),
    ("nba", "assists"): dict(
        shape="nb", params=dict(pi0=0.0, alpha=0.05), fallback=None, status="provisional",
        evidence=dict(id="W165.4", games=46, rows=334, logloss="better - mid +0.002 [-0.021, +0.031]; better - normal -0.011 [-0.020, -0.003]"),
        vs_mid=dict(delta=0.002, lo=-0.021, hi=0.031),
        routing="ride the market; the generic NB at the main-rung level suffices (everything inside noise of the mid)"),
    ("nba", "threes"): dict(
        shape="poisson", params={}, fallback=None, status="provisional",
        evidence=dict(id="W165.4", games=46, rows=305, logloss="poisson - mid +0.004 [-0.005, +0.013]; engine_rung - better +0.016 [-0.004, +0.039]"),
        vs_mid=dict(delta=0.004, lo=-0.005, hi=0.013),
        routing="ride the market; Poisson at the main rung equals the mid (the engine, both forms, is behind)"),
}
STATUSES = ("routed", "provisional", "unmeasured")
# STATUS RULE (this table's own definition; a row's status is part of the frozen row). routed = the chosen shape's win over its best alternative has a 90% game-clustered
# interval off zero, OR it is the market-matching generic and the evidence is >= 100 held-out games. provisional = measured, but on fewer than 100 games with no
# separated win (the shape is the best available, the sample is thin). unmeasured = no row: the generic default at market level.
for _r in ROUTES.values():
    _r["measured"] = True

# --- the unmeasured default and what each unmeasured pair needs next ----------------------------------------------------------------------------------
# Counts: the plain Poisson. Yards-type stats (name ends YDS): Poisson is far too narrow on a yards scale, so the default is the lognormal 163.2 chose for
# RSHYDS (pi0 0, sigma 1.1) -- BORROWED, not measured for the stat, and flagged the same way.
DEFAULT_COUNT = dict(shape="poisson", params={})
DEFAULT_YARDS = dict(shape="hurdle_lognormal", params=dict(pi0=0.0, sigma=1.1))
DEFAULT_EVIDENCE_ID = "unmeasured"
NEXT_MEASUREMENT = {
    ("nba", "*"): "162.2's engine columns on the box (engine vs stand-in vs mid, engine_rung) for points / rebounds / assists / threes; then the same table for steals, blocks, "
                  "FTM and the derived PRA / PR / PA / RA / stocks (a sum of dependent draws is not Poisson; score them before trusting a default)",
    ("nfl", "*"): "163.2's TO RUN collection (244 games: Oct-Nov 2025 and 2026 pre-floor) for the four measured stats; PASSTDS / PASSATT / PASSCOMP / PASSINT / RSHATT / RRYDS "
                  "have no ladder collected yet: collect.py on those series, then shape.select on weeks before the scoring window",
    ("nhl", "*"): "164.4's TO RUN collection (1,014 games, 2025-26 and 2026-09-30..10-14) with KXNHLAST (assists) and KXNHLSAVE (saves) added; shots on goal has no Kalshi series",
    ("mlb", "*"): "no MLB player-prop shape measurement exists; MLB is idle until 2027 and its 2026 rows are the look-back corpus: one 163.2-style shape run on KXMLBHIT / KXMLBKS / KXMLBTB / HR / RBI",
}


def route_for(sport: str, stat: str) -> dict:
    """The route row for (sport, stat); the unmeasured default (flagged) when there is none. The returned dict is a copy."""
    r = ROUTES.get((sport, stat))
    if r is not None:
        return {**r, "sport": sport, "stat": stat}
    base = DEFAULT_YARDS if str(stat).upper().endswith("YDS") else DEFAULT_COUNT
    return {**base, "fallback": None, "measured": False, "status": "unmeasured", "vs_mid": None, "sport": sport, "stat": stat,
            "evidence": dict(id=DEFAULT_EVIDENCE_ID, games=0, rows=0, logloss=None),
            "routing": "unmeasured: the generic at market level", "next_measurement": NEXT_MEASUREMENT.get((sport, "*"), "a shape measurement for this sport")}


def evidence_label(route: Mapping) -> str:
    e = route["evidence"]
    return e["id"] if not route["measured"] else f'{e["id"]} n={e["games"]}g'


def table_digest() -> str:
    """sha256 of the frozen table (a test pins it: change a row and it must carry a new evidence id and a new digest)."""
    return hashlib.sha256(json.dumps({f"{k[0]}|{k[1]}": v for k, v in sorted(ROUTES.items())}, sort_keys=True, default=str).encode()).hexdigest()


# --- generic families (ported from 12_EXPLORATORY/nfl_props_shape/shape.py, nhl_props_shape/shape.py and props_parlays/ppl.py; tests pin the match) -----
def _clip(p: float) -> float:
    return min(max(p, CLIP), 1 - CLIP)


def _q(p: float, pi0: float) -> float:
    return min(max(p / (1 - pi0), 1e-6), 1 - 1e-6)


def _poisson_sf(j: float, mu: float) -> float:
    """P(X > j), as ``scipy.stats.poisson.sf``."""
    j = math.floor(j)
    return 1.0 if j < 0 else float(pdtrc(j, mu))


def _nbinom_sf(j: float, n: float, p: float) -> float:
    """P(X > j), as ``scipy.stats.nbinom.sf`` (``n`` need not be whole)."""
    j = math.floor(j)
    return 1.0 if j < 0 else float(betainc(j + 1, n, 1 - p))


def p_hurdle_lognormal(line_main: float, p_main: float, line: float, *, pi0: float, sigma: float) -> Optional[float]:
    q = _q(_clip(p_main), pi0)
    xm = max(line_main - 0.5, 0.5)
    m = math.log(xm) + sigma * ndtri(q)
    return float((1 - pi0) * ndtr((m - math.log(max(line - 0.5, 1e-9))) / sigma))


def p_hurdle_gamma(line_main: float, p_main: float, line: float, *, pi0: float, k: float) -> Optional[float]:
    q = _q(_clip(p_main), pi0)
    xm = max(line_main - 0.5, 0.5)
    scale = xm / gammainccinv(k, q)
    return float((1 - pi0) * gammaincc(k, max(line - 0.5, 1e-9) / scale))


def _nb_sf_alpha(k: float, mu: float, alpha: float) -> float:
    if alpha <= 1e-9:
        return _poisson_sf(k - 1, mu)
    r = 1 / alpha
    return _nbinom_sf(k - 1, r, r / (r + mu))


def _nb_sf_cv(k: float, mu: float, cv: float) -> float:
    var = max(mu, (cv * mu) ** 2)                       # 162.2's stand-in
    if var <= mu * (1 + 1e-9):
        return _poisson_sf(k - 1, mu)
    n = mu * mu / (var - mu)
    return _nbinom_sf(k - 1, n, mu / var)


def p_count(line_main: float, p_main: float, line: float, *, pi0: float = 0.0, alpha: float = 0.0, cv: Optional[float] = None) -> Optional[float]:
    """Zero-inflated NB (``alpha``) or 162.2's fixed-CV NB (``cv``): P(X >= k) = (1 - pi0) SF(k) for k >= 1, the mean solved at the main rung."""
    q = _q(_clip(p_main), pi0)
    sf = (lambda k, mu: _nb_sf_cv(k, mu, cv)) if cv is not None else (lambda k, mu: _nb_sf_alpha(k, mu, alpha))
    try:
        mu = brentq(lambda m: sf(line_main, m) - q, 1e-4, 400.0, xtol=1e-7)
    except ValueError:
        return None
    return (1 - pi0) * sf(line, mu) if line >= 1 else 1.0


def p_normal(line_main: float, p_main: float, line: float, *, cv: float) -> Optional[float]:
    """162.2's yards stand-in: normal truncated at 0 on the integer lattice, sd = cv x mean."""
    def sf(k, mu):
        sd = max(cv * mu, 1e-6)
        z0 = ndtr((-0.5 - mu) / sd)
        return float(max(ndtr((mu - k + 0.5) / sd) / max(1 - z0, 1e-12), 0.0)) if k > 0 else 1.0
    p0 = _clip(p_main)
    try:
        mu = brentq(lambda m: sf(line_main, m) - p0, 1e-3, 5000.0, xtol=1e-6)
    except ValueError:
        return None
    return sf(line, mu)


def generic_p(shape: str, params: Mapping, line_main: float, p_main: float, line: float) -> Optional[float]:
    """P(stat >= line) from a generic family whose level is solved at (line_main, p_main). None when the level cannot be solved."""
    if shape == "hurdle_lognormal":
        return p_hurdle_lognormal(line_main, p_main, line, **params)
    if shape == "hurdle_gamma":
        return p_hurdle_gamma(line_main, p_main, line, **params)
    if shape == "poisson":
        return p_count(line_main, p_main, line, pi0=0.0, alpha=0.0)
    if shape == "nb":
        return p_count(line_main, p_main, line, **params)
    if shape == "normal":
        return p_normal(line_main, p_main, line, **params)
    raise ValueError(f"not a generic shape: {shape!r}")


# --- the selector ------------------------------------------------------------------------------------------------------------------------------------
def pick_main(quotes: Sequence[Q.Quote]) -> Optional[Q.Quote]:
    """163.2's main rung: of the two-sided rungs, the one whose mid is nearest 0.5; ties to the lower line. Uses no outcome."""
    two = [q for q in quotes if Q.two_sided(q)]
    if not two:
        return None
    return min(two, key=lambda q: (abs((q.yes_bid + q.yes_ask) / 2 - 0.5), L.parse_ticker(q.ticker).line))


def _ladder_of(quotes: Iterable[Q.Quote], leg: L.Leg) -> list:
    """The quotes that are rungs of THIS ladder: same game, side, player and stat; a plain game-length yes leg."""
    out = []
    for q in quotes:
        l = L.parse_ticker(q.ticker)
        if l.kind == "player" and l.period is None and l.yes and (l.game_key, l.side, l.player, l.stat) == (leg.game_key, leg.side, leg.player, leg.stat):
            out.append(q)
    return out


def _two_bucket(x: np.ndarray, w: np.ndarray, line_main: float, p_main: float) -> Optional[np.ndarray]:
    """The exact minimum-KL (to ``w``) reweighting that puts P(x >= line_main) at ``p_main``: mass above / below the main rung is rescaled to (p, 1 - p), the
    shape inside each side kept (163.2's ``engine_rung_p``; ``anchor(player_rungs=True)`` returns the same weights from a uniform base, W164.2). None when ``w``
    has no mass on one side of the rung (the engine cannot be tilted to a level it never reaches)."""
    ind = np.asarray(x) >= line_main
    p0 = float((w * ind).sum())
    if p0 <= 1e-9 or p0 >= 1 - 1e-9:
        return None
    p = _clip(p_main)
    return np.where(ind, w * p / p0, w * (1 - p) / (1 - p0))


def _engine_rung_prices(g, main: Q.Quote, legs: Sequence[L.Leg], decision_ts: str, base_w=None):
    """({ticker: p or None}, status). The ladder's main rung tilted to its clipped mid; each leg priced on the weights.
    ``base_w`` None: ONE point quote through ``anchor(player_rungs=True)`` from uniform weights (the form 163.2 scored and 164.2 proved equal to it to 1e-8).
    ``base_w`` given (the game-lines anchor's weights): the same minimum-KL tilt but FROM those weights (``_two_bucket``), which is what W165.4 scored for NBA
    (``ppl.engine_rung_p(x, ..., w)``). ``anchor`` has no base-weight argument, so the tilt is applied here; both forms agree on a uniform base (tested)."""
    from prediction_market_bot.board_draws import anchor as A, price as P
    if g is None:
        return None, "no_draws"
    if base_w is None:
        pc = _clip((main.yes_bid + main.yes_ask) / 2)
        pt = Q.Quote(main.ticker, pc, pc, decision_ts, None, "prop_shapes")
        ar = A.anchor(g, [pt], decision_ts=decision_ts, ess_floor=1.0, max_age_s=10 ** 9, player_rungs=True)
        if ar.status != "ok":
            return None, f"anchor_{ar.status}"
        if any(k.startswith("skip_player:") for k in ar.residuals):
            return None, "player_not_in_draws"
        w = ar.w
    else:
        ml = L.parse_ticker(main.ticker)
        x = P._player(g, ml)
        if x is None:
            return None, "player_not_in_draws"
        w = _two_bucket(np.asarray(x, float), np.asarray(base_w, float), ml.line, (main.yes_bid + main.yes_ask) / 2)
        if w is None:
            return None, "main_rung_untiltable"
    out = {}
    for l in legs:
        r = P.price_leg(g, l, w)
        out[l.ticker] = r["p"]
    return out, "ok"


def price_prop_ladder(g_or_none, sport: str, stat: str, rungs: Iterable[str], quotes: Sequence[Q.Quote], *, decision_ts: Optional[str] = None,
                      base_w=None) -> dict:
    """Price player-prop ladder rungs by the measured shape of (sport, stat).

    ``g_or_none``  the game's ``GameDraws`` (players keyed by Kalshi code, as ``legs.py`` and the anchor read them) or None.
    ``rungs``      the tickers to price (any rungs of ONE ladder: same game, side, player and stat; the main rung itself is priced too).
    ``quotes``     the ladder's quotes (``quotes.Quote``; other tickers are ignored): the main rung and its mid are read from them.
    ``base_w``     optional weights over the draws (the game-lines anchor's ``w``) the engine_rung tilt starts from; None = uniform (163.2's form).
    Returns ``{shape, route_shape, route_status, measured, evidence, evidence_id, status, main, prices}``: ``shape`` is the shape that actually priced (an engine_rung row
    that fell back says ``fallback:<generic>`` in ``status`` and carries the generic's name), ``route_shape`` the table's, ``prices`` {ticker: p or None}.
    Never raises on missing data: a rung it cannot price is None with a ``status`` that says why."""
    route = route_for(sport, stat)
    ts = decision_ts or (quotes[0].ts if quotes else "")
    legs = [L.parse_ticker(t) for t in rungs]
    base = dict(route_shape=route["shape"], route_status=route["status"], measured=route["measured"], evidence=route["evidence"], evidence_id=evidence_label(route), main=None,
                prices={l.ticker: None for l in legs})
    ok = [l for l in legs if l.kind == "player" and l.period is None and l.yes and l.stat == stat]
    if not legs or len(ok) != len(legs):
        return {**base, "shape": None, "status": "not_a_player_ladder_rung"}
    if len({(l.game_key, l.side, l.player, l.stat) for l in legs}) != 1:
        return {**base, "shape": None, "status": "rungs_not_one_ladder"}
    if route["shape"] == "engine_raw":                                    # no main rung and no quote: the draws' own probability
        if g_or_none is None:
            return {**base, "shape": None, "status": "engine_unavailable:no_draws"}
        from prediction_market_bot.board_draws import price as P
        w = np.full(g_or_none.n, 1.0 / g_or_none.n)
        prices = {l.ticker: P.price_leg(g_or_none, l, w)["p"] for l in legs}
        if any(v is None for v in prices.values()):
            return {**base, "shape": None, "status": "engine_unavailable:player_not_in_draws"}
        return {**base, "shape": "engine_raw", "status": "ok", "prices": prices}
    main = pick_main(_ladder_of(quotes, legs[0]))
    if main is None:
        return {**base, "shape": None, "status": "no_two_sided_main_rung"}
    base["main"] = main.ticker
    mid = (main.yes_bid + main.yes_ask) / 2
    ml = L.parse_ticker(main.ticker).line
    shape, params, status = route["shape"], route["params"], "ok"
    if shape == "engine_rung":
        prices, why = _engine_rung_prices(g_or_none, main, legs, ts, base_w)
        if prices is not None and all(v is not None for v in prices.values()):
            return {**base, "shape": "engine_rung", "status": "ok", "prices": prices}
        fb = route["fallback"]
        if fb is None:
            return {**base, "shape": None, "status": f"engine_unavailable:{why}"}
        shape, params, status = fb["shape"], fb["params"], f"fallback:{fb['shape']}:{why}"
    prices = {l.ticker: generic_p(shape, params, ml, mid, l.line) for l in legs}
    if any(v is None for v in prices.values()):
        status = status + ";level_unsolved" if status != "ok" else "level_unsolved"
    return {**base, "shape": shape, "status": status, "prices": prices}


# --- STRETCH: the same table for same-game parlays (which correlation version prices each combo family) ---------------------------------------------------
# A combo's price is a joint over the game's draws, so its "shape" is the dependence the draws carry: ``base`` (the layer as shipped) or a published
# correction version (``joint_version``). Evidence is W161.4's held-out PARLAY-LIFT ERROR c (the draws' 2-leg covariance minus the realised one, in cents;
# 0 = the draws carry the realised dependence). W161.4 is a report on the dependence, not a price score against a combo mid (there is none: RFQ markets,
# W162.2), and W164.4's NHL skater x team-goals stretch was NOT run. ``wired`` False = the version exists but no producer / pricer path applies it yet,
# so the effective version today is ``base``. Changing a row needs a new evidence id (digest-pinned like ROUTES).
COMBO_ROUTES: Dict[tuple, dict] = {
    ("nba", "same_player_rebounds_assists"): dict(version="w161_4_nba_a", wired=True, evidence=dict(id="W161.4", games=428, lift_err_base="-2.16 [-2.85, -1.49]", lift_err_version="+0.30 [-0.39, +0.97]")),
    ("nba", "same_player_points_assists"): dict(version="w161_4_nba_a", wired=True, evidence=dict(id="W161.4", games=428, lift_err_base="-1.49 [-2.16, -0.85]", lift_err_version="-0.03 [-0.70, +0.61]")),
    ("nba", "same_player_points_rebounds"): dict(version="w161_4_nba_a", wired=True, evidence=dict(id="W161.4", games=428, lift_err_base="-1.36 [-2.09, -0.70]", lift_err_version="+1.10 [+0.38, +1.77] (overshoots; smaller in size, sign flipped)")),
    ("nba", "same_player_points_threes"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=1155, lift_err_base="-0.88 (draws .548 vs realised .578; 0.4c price impact)", lift_err_version=None)),
    ("nba", "player_points_x_team_points"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=428, lift_err_base="+1.88 [+1.09, +2.64] (unfixed: a points-layer fix failed the marginal bar)", lift_err_version=None)),
    ("nba", "teammates_points"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=428, lift_err_base="-1.48 [-2.09, -0.90] (unfixed)", lift_err_version=None)),
    ("nba", "margin_x_total"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=1155, lift_err_base="-0.76 (rho within noise)", lift_err_version=None)),
    ("nfl", "qb_x_receiver"): dict(version="w161_4_nfl_a", wired=False, evidence=dict(id="W161.4", games=601, lift_err_base="-4.90 [-6.53, -3.31] (QB attempts x WR1 receptions)", lift_err_version="+0.26 [-1.24, +1.86]; proxy board, QB marginal Brier +0.0019 (no interval); NOT wired: the combo pricer must sum over the factor nodes")),
    ("nfl", "qb_attempts_x_rb_carries"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=601, lift_err_base="+1.23 (version +2.01: not modelled)", lift_err_version=None)),
    ("nhl", "skater_x_own_team_goals"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=1309, lift_err_base="skater layer within 0.03 of realised (price impact 0.13-0.39c); W164.4's skater points x team goals stretch NOT RUN", lift_err_version=None)),
    ("nhl", "home_x_away_goals"): dict(version="base", wired=True, evidence=dict(id="W161.4", games=1309, lift_err_base="rho sign wrong in the draws (+0.033 vs -0.047, 1.2c); filed, lives in board_draws_v1 / goals.py", lift_err_version=None)),
}
COMBO_DEFAULT = dict(version="base", wired=True, measured=False, evidence=dict(id="unmeasured", games=0, lift_err_base=None, lift_err_version=None))
COMBO_CROSS_GAME = "product of per-game joints, independence ASSUMED and flagged (W161.4 stretch: margins and NHL support it; NBA totals correlate +0.045 across one night, ~0.7c on a two-game totals parlay)"


def combo_route_for(sport: str, family: str) -> dict:
    """The correlation version that prices a same-game combo family, and the version that actually applies today (``effective``: ``base`` while the
    named version is not wired). An unlisted (sport, family) is ``base``, flagged unmeasured. A copy."""
    r = COMBO_ROUTES.get((sport, family))
    r = {**r, "measured": True} if r else {**COMBO_DEFAULT}
    return {**r, "sport": sport, "family": family, "effective": r["version"] if r["wired"] else "base"}


def combo_table_digest() -> str:
    return hashlib.sha256(json.dumps({f"{k[0]}|{k[1]}": v for k, v in sorted(COMBO_ROUTES.items())}, sort_keys=True, default=str).encode()).hexdigest()


# --- the challenger hook ---------------------------------------------------------------------------------------------------------------------------------
def enabled() -> bool:
    import os
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def prop_shape_fn_from(quotes_for: Callable[[str, str], Iterable[Q.Quote]], *, on: Optional[bool] = None, max_age_s: int = 2700) -> Callable:
    """The ``prop_shape_fn(draws, leg, now_iso) -> dict | None`` the challenger's ``run`` takes. ``quotes_for(game_key, decision_ts)`` is the same callable
    ``challenger.anchor_fn_from`` takes. ``on`` None reads ``PM_BOARD_PROP_SHAPES`` (default OFF: the function returns None for every leg, so every
    shape column is None). One ladder is priced once and cached for its rungs (the cache holds one game's ladders at a time).
    An ``engine_rung`` row starts its tilt from the game-lines anchor's weights (``anchor`` with ``player_rungs=False``, once per game), as W165.4 scored it;
    when that anchor is not ``ok`` the tilt starts from uniform weights and the result's ``base`` says so (``base`` = ``game_anchor:<status>``)."""
    cache: dict = {}
    gbase: dict = {}

    def base_for(draws, game_key: str, qs, now_iso: str):
        if game_key not in gbase:
            gbase.clear()
            try:
                from prediction_market_bot.board_draws import anchor as A
                ar = A.anchor(draws, qs, decision_ts=now_iso, ess_floor=0.10 * draws.n, max_age_s=max_age_s, player_rungs=False)
                gbase[game_key] = (ar.w if ar.status == "ok" else None, f"game_anchor:{ar.status}")
            except Exception as e:  # noqa: BLE001  (a failed game anchor means a uniform base, named on the row)
                gbase[game_key] = (None, f"game_anchor:error:{type(e).__name__}")
        return gbase[game_key]

    def fn(draws, leg: L.Leg, now_iso: str):
        if not (enabled() if on is None else on) or leg.kind != "player" or leg.period is not None or not leg.yes or not leg.stat or not leg.sport:
            return None
        key = (leg.game_key, leg.side, leg.player, leg.stat, now_iso)
        if key not in cache:
            if cache and next(iter(cache))[0] != leg.game_key:
                cache.clear()
            qs = list(quotes_for(leg.game_key, now_iso))
            rungs = sorted({q.ticker for q in _ladder_of(qs, leg)} | {leg.ticker})
            bw, bstat = (None, None)
            if draws is not None and route_for(leg.sport, leg.stat)["shape"] == "engine_rung":
                bw, bstat = base_for(draws, leg.game_key, qs, now_iso)
            cache[key] = {**price_prop_ladder(draws, leg.sport, leg.stat, rungs, qs, decision_ts=now_iso, base_w=bw), "base": bstat}
        res = cache[key]
        return {**res, "p": res["prices"].get(leg.ticker)}
    return fn
