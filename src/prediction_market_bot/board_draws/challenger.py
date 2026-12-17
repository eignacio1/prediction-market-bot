"""The ONE challenger runner and ledger schema for engine prices (W160.1 item 6). Default OFF; nothing switched on by this slice.

What it does. For each shadow row (a market the serving model already prices and the router already routes), it reads the engine's
price for that market's leg from the sport's ``GameDraws`` (``price.price_leg``), then records ``router.route_dual``: the tree / side /
leaf the router picks on the SERVING p beside the one it picks on the ENGINE p. It routes nothing live, sizes nothing, places nothing:
every row carries ``orders: false`` and ``kelly_fraction: 0``. Serving prices are unchanged (COMMON_RULES_W160 "challenger only").
It reads any ``GameDraws`` a sport emits; sports register no code here, they hand a ``draws_for(game_key)`` callable to ``run``.

Switch: env ``PM_BOARD_CHALLENGER`` = ``on`` (anything else, or unset, is OFF). OFF means ``run`` returns [] and writes nothing.
Ledger: ``LEDGER`` (one file under exp_output/BOARD_CHALLENGER/), append-only JSONL, one row per (shadow row x engine), schema below.
Memory (one line, on fixtures): peak RSS added by ``run`` over 200 rows on one 20,000-draw NBA game is recorded in
``MEMORY_LINE`` by ``tests/test_w160_1_board_challenger.py`` (measured, not estimated); each GameDraws held is ~8 bytes x draws x
(2 + players).
"""
from __future__ import annotations

import json
import os
from typing import Callable, Iterable, Mapping, Optional

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as P
from prediction_market_bot.decision_trees.router import Evidence, Situation, route_dual

SWITCH = "PM_BOARD_CHALLENGER"
SCHEMA = "board_challenger.v1"
LEDGER = "exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl"
# the ledger row, key -> meaning (a test pins this list to what build_row emits)
FIELDS = {
    "schema": "board_challenger.v1", "ts": "UTC time the row was built", "sport": "nba|nfl|nhl|mlb", "ticker": "market ticker",
    "event": "event ticker", "game_key": "<sport>:<event suffix>", "family": "series ticker", "market_type": "registry market type",
    "band": "execution band", "leg": "parsed leg: kind/side/line/stat/player/period/yes", "serving_p": "the serving model's P(yes)",
    "engine_p": "the engine's P(yes) from the draws, None when unpriced", "engine_unpriced_reason": "why engine_p is None",
    "engine_mc_se": "Monte Carlo se of engine_p", "engine_resolved": ">=5 hits and misses in the draws",
    "draws": "model_id, seed, n, as_of, inputs_stamp of the GameDraws read", "dual": "router.DualRoute.record() (serving + engine route)",
    "yes_bid": "book at build time", "yes_ask": "book at build time", "orders": "always false", "kelly_fraction": "always 0",
}


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def situation_from_row(row: Mapping, tier: Optional[str], prev_mid: Optional[float] = None) -> Situation:
    """The same field mapping ``decision_trees/shadow_route.route_row`` uses, with the serving price as ``model_p``."""
    series = row.get("series_ticker") or str(row["market_ticker"]).split("-")[0]
    return Situation(sport=row.get("sport", ""), family=series, ticker=row["market_ticker"], event=row["event_ticker"], tier=tier,
                     yes_bid=row["yes_bid"], yes_ask=row["yes_ask"], half_spread=row.get("half_spread"), model_p=row.get("p_yes"),
                     market_type=row.get("market_type"), band=row.get("band"), prev_mid=prev_mid)


def build_row(row: Mapping, draws, ev: Evidence, *, tier: Optional[str], now_iso: str, prev_mid: Optional[float] = None) -> dict:
    """One ledger row. ``draws`` = the game's GameDraws or None (then engine_p is None and only the serving route is recorded)."""
    leg = L.parse_ticker(row["market_ticker"])
    pe, why, se, res, prov = None, None, None, False, None
    if draws is None:
        why = "no_draws_for_game"
    elif leg.kind is None:
        why = leg.reason
    else:
        r = P.price_leg(draws, leg)
        pe, why, se, res = r["p"], r["reason"], r["mc_se"], r["resolved"]
        prov = {"model_id": draws.model_id, "seed": draws.seed, "n": draws.n, "as_of": draws.as_of, "inputs_stamp": dict(draws.inputs_stamp)}
        if pe is not None and not leg.yes:                      # a market ticker is the YES side; leg.yes is only False inside combos
            pe = 1.0 - pe
    s = situation_from_row(row, tier, prev_mid)
    dual = route_dual(s, ev, pe)
    return {"schema": SCHEMA, "ts": now_iso, "sport": row.get("sport", ""), "ticker": row["market_ticker"], "event": row["event_ticker"],
            "game_key": leg.game_key, "family": s.family, "market_type": row.get("market_type"), "band": row.get("band"),
            "leg": {k: getattr(leg, k) for k in ("kind", "side", "line", "stat", "player", "period", "yes")},
            "serving_p": s.model_p, "engine_p": pe, "engine_unpriced_reason": why, "engine_mc_se": se, "engine_resolved": res,
            "draws": prov, "dual": dual.record(), "yes_bid": row["yes_bid"], "yes_ask": row["yes_ask"], "orders": False, "kelly_fraction": 0}


def run(rows: Iterable[Mapping], draws_for: Callable[[str], object], ev: Evidence, *, tier_for: Callable[[Mapping], Optional[str]],
        now_iso: str, append: Callable[[dict], None], prev_mid_for: Callable[[Mapping], Optional[float]] = lambda r: None,
        force: bool = False) -> list:
    """Pure core. ``draws_for(game_key)`` returns that game's GameDraws or None (a sport's adapter, cached by the caller; this never
    simulates). OFF (the default) returns [] before reading a row. A malformed row records an ERROR row, never stops the batch."""
    if not (enabled() or force):
        return []
    out = []
    for r in rows:
        try:
            leg = L.parse_ticker(r["market_ticker"])
            d = draws_for(leg.game_key) if leg.game_key else None
            out.append(build_row(r, d, ev, tier=tier_for(r), now_iso=now_iso, prev_mid=prev_mid_for(r)))
        except Exception as e:  # noqa: BLE001  (logged as data; one bad row must not drop the rest)
            out.append({"schema": SCHEMA, "ts": now_iso, "ticker": r.get("market_ticker"), "error": f"{type(e).__name__}: {e}"[:200],
                        "orders": False, "kelly_fraction": 0})
    for x in out:
        append(x)
    return out


def append_jsonl(path: str) -> Callable[[dict], None]:
    def _w(row: dict) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a") as fh:
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")
    return _w
