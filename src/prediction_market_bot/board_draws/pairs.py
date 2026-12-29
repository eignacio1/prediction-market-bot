"""W181.6: the one tested price for two to four legs of one game. A Gaussian-copula link per pair type, fitted on history; a pair with no tested link is
REFUSED, not multiplied. Pure: no I/O. Evidence: 12_EXPLORATORY/parlay_181/RESULT_W181_6.md."""
from __future__ import annotations

from functools import lru_cache
from statistics import NormalDist
from typing import Optional

import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.quant.money import fee_k007

_N = NormalDist()

# (sport, type, type, relation): (link rho, status, cents added over the product at the median line). Built from 12_EXPLORATORY/parlay_181/
# links.json and judge.json, hockey from parlay_182/hockey.json (a test holds them together). A pair missing here was never tested and is refused like a "refused" one.
LINKS = {
    ("nba", "assists", "rebounds", "same"): (+0.2265, "accepted", +3.25),
    ("nba", "points", "points", "mates"): (-0.0136, "accepted", -0.18),
    ("nba", "points", "points", "opps"): (+0.0194, "accepted", +0.27),
    ("nba", "points", "rebounds", "mates"): (+0.0156, "accepted", +0.22),
    ("nfl", "PASSYDS", "RECYDS", "mates"): (+0.3281, "accepted", +5.06),
    ("nfl", "PASSYDS", "RSHYDS", "mates"): (-0.0699, "refused", -1.08),
    ("nfl", "PASSYDS", "TD", "mates"): (+0.1622, "accepted", +2.00),
    ("nfl", "PASSYDS", "ml", "own"): (+0.0796, "accepted", +1.24),
    ("nfl", "RECYDS", "RECYDS", "mates"): (-0.0351, "accepted", -0.53),
    ("nfl", "RECYDS", "RECYDS", "opps"): (+0.0327, "refused", +0.50),
    ("nfl", "RECYDS", "RSHYDS", "mates"): (-0.0203, "refused", -0.31),
    ("nfl", "RECYDS", "RSHYDS", "opps"): (+0.0049, "refused", +0.07),
    ("nfl", "RECYDS", "TD", "mates"): (+0.0224, "refused", +0.28),
    ("nfl", "RECYDS", "TD", "opps"): (+0.0422, "accepted", +0.52),
    ("nfl", "RSHYDS", "TD", "same"): (+0.4595, "accepted", +6.54),
    ("nfl", "TD", "TD", "mates"): (-0.0504, "accepted", -0.49),
    ("nfl", "TD", "TD", "opps"): (+0.0326, "refused", +0.33),
    ("nfl", "TD", "ml", "own"): (+0.1933, "accepted", +2.43),
    ("nfl", "ml", "total", "game"): (+0.0001, "refused", +0.00),
    ("nfl", "spread", "total", "game"): (+0.0001, "refused", +0.00),
    # W182.5 hockey, measured links (not draws): fit 2022-23..2024-25, judged 2025-26. 12_EXPLORATORY/parlay_182/hockey.json.
    ("nhl", "goals", "total", "game"): (+0.2352, "accepted", +2.35),
    ("nhl", "ml", "points", "own"): (+0.3410, "accepted", +4.90),
    ("nhl", "points", "points", "mates"): (+0.1444, "accepted", +1.84),
    ("nhl", "points", "total", "game"): (+0.2914, "accepted", +4.15),
}
# Legs of different games: independent (W161.4), except two NBA game totals on one night, W161.4's measured correlation.
NBA_TOTALS_SAME_NIGHT = 0.045
MAX_LEGS = 4
PROVEN_LEGS = 2          # two legs beat the product held out (RESULT_W181_6)
# W182.5: three legs of one game with a link of STRONG_CENTS or more also beat it, per sport (parlay_182/three.json, hockey.json). NBA had no
# such set; four legs were not tested.
PROVEN_THREE = ("nfl", "nhl")
STRONG_CENTS = 1.0


def parse(ticker: str, side: str = "yes"):
    """(Leg, is_prot). PROT reads as the plain prop with the same strike; its own price is used, the link is approximate."""
    series, _, rest = ticker.partition("-")
    prot = series.endswith("PROT")
    return L.parse_ticker(f"{series[:-4] if prot else series}-{rest}", side), prot


def leg_type(leg) -> str:
    return leg.stat if leg.kind == "player" else leg.kind


def pair_key(a, b) -> Optional[tuple]:
    """(sport, type, type, relation), order-free; None when a leg does not parse, is a period leg, or the games differ.
    relation: player x player = same | mates | opps; player or team x team leg = own | opp; anything with the game total = game."""
    if not a.kind or not b.kind or a.period or b.period or a.sport != b.sport or a.game_key != b.game_key:
        return None
    if (leg_type(b), b.team or "") < (leg_type(a), a.team or ""):
        a, b = b, a
    if a.kind == "total" or b.kind == "total":
        rel = "game"
    elif a.kind == "player" and b.kind == "player":
        rel = "same" if (a.team, a.player, a.jersey) == (b.team, b.player, b.jersey) else "mates" if a.team == b.team else "opps"
    else:
        rel = "own" if a.side == b.side else "opp"
    return (a.sport, leg_type(a), leg_type(b), rel)


def matrix(n: int, rho) -> np.ndarray:
    """Correlation matrix of n legs from the pairwise links in the order (1,0), (2,0), (2,1), (3,0), ...; the nearest valid one when they clash."""
    r = np.eye(n)
    it = iter(rho)
    for i in range(1, n):
        for j in range(i):
            r[i, j] = r[j, i] = next(it)
    val, vec = np.linalg.eigh(r)
    if val.min() < 1e-6:
        r = (vec * np.clip(val, 1e-6, None)) @ vec.T
        d = np.sqrt(np.diag(r))
        r = r / np.outer(d, d)
    return r


def joint_all(ps, corr, n: int = 200_000) -> float:
    """P(every leg hits) with marginals ``ps`` under the Gaussian link ``corr`` (Monte Carlo on fixed normals: repeatable, error about 0.1c at 200k)."""
    if len(ps) == 1:
        return float(ps[0])
    z = _normals(n)[:, :len(ps)] @ np.linalg.cholesky(corr).T
    cut = [_N.inv_cdf(min(max(float(p), 1e-9), 1 - 1e-9)) for p in ps]
    return float(np.mean(np.all(z < np.array(cut), axis=1)))


@lru_cache(maxsize=4)
def _normals(n: int) -> np.ndarray:
    half = np.random.default_rng(181).standard_normal((n // 2, 4))
    return np.vstack([half, -half])


def price(legs, mids: dict) -> dict:
    """``legs``: [(ticker, "yes"|"no")]; ``mids``: {ticker: the market's own YES mid}. The singles are the market's; only the link is ours.
    Returns status "priced" | "unproven" (four legs, or three outside PROVEN_THREE's declared sets: ``ours`` is computed, not shown better) | "refused" (with ``reason``), ``ours`` (None when refused), ``product`` (None when a leg has no quote), ``pairs``
    {"sport|type|type|relation": status} for legs of one game, ``approx`` (a PROT leg: its own price with the plain pair's link)."""
    out = {"status": "refused", "reason": None, "ours": None, "product": None, "pairs": {}, "approx": False}
    if not 2 <= len(legs) <= MAX_LEGS:
        return {**out, "reason": "not_two_to_four_legs"}
    parsed = [parse(t, s) for t, s in legs]
    out["approx"] = any(prot for _, prot in parsed)
    ll = [leg for leg, _ in parsed]
    if any(not l.kind or l.period for l in ll):
        return {**out, "reason": "leg_not_parsed_or_period"}
    if len({(t, s) for t, s in legs}) != len(legs) or len({t for t, _ in legs}) != len(legs):
        return {**out, "reason": "same_market_twice"}
    if any(not 0 < (mids.get(t) or 0) < 1 for t, _ in legs):
        return {**out, "reason": "leg_has_no_quote"}
    ps = [mids[t] if l.yes else 1 - mids[t] for (t, _), l in zip(legs, ll)]
    out["product"] = float(np.prod(ps))
    rho, untested, strong = [], False, False
    for i in range(1, len(ll)):
        for j in range(i):
            a, b = ll[i], ll[j]
            sign = (1 if a.yes else -1) * (1 if b.yes else -1)
            if a.game_key != b.game_key:
                same_night = a.sport == b.sport == "nba" and a.kind == b.kind == "total" and a.game_key.split(":")[1][:7] == b.game_key.split(":")[1][:7]
                rho.append(sign * NBA_TOTALS_SAME_NIGHT if same_night else 0.0)
                continue
            key = pair_key(a, b)
            r, status, cents = LINKS.get(key, (0.0, "untested", 0.0))
            strong = strong or abs(cents) >= STRONG_CENTS
            out["pairs"]["|".join(key) if key else "no_key"] = status
            untested = untested or status != "accepted"
            rho.append(sign * r)
    if untested:
        return {**out, "reason": "a_pair_is_refused_or_untested"}
    ours = joint_all(ps, matrix(len(ps), rho))
    three = len(ps) == 3 and len({l.game_key for l in ll}) == 1 and ll[0].sport in PROVEN_THREE and strong
    if len(ps) > PROVEN_LEGS and not three:
        return {**out, "status": "unproven", "reason": "three_or_four_legs_not_shown_better_than_product", "ours": ours}
    return {**out, "status": "priced", "ours": ours}


EDGE = 0.01            # W184.5: what must be left after the fee before a ticket is bought or its other side sold


def verdict(r: dict, yes_price) -> str:
    """"buy" | "sell" (the other side) | "pass" for one ticket: ``r`` is ``price``'s answer, ``yes_price`` the ticket's YES price.
    Only a "priced" ticket is bought or sold. The fee is 0.07 p (1-p), not verified for combos."""
    if r.get("status") != "priced" or r.get("ours") is None or not yes_price or not 0 < yes_price < 1:
        return "pass"
    if abs(r["ours"] - yes_price) - fee_k007(yes_price) < EDGE:
        return "pass"
    return "buy" if r["ours"] > yes_price else "sell"
