"""Stage 1 (block 190.1): every arm on one line, each at its own side and price. This is the window's plain first version."""
from __future__ import annotations

from typing import Any, Mapping, Optional

from prediction_market_bot.quant.money import fee_rate

FLAT = 0.01          # a move smaller than a cent is no move
LONGSHOT = 0.15      # dollars; the plain version's line for a pot-of-gold side


def _side(arm: str, row: Mapping[str, Any], ours: Optional[float], ctx: Mapping[str, Any]) -> tuple:
    """(side or None, why not)"""
    bid, ask = row["yes_bid"], row["yes_ask"]
    mid = (bid + ask) / 2
    fav, dog = ("YES", "NO") if mid >= 0.5 else ("NO", "YES")
    if arm == "RIDE":
        return fav, None
    if arm == "FADE":
        return dog, None
    if arm == "MODEL_FADE":
        return (None, "no price of ours") if ours is None else ("YES" if ours - ask >= bid - ours else "NO", None)
    if arm == "MOMENTUM":
        prev = (ctx.get("prev_mid") or {}).get(row["market_ticker"])
        if prev is None:
            return None, "no earlier price"
        return (None, "the price has not moved") if abs(mid - prev) < FLAT else ("YES" if mid > prev else "NO", None)
    if arm == "POT_OF_GOLD":
        return (dog, None) if min(ask, 1 - bid) <= LONGSHOT else (None, "no longshot side")
    return (None, "no waiting side without a price of ours") if ours is None else ("YES" if ours >= mid else "NO", None)      # REST


def expand(row: Mapping[str, Any], decision: Optional[Mapping[str, Any]], ctx: Mapping[str, Any]) -> list:
    from prediction_market_bot.decision_trees import game_board as B

    d = decision or {}
    bid, ask, t, p = row.get("yes_bid"), row.get("yes_ask"), row["market_ticker"], d.get("our_p")
    book = bid is not None and ask is not None and 0 < bid <= ask < 1
    out = []
    for arm in B.ARMS:
        side, why = _side(arm, row, p, ctx) if book else (None, "no two-sided price")
        entry = None
        if side:
            entry = (ask if side == "YES" else 1 - bid) if arm != "REST" else (bid if side == "YES" else 1 - ask)      # a waiting bid joins its own side's best bid
        rate = 0.0 if entry is None else fee_rate(t.split("-")[0], entry, side="maker" if arm == "REST" else "taker")
        ours = None if side is None or p is None else (p if side == "YES" else 1 - p)
        out.append({"sid": f"{t}|{row.get('band')}|{arm}|{side}", "game": t.split("-")[1], "ticker": t, "cell": f"{str(row.get('market_type')).lower()}|{row.get('band')}",
                    "band": row.get("band"), "arm": arm, "side": side, "entry": None if entry is None else round(entry, 4), "fee": round(rate, 5),
                    "ours": None if ours is None else round(ours, 6), "edge": None if ours is None else round(ours - entry - rate, 4), "can": side is not None,
                    "why_not": why, "facts_as_of": d.get("price_as_of"), "quote_ts": row.get("ts_utc"), "worth": None})
    return out
