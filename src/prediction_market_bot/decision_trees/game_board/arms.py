"""Stage 3 (block 190.1): every arm on one line, each at its own side, both ways in, each at its own price (12_EXPLORATORY/board_arms_190/SPEC.md).

Sides follow the rules our worths were measured with (``quant/retro_route.arm_nets`` / ``extra_nets``). Where a string differs from that rule,
``note`` says how. Only MODEL_FADE needs a price from somewhere, one string a view; every other arm stands without one. A string cannot act only
when that trade does not exist at this moment. ``worth`` and ``fills`` are left to the record stage; nothing here reads a result."""
from __future__ import annotations

from typing import Any, Mapping, Optional

from prediction_market_bot.decision_trees import rest_answers
from prediction_market_bot.decision_trees.one_machine import choose
from prediction_market_bot.quant.longshot_bias import BUY_LONGSHOT, route_side
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.retro_route import FLAT_BAND

OUR_GAME = "our game"
LOWEST = 0.01                                    # the price of a new bid on a side nobody is bidding
_REST_FILE: dict = {}


def _measured_rest(row: Mapping[str, Any]) -> Optional[dict]:
    """The one waiting bid with a measured rule (rest_choices/nba.json: NBA points, rebounds, assists, threes at T2), or None."""
    if not _REST_FILE:
        _REST_FILE.update(rest_answers.load())
    spread = round(row["yes_ask"] - row["yes_bid"], 4)
    got = choose(_REST_FILE, str(row.get("market_type")).upper(), str(row.get("band")), {"spread": spread})
    rule = ((got or {}).get("arms") or {}).get("REST")
    hours = row.get("horizon_hours_to_start")
    if not rule or (hours is not None and hours * 60 <= rule["cancel"]):
        return None
    return rule


def _side(arm: str, row: Mapping[str, Any], chance: Optional[float], ctx: Mapping[str, Any], no_price: Optional[str], series: str) -> tuple:
    """(side or None, why not, [notes])"""
    bid, ask = row["yes_bid"], row["yes_ask"]
    mid = (bid + ask) / 2
    if arm == "MODEL_FADE":
        if chance is None:
            return None, no_price or "no view gives a price", []
        yes = chance - ask - fee_rate(series, ask)
        no = (1 - chance) - (1 - bid) - fee_rate(series, 1 - bid)
        notes = [] if max(yes, no) > 0 else ["neither side clears its cost: the measured worth does not apply"]
        return "YES" if yes >= no else "NO", None, notes
    if bid <= 0 and ask >= 1:
        return None, "no quote on either side: the market has no price to follow", []
    if arm in ("RIDE", "FADE"):
        return "YES" if (mid >= 0.5) == (arm == "RIDE") else "NO", None, []
    if arm == "MOMENTUM":
        t = row["market_ticker"]
        prev = (ctx.get("prev_mid") or {}).get(t)
        if prev is None:
            return None, "no earlier price", []
        if abs(mid - prev) < FLAT_BAND:
            return None, "the price has not moved", []
        note = ctx.get("prev_mid_note")                  # one text for the pass, or one a ticker
        note = note.get(t) if isinstance(note, Mapping) else note
        return "YES" if mid > prev else "NO", None, [note] if note else []
    side = route_side(BUY_LONGSHOT, mid)                 # POT_OF_GOLD
    if not side:
        return None, "no longshot side", []
    return side.upper(), None, ["measured with the pinned W92 fee, today's fee used here"]


def _enter(row: Mapping[str, Any], side: str, way: str, rule: Optional[dict]) -> tuple:
    """(price this side and way pays or None, why not, [notes], the measured waiting rule used or None)"""
    bid, ask = row["yes_bid"], row["yes_ask"]
    own_bid, own_ask = (bid, ask) if side == "YES" else (round(1 - ask, 4), round(1 - bid, 4))
    if way == "take":
        return (own_ask, None, [], None) if 0 < own_ask < 1 else (None, "nothing is offered on this side", [], None)
    waits = "may never fill, edge counts only if filled"
    if rule and rule["side"] == side and 0 < own_bid and own_bid + LOWEST < own_ask - 1e-9:
        note = f"measured waiting rule, from {rule['start']} to {rule['cancel']} min before the start; {waits}"
        return round(own_bid + LOWEST, 4), None, [note], {"start_min": rule["start"], "cancel_min": rule["cancel"], "fill_past_season": rule["fill"]}
    if own_bid <= 0:
        if LOWEST < own_ask:
            return LOWEST, None, [f"no bid on this side: the lowest price; no measured rule; {waits}"], None
        return None, "no price below the offer: a bid would take", [], None
    if own_bid >= own_ask:
        return None, "locked book: a bid there would take", [], None
    return own_bid, None, [f"no measured rule; {waits}"], None


def expand(row: Mapping[str, Any], decision: Optional[Mapping[str, Any]], ctx: Mapping[str, Any]) -> list:
    from prediction_market_bot.decision_trees import game_board as B

    d = decision or {}
    bid, ask, t, band = row.get("yes_bid"), row.get("yes_ask"), row["market_ticker"], row.get("band")
    series = t.split("-")[0]
    views = {k: v for k, v in {OUR_GAME: d.get("our_p"), **(d.get("views") or {})}.items() if v is not None}
    first = next(iter(views), None)
    game = row.get("game") or (t.split("-")[1] if t.count("-") else None)
    book = not row.get("legs") and bid is not None and ask is not None and 0 <= bid <= ask <= 1
    none = "a parlay has no order book here" if row.get("legs") else "no quote"
    rule = _measured_rest(row) if book and bid < ask else None
    out = []
    for arm in B.ARMS:
        for view in (list(views) or [None]) if arm == "MODEL_FADE" else [first]:
            p = views.get(view)
            side, why, side_notes = _side(arm, row, p, ctx, d.get("no_price"), series) if book else (None, none, [])
            for way in B.WAYS if side else ("take",):
                entry, way_why, notes, used = _enter(row, side, way, rule) if side else (None, why, [], None)
                can = entry is not None
                how = None if not side else "take" if way == "take" else f"rest@{entry:g}" if can else "rest"
                rate = fee_rate(series, entry, side="maker" if way == "rest" else "taker") if can else 0.0
                notes = side_notes + notes if can else []
                if can and str(band).startswith(("T4", "T5")):
                    notes.append("in play: this arm's worth was not measured here")
                ours = None if not can or p is None else (p if side == "YES" else 1 - p)
                s = {"sid": f"{t}|{band}|{arm}|{side}|{how}|{view}", "game": game, "ticker": t, "cell": f"{str(row.get('market_type')).lower()}|{band}",
                     "band": band, "arm": arm, "side": side, "how": how, "view": view, "entry": entry, "fee": round(rate, 5),
                     "ours": None if ours is None else round(ours, 6), "edge": None if ours is None else round(ours - entry - rate, 4), "can": can,
                     "why_not": None if can else way_why, "facts_as_of": d.get("price_as_of"), "facts": d.get("facts") or {}, "clock": d.get("clock"),
                     "quote_ts": row.get("ts_utc"), "worth": None, "fills": None, "note": "; ".join(notes) or None}
                if used:
                    s["rest"] = used
                out.append(s)
    return out
