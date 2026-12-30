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
NHL player legs price alone only: see ``refused_together``. Cross-game combos multiply the per-game joints, which ASSUMES independence between games (stated, flagged ``games_independent``).

Weights (W161.2). Every pricer takes optional per-draw weights (``board_draws.anchor.AnchoredDraws.w``: >= 0, sum 1, same draw index).
``w=None`` runs the original code path untouched, so the output is identical to the unweighted pricer to 1e-12 (golden test). With
weights, a probability is ``sum(w * x)``, ``mc_se`` is ``sqrt(sum w^2 (x - p)^2)``, ``resolved`` is judged on the effective sample size
(the output then also carries ``ess``), and ``n_draws`` stays the row count. A weighted joint uses the same weights for every leg, so
the engine's dependence survives the reweighting; a cross-game combo still multiplies per-game joints (independence ASSUMED, flagged).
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


def price_leg(g: GameDraws, leg: Leg, w=None) -> dict:
    a, why = leg_array(g, leg)
    if a is None:
        return dict(ticker=leg.ticker, p=None, mc_se=None, resolved=False, n_draws=g.n, reason=why)
    if w is not None:
        w = S.check_weights(w, g.n)
        p = S.wmarginal(a, w)
        return dict(ticker=leg.ticker, p=p, mc_se=S.wmc_se(a, p, w), resolved=bool(S.wresolved(p, w)), n_draws=g.n, reason=None,
                    ess=S.ess(w))
    p = S.marginal(a)
    return dict(ticker=leg.ticker, p=p, mc_se=S.mc_se(p, g.n), resolved=bool(S.resolved(p, g.n)), n_draws=g.n, reason=None)


NHL_PLAYER_COMBO = "nhl_player_combo_gg2155"


# draws whose links were measured: board_draws_v1.SHAPE_MODEL_ID (W181.3) and ENDGAME_MODEL_ID (W186.2, RESULT_W186_2.md); each exists only with its default-OFF switch on
NHL_SHAPE_MODEL_IDS = frozenset({"nhl_engine_board_draws_shape_v2", "nhl_engine_board_draws_endgame_v1"})
NHL_PASSED_PAIRS = frozenset({"teammates", "opponents", "skater_team"})   # W181.3: links inside their 2025-26 range (RESULT_W181_3.md)
NHL_LINK_LAYER = "nhl_engine_player_layer_usage_v2"   # the player layer those links were measured with; on any other, legs stay refused


def _nhl_pair_kind(x: Leg, y: Leg) -> Optional[str]:
    """Which measured link a pair with a player leg rests on; None for a pair nothing measured (assists, saves, periods, one player twice)."""
    if x.kind != "player":
        x, y = y, x
    if y.kind == "player":
        if x.stat != "points" or y.stat != "points" or (x.side, x.player) == (y.side, y.player):
            return None
        return "teammates" if x.side == y.side else "opponents"
    if y.period is not None:
        return None
    measured = {"total": ("goals", "points"), "team_total": ("goals", "points"), "ml": ("points",), "spread": ("points",)}
    return "skater_team" if x.stat in measured.get(y.kind, ()) else None


def refused_together(legs: Sequence[Leg], model_id: str = "") -> Optional[str]:
    """Why these legs of ONE game may not be priced together, or None. NHL legs with a player leg among them price together only on measured draws
    (``PM_NHL_SHAPE_V2`` or ``PM_NHL_ENDGAME``, with the measured player layer) and only when every pair holding a player is a passed kind (GG-2155). Goalie saves are drawn apart from the goals: never."""
    nhl = [l for l in legs if l.sport == "nhl"]
    if len(legs) < 2 or not any(l.kind == "player" for l in nhl):
        return None
    if model_id in NHL_SHAPE_MODEL_IDS:
        pairs = [(x, y) for i, x in enumerate(legs) for y in legs[i + 1:] if "player" in (x.kind, y.kind)]
        if all(_nhl_pair_kind(x, y) in NHL_PASSED_PAIRS for x, y in pairs):
            return None
    return NHL_PLAYER_COMBO


def price_joint(g: GameDraws, legs: Sequence[Leg], w=None) -> dict:
    """Joint of ``legs`` of ONE game from its draws; bookkeeping mirrors ``nba_engine.combo_price.price_kalshi_combo``."""
    arrays, priced, unpriced, flags = [], [], [], []
    measured = ((getattr(g, "inputs_stamp", None) or {}).get("player_layer") or {}).get("source") == NHL_LINK_LAYER
    refused = refused_together(legs, getattr(g, "model_id", "") if measured else "")
    for l in legs:
        a, why = (None, refused) if refused else leg_array(g, l)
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
    if w is not None:
        w = S.check_weights(w, g.n)
        out["ess"] = S.ess(w)
    if not arrays:
        return out
    if w is not None:
        pj, pn = S.wjoint(*arrays, w=w), S.windependent(*arrays, w=w)
        out.update(p_priced_subset=pj, p_naive=pn, lift=(pj / pn if pn > 0 else None),
                   mc_se=S.wmc_se(np.vstack(arrays).all(axis=0), pj, w), resolved=bool(S.wresolved(pj, w)),
                   p_marginals=[S.wmarginal(a, w) for a in arrays])
        if not unpriced:
            out["p_all"] = pj
        return out
    pj, pn = S.joint(*arrays), S.independent(*arrays)
    out.update(p_priced_subset=pj, p_naive=pn, lift=(pj / pn if pn > 0 else None), mc_se=S.mc_se(pj, g.n),
               resolved=bool(S.resolved(pj, g.n)), p_marginals=[S.marginal(a) for a in arrays])
    if not unpriced:
        out["p_all"] = pj
    return out


def price_combo(draws: Mapping[str, GameDraws], combo: Combo, weights: Optional[Mapping[str, np.ndarray]] = None) -> dict:
    """A Kalshi combo from per-game draws (``draws[game_key]``). Same-game: the joint. Cross-game: the product of per-game joints
    (independence between games ASSUMED, flagged). A leg that is not a parseable sports game leg, or a game with no draws, is
    unpriced and leaves ``p_all`` None. ``weights[game_key]`` (optional) weights that game's draws; a game absent from ``weights`` prices
    unweighted."""
    unpriced = [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": l.reason or "not_a_sport_leg"}
                for l in combo.legs if not l.game_key]
    per_game, p_all, p_sub, p_naive, flags, priced = {}, 1.0, 1.0, 1.0, [], []
    for gk, legs in combo.games.items():
        g = draws.get(gk)
        if g is None:
            unpriced += [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": "no_draws_for_game"} for l in legs]
            continue
        r = price_joint(g, legs, (weights or {}).get(gk))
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
