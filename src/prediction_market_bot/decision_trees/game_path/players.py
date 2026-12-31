"""Player props and hockey team totals ask the sport's shared saved game first, then the price (W189.2; SPEC in 12_EXPLORATORY/path_players_189).

The price of ours is the saved game's (``board_draws``), never the row's own older ``model_p`` or ``engine_p``. A man ruled out is not in that game,
so his rows stop answering and his teammates' prices and the team lines move together. Every leaf picks NO_BET. Shadow only."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Optional

from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.decision_trees import one_machine as OM

CHOICES = Path(__file__).resolve().parents[1] / "choices" / "game_path"   # a subfolder: the loader reads one folder, so today's choices are unchanged

_NBA = [f"nba_player_{s}|{b}" for s in ("points", "rebounds", "assists", "threes") for b in ("T1", "T2", "T3")] + ["nba_player_pra|T1"]
_NFL = ([f"nfl_player_anytime_td|{b}" for b in ("T1", "T2")] + ["nfl_player_pass_yds|T1"]
        + [f"nfl_player_{s}|{b}" for s in ("rec_yds", "receptions", "rush_yds") for b in ("T1", "T2")])
COVERS: frozenset = frozenset(_NBA + _NFL + ["nhl_team_total|T1"])

_WEIGHTS: dict = {}                                                       # one game at a time


@lru_cache(maxsize=4)
def _choices(sport: str):
    return OM.load_choices(sport, root=CHOICES)


def _weights(d) -> tuple:
    """(weights or None, why). Football's saved games sit on the market's line: ours is the same games re-centred (as ``line_answers._game``)."""
    if "market_anchor" not in d.inputs_stamp:
        return None, None
    key = (d.sport, d.game_id, d.as_of, d.seed, d.model_id, id(d))
    if key not in _WEIGHTS:
        from prediction_market_bot.board_draws import own_centre as OC
        _WEIGHTS.clear()
        margin, total = OC.our_margin(d), OC.market_total(d)
        if margin is None or total is None:
            _WEIGHTS[key] = (None, "saved game sits on the market line and carries no margin of ours")
        else:
            rw = OC.reweight(d, margin, total)
            _WEIGHTS[key] = (rw["w"], None) if rw["ess"] >= OC.MIN_ESS else (None, "too few games left after re-centring")
    return _WEIGHTS[key]


def _when(x) -> datetime:
    t = x if isinstance(x, datetime) else datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _price(row: Mapping, ctx: Mapping, leg) -> tuple:
    """(our P(YES), why, draws). A writer that holds the draws passes ``ctx["draws"]`` (None = it has none); else the saved game is loaded."""
    from prediction_market_bot.board_draws import price as P
    from prediction_market_bot.decision_trees.game_board import clock

    if not leg.game_key or leg.kind is None:
        return None, leg.reason or "no game in the ticker", None
    if "draws" in ctx:
        d, w, why = ctx["draws"], None, None
        if d is None:
            return None, "no saved game", None
        w, why = _weights(d)
    else:
        d, w, why = LA._game(leg.game_key, LA._default_root(leg.game_key))
    if d is None or why:
        return None, why or "no saved game", d
    now = ctx.get("now") or row.get("ts_utc") or row.get("ts") or datetime.now(timezone.utc)     # the older writer stamps ts_utc
    band = str(row.get("band"))
    limit = clock.age_limit_h(leg.sport.lower(), "player", band, {"ts_utc": _when(now).isoformat()}, ctx)   # no prop quotes measured: the sport's lines'
    if d.as_of and limit is not None and (_when(now) - _when(d.as_of)).total_seconds() > limit * 3600:
        return None, f"saved game too old: over the {limit:g} h allowed at {band}", d
    got = P.price_leg(d, leg, w)
    p = got["p"]
    if p is None:
        return None, got["reason"], d
    if not got["resolved"]:
        return None, "too few drawn games decide the line", d
    return round(p if leg.yes else 1.0 - p, 6), None, d                   # a ticker is the YES side; rounded so both writers agree


def _minutes(d, leg) -> Optional[list]:
    """[expected minutes before the news, minutes this price stands on] for this row's man, where the saved game says."""
    every = (d.inputs_stamp or {}).get("minutes_priced_drawn") if d is not None else None
    if not every or not leg.player:
        return None
    return json.loads(every).get(f"{leg.side}:{leg.player}")


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    from prediction_market_bot.board_draws import challenger as CH
    from prediction_market_bot.board_draws import legs as L
    from prediction_market_bot.quant.money import fee_rate

    ticker = row["market_ticker"]
    leg = L.parse_ticker(ticker)
    p, why, d = _price(row, ctx, leg)
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    mid = CH.quote_mid(bid, ask)                                          # from the book, never the writer's own mid: one answer for both
    answers = {"price": mid, "gap": None, "gap_se": None, "game": leg.game_key, "minutes": _minutes(d, leg)}
    if p is not None:
        answers["gap_se"] = round(LA.gap_se(p), 4)
        if mid is not None:
            answers["gap"] = round(p - mid, 4)
    got = None
    if p is not None and mid is not None:
        got = OM.choose(_choices(leg.sport), str(row.get("market_type")).upper(), str(row.get("band")), answers)
    lean = GP.lean(None, None, None, 0.0)
    if p is not None and mid is not None:
        series = row.get("series_ticker") or ticker.split("-")[0]
        lean = GP.lean(p, bid, ask, fee_rate(series, ask), fee_rate(series, 1 - bid))
    return {"pick": got["pick"] if got else "NO_BET", "leaf": got["leaf"] if got else None, "lean": lean, "our_p": p, "no_price": why,
            "answers": answers, "price_model": None if d is None else d.model_id, "price_as_of": None if d is None else d.as_of, "orders": "off"}
