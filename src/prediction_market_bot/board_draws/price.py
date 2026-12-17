"""One pricer for every sport: a ``Leg`` (legs.py) or a joint of legs priced from a ``GameDraws`` (contract.py).

A leg is a boolean array over the draws; its price is the share of draws where it holds; a joint is the share where every leg holds
(a NO leg is the negation). That is exactly what ``nba_engine.sgp_price.price_combo``, ``nba_engine.combo_price`` and
``mlb_engine.joint_board.joint_leg`` already do per sport; the golden tests pin this module to them to 1e-9 on fixed seeds, so the
three can later be deprecated in its favour (they are NOT replaced this slice). Arithmetic goes through ``quant/sgp.py``.

Applies: legs of the draws' own game, scored the way the sport settles (>= threshold on the integer outcome, win = margin >= 1, a
tie pays neither side, a period leg reads ``GameDraws.periods[period]``, a combined stat is the sum of its components on the same
draw index). Does not apply: a leg whose period / player / stat the draws do not carry, a leg of another game, a leg kind with no
verified tail (``btts``): each comes back unpriced with a reason and makes ``p_all`` None; ``p_priced_subset`` (the joint of what
priced) is then only an upper bound. Fair value only: no fee, spread or fill is applied here (``quant/money.py`` / ``costs.py``).
Cross-game combos multiply the per-game joints, which ASSUMES independence between games (stated, flagged ``games_independent``).
"""
from __future__ import annotations

from typing import Mapping, Optional, Sequence

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.board_draws.legs import DERIVED_STATS, Combo, Leg
from prediction_market_bot.quant import sgp as S


def _scores(g: GameDraws, leg: Leg):
    if leg.period is None:
        return np.asarray(g.home), np.asarray(g.away), None
    p = (g.periods or {}).get(leg.period)
    if p is None:
        return None, None, "period_not_in_draws"
    return np.asarray(p[0]), np.asarray(p[1]), None


def _player(g: GameDraws, leg: Leg) -> Optional[np.ndarray]:
    d = g.players.get((leg.side, leg.player, leg.stat))
    if d is not None:
        return np.asarray(d)
    parts = DERIVED_STATS.get(leg.stat or "")
    if parts and all((leg.side, leg.player, p) in g.players for p in parts):
        return sum(np.asarray(g.players[(leg.side, leg.player, p)]) for p in parts)
    return None


def _same_game(g: GameDraws, leg: Leg) -> bool:
    if not (g.game_id and leg.game_key):
        return True
    return leg.game_key.split(":", 1)[-1] == g.game_id.split(":", 1)[-1]


def leg_array(g: GameDraws, leg: Leg) -> tuple:
    """(boolean array over the draws, None) or (None, reason). NO side already negated."""
    if leg.kind is None:
        return None, leg.reason or "unpriceable"
    if not _same_game(g, leg):
        return None, "other_game"
    if leg.kind == "player":
        d = _player(g, leg)
        return (None, "player_not_in_draws") if d is None else ((d >= leg.line) if leg.yes else ~(d >= leg.line), None)
    if leg.kind == "btts":
        return None, "btts_tail_unverified"
    h, a, why = _scores(g, leg)
    if why:
        return None, why
    margin = None if leg.side is None else ((h - a) if leg.side == "home" else (a - h))
    if leg.kind == "ml":
        x = margin >= 1
    elif leg.kind == "tie":
        x = h == a
    elif leg.kind == "spread":
        x = margin >= leg.line
    elif leg.kind == "total":
        x = (h + a) >= leg.line
    elif leg.kind == "team_total":
        x = (h if leg.side == "home" else a) >= leg.line
    elif leg.kind == "winmargin":
        x = (margin >= leg.line) if leg.hi is None else ((margin >= leg.line) & (margin <= leg.hi))
    else:
        return None, "unknown_kind"
    return (x if leg.yes else ~x), None


def price_leg(g: GameDraws, leg: Leg) -> dict:
    a, why = leg_array(g, leg)
    if a is None:
        return dict(ticker=leg.ticker, p=None, mc_se=None, resolved=False, n_draws=g.n, reason=why)
    p = S.marginal(a)
    return dict(ticker=leg.ticker, p=p, mc_se=S.mc_se(p, g.n), resolved=bool(S.resolved(p, g.n)), n_draws=g.n, reason=None)


def price_joint(g: GameDraws, legs: Sequence[Leg]) -> dict:
    """Joint of ``legs`` of ONE game from its draws; bookkeeping mirrors ``nba_engine.combo_price.price_kalshi_combo``."""
    arrays, priced, unpriced, flags = [], [], [], []
    for l in legs:
        a, why = leg_array(g, l)
        if a is None:
            unpriced.append({"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": why})
        else:
            arrays.append(a)
            priced.append(l.ticker)
    seen: dict = {}
    for l in legs:
        if l.kind == "player" and l.ticker in priced:
            seen.setdefault((l.side, l.player), set()).add(l.stat)
    if any(len(v) > 1 for v in seen.values()):
        flags.append("same_player_cross_stat")
    out = dict(n_legs=len(legs), legs_priced=priced, legs_unpriced=unpriced, flags=flags, n_draws=g.n,
               p_all=None, p_priced_subset=None, p_naive=None, lift=None, mc_se=None, resolved=False, p_marginals=[])
    if not arrays:
        return out
    pj, pn = S.joint(*arrays), S.independent(*arrays)
    out.update(p_priced_subset=pj, p_naive=pn, lift=(pj / pn if pn > 0 else None), mc_se=S.mc_se(pj, g.n),
               resolved=bool(S.resolved(pj, g.n)), p_marginals=[S.marginal(a) for a in arrays])
    if not unpriced:
        out["p_all"] = pj
    return out


def price_combo(draws: Mapping[str, GameDraws], combo: Combo) -> dict:
    """A Kalshi combo from per-game draws (``draws[game_key]``). Same-game: the joint. Cross-game: the product of per-game joints
    (independence between games ASSUMED, flagged). A leg that is not a parseable sports game leg, or a game with no draws, is
    unpriced and leaves ``p_all`` None."""
    unpriced = [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": l.reason or "not_a_sport_leg"}
                for l in combo.legs if not l.game_key]
    per_game, p_all, p_sub, p_naive, flags, priced = {}, 1.0, 1.0, 1.0, [], []
    for gk, legs in combo.games.items():
        g = draws.get(gk)
        if g is None:
            unpriced += [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": "no_draws_for_game"} for l in legs]
            continue
        r = price_joint(g, legs)
        per_game[gk] = r
        unpriced += r["legs_unpriced"]
        priced += r["legs_priced"]
        flags += [f for f in r["flags"] if f not in flags]
        if r["p_priced_subset"] is not None:
            p_sub *= r["p_priced_subset"]
            p_naive *= r["p_naive"]
    if len(combo.games) > 1:
        flags.append("games_independent")
    out = dict(ticker=combo.ticker, collection=combo.collection, same_game=combo.same_game, n_legs=len(combo.legs), legs_priced=priced,
               legs_unpriced=unpriced, flags=flags, per_game=per_game, p_all=None, p_priced_subset=(p_sub if priced else None),
               p_naive=(p_naive if priced else None))
    if priced and not unpriced:
        out["p_all"] = p_sub
    return out
