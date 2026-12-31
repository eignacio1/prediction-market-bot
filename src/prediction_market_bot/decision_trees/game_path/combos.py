"""Same-game combinations (block 189.5): every leg priced together from one saved game. NBA only. Shadow only; the pick is always NO_BET.

``row``: ``legs`` = [{"ticker", "side"}], ``yes_bid``, ``yes_ask``, ``ts_utc``. A writer that holds the game's draws passes ``ctx["g"]``;
otherwise the saved game is loaded (``ctx["draws_root"]``). Pricing, and the refusal of pairs nothing measured, are ``board_draws.price.price_joint``."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping, Optional

from prediction_market_bot.decision_trees import game_path as GP

COVERS: frozenset = frozenset({"nba_same_game_combo|T3"})
MAX_GAME_AGE_H = 12.0                              # a saved game, as the line cells at T3; a writer's own draws are made in the run
SERIES = "KXMVENBASINGLEGAME"


def _hours(then: Any, now: Any) -> Optional[float]:
    try:
        a, b = (datetime.fromisoformat(str(x).replace("Z", "+00:00")) for x in (then, now))
        return (b - a).total_seconds() / 3600.0
    except (TypeError, ValueError):
        return None


def _joint(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> tuple:
    """(our P(YES), why none, flags, model id, as_of)."""
    from prediction_market_bot.board_draws import legs as L
    from prediction_market_bot.board_draws import price as P

    legs = [L.parse_ticker(l["ticker"], l["side"]) for l in row.get("legs") or []]
    keys = {l.game_key for l in legs}
    if not legs or len(keys) != 1 or None in keys or "" in keys:
        return None, "not the legs of one game", [], None, None
    g = ctx.get("g")
    if g is not None:
        from prediction_market_bot.nba_engine.sgp_price import GameDraws, _View

        d, model, as_of = (_View(g) if isinstance(g, GameDraws) else g), "nba_engine joint draws (writer's)", str(row.get("ts_utc"))
    else:
        from prediction_market_bot.decision_trees import line_answers as LA

        key = keys.pop()
        d, _w, why = LA._game(key, ctx.get("draws_root") or LA._default_root(key))   # NBA games carry no market line: never re-weighted
        if why or d is None:
            return None, why or "no saved game", [], None, None
        model, as_of = d.model_id, str(d.as_of)
        age = _hours(as_of, row.get("ts_utc"))
        if age is None or age > MAX_GAME_AGE_H:
            return None, "saved game too old or carries no readable time", [], model, as_of
    got = P.price_joint(d, legs)
    if got["p_all"] is None:
        return None, str(got["legs_unpriced"][0]["reason"]) if got["legs_unpriced"] else "not priced", got["flags"], model, as_of
    if not got["resolved"]:
        return None, "too few drawn games decide the combination", got["flags"], model, as_of
    return round(got["p_all"], 6), None, got["flags"], model, as_of


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    from prediction_market_bot.quant.money import fee_rate

    p, why, flags, model, as_of = _joint(row, ctx)
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    fees = [fee_rate(SERIES, x) if x is not None and 0 < x < 1 else 0.0 for x in (ask, None if bid is None else 1 - bid)]
    gap = None if p is None or ask is None or bid is None else round(p - (bid + ask) / 2, 4)
    return {"pick": "NO_BET", "lean": GP.lean(p, bid, ask, *fees), "our_p": p, "no_price": why,
            "answers": {"legs": len(row.get("legs") or []), "gap": gap, "flags": flags}, "price_model": model, "price_as_of": as_of, "orders": "off"}
