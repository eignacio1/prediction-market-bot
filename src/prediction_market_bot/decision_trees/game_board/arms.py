"""Stage 3 (block 190.1): every arm on one line, each at its own side, both ways in, each at its own price. The window's plain first version.
Sides follow the rules our worths were measured with (``quant/retro_route.arm_nets`` / ``extra_nets``). MODEL_FADE is listed also when neither side
clears its cost: its old worth applies only where ``edge`` > 0. Only MODEL_FADE needs a price from somewhere; every other arm stands without one."""
from __future__ import annotations

from typing import Any, Mapping, Optional

from prediction_market_bot.quant.longshot_bias import BUY_LONGSHOT, route_side
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.retro_route import FLAT_BAND

OUR_GAME = "our game"


def _side(arm: str, row: Mapping[str, Any], chance: Optional[float], ctx: Mapping[str, Any], no_price: Optional[str]) -> tuple:
    """(side or None, why not)"""
    bid, ask = row["yes_bid"], row["yes_ask"]
    mid = (bid + ask) / 2
    if arm in ("RIDE", "FADE"):
        return "YES" if (mid >= 0.5) == (arm == "RIDE") else "NO", None
    if arm == "MOMENTUM":
        prev = (ctx.get("prev_mid") or {}).get(row["market_ticker"])
        if prev is None:
            return None, "no earlier price"
        return (None, "the price has not moved") if abs(mid - prev) < FLAT_BAND else ("YES" if mid > prev else "NO", None)
    if arm == "POT_OF_GOLD":
        side = route_side(BUY_LONGSHOT, mid)
        return (side.upper(), None) if side else (None, "no longshot side")
    return (None, no_price or "no view gives a price") if chance is None else ("YES" if chance - ask >= bid - chance else "NO", None)


def expand(row: Mapping[str, Any], decision: Optional[Mapping[str, Any]], ctx: Mapping[str, Any]) -> list:
    from prediction_market_bot.decision_trees import game_board as B

    d = decision or {}
    bid, ask, t = row.get("yes_bid"), row.get("yes_ask"), row["market_ticker"]
    views = {k: v for k, v in {OUR_GAME: d.get("our_p"), **(d.get("views") or {})}.items() if v is not None}
    first = next(iter(views), None)
    game = row.get("game") or (t.split("-")[1] if t.count("-") else None)
    book = bid is not None and ask is not None and 0 < bid <= ask < 1
    none = "a parlay has no order book here" if row.get("legs") else "no two-sided price"
    out = []
    for arm in B.ARMS:
        for view in (list(views) or [None]) if arm == "MODEL_FADE" else [first]:
            p = views.get(view)
            side, why = _side(arm, row, p, ctx, d.get("no_price")) if book else (None, none)
            for way in B.WAYS if side else ("take",):
                rest, entry = way == "rest", None
                if side:
                    entry = round((bid if side == "YES" else 1 - ask) if rest else (ask if side == "YES" else 1 - bid), 4)
                how = None if entry is None else f"rest@{entry:g}" if rest else "take"
                rate = 0.0 if entry is None else fee_rate(t.split("-")[0], entry, side="maker" if rest else "taker")
                ours = None if side is None or p is None else (p if side == "YES" else 1 - p)
                out.append({"sid": f"{t}|{row.get('band')}|{arm}|{side}|{how}|{view}", "game": game, "ticker": t, "cell": f"{str(row.get('market_type')).lower()}|{row.get('band')}",
                            "band": row.get("band"), "arm": arm, "side": side, "how": how, "view": view, "entry": entry, "fee": round(rate, 5),
                            "ours": None if ours is None else round(ours, 6), "edge": None if ours is None else round(ours - entry - rate, 4), "can": side is not None,
                            "why_not": why, "facts_as_of": d.get("price_as_of"), "facts": d.get("facts") or {}, "clock": d.get("clock"), "quote_ts": row.get("ts_utc"),
                            "worth": None, "fills": None})
    return out
