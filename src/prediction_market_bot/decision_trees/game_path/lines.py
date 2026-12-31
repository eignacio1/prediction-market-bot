"""Game lines before the start (block W189.1): winner, spread, total and team total read the one saved game on every row.

Starts from Wave 183's choices (``line_answers.live``). Two things are added here: the lean pays each series' own fee, and a saved game
older than its sport, market and band's limit (``game_board.clock``), or than the newest news of the game, answers nothing and says how old it is. Logged only; no order reads it."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Optional

# Cells that answer on a real saved night. Not here: nfl_game_total (the saved football game keeps Kalshi's total).
_CELLS = {"nba": ("moneyline", "spread", "game_total", "team_total"), "nfl": ("moneyline", "spread", "team_total"),
          "nhl": ("moneyline", "puck_line", "game_total")}
COVERS: frozenset = frozenset(f"{sport}_{market}|{band}" for sport, markets in _CELLS.items() for market in markets for band in ("T1", "T2", "T3"))


def _time(text: Any) -> Optional[datetime]:
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def game_age_h(as_of: Any, now: Any) -> Optional[float]:
    """Hours between the saved game and the row. None when either time cannot be read."""
    then, at = _time(as_of), _time(now)
    return None if then is None or at is None else (at - then).total_seconds() / 3600.0


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees.game_board import clock
    from prediction_market_bot.decision_trees.game_path import lean
    from prediction_market_bot.quant.money import fee_rate

    got = LA.live(dict(row), ctx.get("prev_mid"), ctx.get("ledger_path"), draws_root=ctx.get("draws_root"))
    if got is None:
        return None
    age = None
    if got["our_p"] is not None:
        age = game_age_h(got["price_as_of"], row.get("ts_utc") or datetime.now(timezone.utc).isoformat())
        sport, market = str(row.get("market_type") or "").lower().split("_", 1)
        limit = clock.age_limit_h(sport, {"puck_line": "spread"}.get(market, market), str(row.get("band")), row, ctx)
        if age is None or (limit is not None and age > limit):
            why = "the saved game carries no readable time" if age is None else f"saved game {age:.1f} h old, the limit at {row.get('band')} is {limit:g} h"
            got = {**got, "our_p": None, "no_price": why, "answers": {**got["answers"], "gap": None, "gap_se": None}}
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    series = str(row.get("market_ticker") or "").split("-")[0]
    fees = [fee_rate(series, float(x)) if x is not None and 0 < x < 1 else 0.0 for x in (ask, None if bid is None else 1 - bid)]
    out = {**got, "lean": lean(got["our_p"], bid, ask, *fees), "game_age_h": None if age is None else round(age, 2),
           "pick": got["pick"] if got["our_p"] is not None and got["pick"] else "NO_BET",
           "no_price": None if got["our_p"] is not None else got["no_price"] or "no saved game"}
    if out["our_p"] is not None and series == "KXNFLTEAMTOTAL":
        out["basis"] = "total from Kalshi, margin ours"
    return out
