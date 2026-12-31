"""Stage 3 (block 190.1): every arm on one line, each at its own side, way in and price (12_EXPLORATORY/board_arms_190/SPEC.md).
Sides follow the rules our worths were measured with (``quant/retro_route.arm_nets`` / ``extra_nets``). Where a string differs from that rule,
``note`` says how. ``worth`` and ``fills`` are left empty for the record stage; nothing here reads a result."""
from __future__ import annotations

from typing import Any, Mapping, Optional

from prediction_market_bot.decision_trees import rest_answers
from prediction_market_bot.decision_trees.one_machine import choose
from prediction_market_bot.quant.longshot_bias import BUY_LONGSHOT, route_side
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.retro_route import FLAT_BAND

_REST_FILE: dict = {}


def _measured_rest(row: Mapping[str, Any], bid: float, ask: float) -> Optional[dict]:
    """The one waiting bid with a measured rule (rest_choices/nba.json: NBA points, rebounds, assists, threes at T2), or None."""
    if not _REST_FILE:
        _REST_FILE.update(rest_answers.load())
    got = choose(_REST_FILE, str(row.get("market_type")).upper(), str(row.get("band")), {"spread": round(ask - bid, 4)})
    rule = ((got or {}).get("arms") or {}).get("REST")
    hours = row.get("horizon_hours_to_start")
    if not rule or (hours is not None and hours * 60 <= rule["cancel"]):
        return None
    return rule


def _side(arm: str, row: Mapping[str, Any], ours: Optional[float], ctx: Mapping[str, Any], no_price: Optional[str], series: str) -> tuple:
    """(side or None, why not, [notes]) for every arm but REST."""
    bid, ask = row["yes_bid"], row["yes_ask"]
    mid = (bid + ask) / 2
    fav, dog = ("YES", "NO") if mid >= 0.5 else ("NO", "YES")
    if arm == "RIDE":
        return fav, None, []
    if arm == "FADE":
        return dog, None, []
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
    if arm == "POT_OF_GOLD":
        side = route_side(BUY_LONGSHOT, mid)
        if not side:
            return None, "no longshot side", []
        return side.upper(), None, ["measured with the pinned W92 fee; today's fee used here"]
    if ours is None:
        return None, no_price or "no price of ours", []
    yes = ours - ask - fee_rate(series, ask)
    no = (1 - ours) - (1 - bid) - fee_rate(series, 1 - bid)
    notes = [] if max(yes, no) > 0 else ["neither side clears its cost: the measured worth does not apply"]
    return "YES" if yes >= no else "NO", None, notes


def _rest(row: Mapping[str, Any], ours: Optional[float], no_price: Optional[str]) -> tuple:
    """(side, why not, price, [notes], rule or None)"""
    bid, ask = row["yes_bid"], row["yes_ask"]
    if bid >= ask:
        return None, "locked book: a bid there would take", None, [], None
    rule = _measured_rest(row, bid, ask)
    if rule:
        notes = ["may never fill; edge counts only if filled", "our price does not pick this side"]
        price = round((1 - ask if rule["side"] == "NO" else bid) + 0.01, 4)
        return rule["side"], None, price, notes, {"start_min": rule["start"], "cancel_min": rule["cancel"], "fill_past_season": rule["fill"]}
    if ours is None:
        return None, f"no measured rule, and {no_price or 'no price of ours'}", None, [], None
    side = "YES" if ours >= (bid + ask) / 2 else "NO"
    return side, None, round(bid if side == "YES" else 1 - ask, 4), ["no measured rule; may never fill; edge counts only if filled"], None


def expand(row: Mapping[str, Any], decision: Optional[Mapping[str, Any]], ctx: Mapping[str, Any]) -> list:
    from prediction_market_bot.decision_trees import game_board as B

    d = decision or {}
    bid, ask, t, p, band = row.get("yes_bid"), row.get("yes_ask"), row["market_ticker"], d.get("our_p"), row.get("band")
    series = t.split("-")[0]
    game = row.get("game") or (t.split("-")[1] if t.count("-") else None)
    book = not row.get("legs") and bid is not None and ask is not None and 0 < bid <= ask < 1
    none = "a parlay has no order book here" if row.get("legs") else "no two-sided price"
    no_price = d.get("no_price") if decision else "no game model answers this market at this band"
    out = []
    for arm in B.ARMS:
        side, why, entry, notes, rule, how, rate = None, none, None, [], None, None, 0.0
        if book and arm == "REST":
            side, why, entry, notes, rule = _rest(row, p, no_price)
        elif book:
            side, why, notes = _side(arm, row, p, ctx, no_price, series)
            entry = None if side is None else round(ask if side == "YES" else 1 - bid, 4)
        if side:
            how = f"rest@{entry:g}" if arm == "REST" else "take"
            rate = fee_rate(series, entry, side="maker" if arm == "REST" else "taker")
            if str(band).startswith(("T4", "T5")):
                notes = notes + ["in play: this arm's worth was not measured here"]
        ours = None if side is None or p is None else (p if side == "YES" else 1 - p)
        s = {"sid": f"{t}|{band}|{arm}|{side}|{how}", "game": game, "ticker": t, "cell": f"{str(row.get('market_type')).lower()}|{band}",
             "band": band, "arm": arm, "side": side, "how": how, "entry": entry, "fee": round(rate, 5), "ours": None if ours is None else round(ours, 6),
             "edge": None if ours is None else round(ours - entry - rate, 4), "can": side is not None, "why_not": why, "facts_as_of": d.get("price_as_of"),
             "facts": d.get("facts") or {}, "clock": d.get("clock"), "quote_ts": row.get("ts_utc"), "worth": None, "fills": None,
             "note": "; ".join(notes) or None}
        if rule:
            s["rest"] = rule
        out.append(s)
    return out
