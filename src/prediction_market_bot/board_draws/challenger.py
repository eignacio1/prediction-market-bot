"""The ONE challenger runner and ledger schema for engine prices (W160.1 item 6). Default OFF; nothing switched on by this slice.

What it does. For each shadow row (a market the serving model already prices and the router already routes), it reads the engine's
price for that market's leg from the sport's ``GameDraws`` (``price.price_leg``), then records ``router.route_dual``: the tree / side /
leaf the router picks on the SERVING p beside the one it picks on the ENGINE p. It routes nothing live, sizes nothing, places nothing:
every row carries ``orders: false`` and ``kelly_fraction: 0``. Serving prices are unchanged (COMMON_RULES_W160 "challenger only").
It reads any ``GameDraws`` a sport emits; sports register no code here, they hand a ``draws_for(game_key)`` callable to ``run``.

Switch: env ``PM_BOARD_CHALLENGER`` = ``on`` (anything else, or unset, is OFF). OFF means ``run`` returns [] and writes nothing.
Ledger: ``LEDGER`` (one file under exp_output/BOARD_CHALLENGER/), append-only JSONL, one row per (shadow row x engine), schema below.

W161.3 (ledger v2, COMMON_RULES_W161 s1). ``board_challenger.v2`` = every v1 field + ``anchored_p``, ``anchored_mc_se``, ``anchor_status``,
``anchor_ess``, ``anchor_on``, ``quote_ts``, ``row_source`` ("shadow" | "board") + ``engine_route_basis``. The first seven are None until ``run`` gets an
``anchor_fn``; ``engine_route_basis`` ("anchored" | "raw_engine" | None) says which price the engine route used: ``anchored_p`` when the anchor
produced one (status ok), else the raw engine p, flagged ``raw_engine``. A v1 row has none of the new keys and a v2 row has every v1 key, so a v1
reader reads v2 rows (it ignores the new keys) and ``normalize_row`` lets a v2 reader read v1 rows. BOARD MODE (``board_rows``): a row for every
open ticker of the slate that ``legs.parse_ticker`` prices, with ``serving_p`` None; only the engine route is recorded (there is no serving price to
route on); family / market_type come from the registry, else ``unregistered:<series>``. Rows per run are capped (``MAX_BOARD_ROWS``, whole games).
Memory (one line, on fixtures): peak RSS added by ``run`` over 200 rows on one 20,000-draw NBA game is recorded in
``MEMORY_LINE`` by ``tests/test_w160_1_board_challenger.py`` (measured, not estimated); each GameDraws held is ~8 bytes x draws x
(2 + players).
"""
from __future__ import annotations

import json
import os
from dataclasses import replace
from functools import lru_cache
from typing import Callable, Iterable, Mapping, Optional

from prediction_market_bot.board_draws import game_routes as GR
from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import own_centre as OC
from prediction_market_bot.board_draws import price as P
from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees import reasons as R
from prediction_market_bot.decision_trees.arm_costs import fresh as FRESH
from prediction_market_bot.decision_trees.arm_costs import resting
from prediction_market_bot.decision_trees.leaf_map import DeltaSplits
from prediction_market_bot.decision_trees.router import Evidence, Situation, route, route_dual, route_record

SWITCH = "PM_BOARD_CHALLENGER"
SCHEMA_V1 = "board_challenger.v1"
SCHEMA = "board_challenger.v2"
READABLE_SCHEMAS = (SCHEMA_V1, SCHEMA)
# Rows per run in board mode. The 2026-12-16 series survey counts the open markets of priced shapes at NBA 2,843 / NFL 5,956 / NHL 1,694 across every
# open day; one evening's slate is a fraction of that. A row is ~1.1 KB of JSON, so 4,000 rows is ~4.4 MB of ledger per sport per evening (the box's
# disk room is the scarce thing, W118): above NBA and NHL's whole open board, below NFL's whole week. Games are kept whole, in tip order.
MAX_BOARD_ROWS = 4000
LEDGER = "exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl"
# the ledger row, key -> meaning (a test pins this list to what build_row emits)
FIELDS = {
    "schema": "board_challenger.v2 (v1 rows carry board_challenger.v1)", "ts": "UTC time the row was built", "sport": "nba|nfl|nhl|mlb", "ticker": "market ticker",
    "event": "event ticker", "game_key": "<sport>:<event suffix>", "family": "series ticker", "market_type": "registry market type",
    "band": "execution band", "leg": "parsed leg: kind/side/line/stat/player/period/yes", "serving_p": "the serving model's P(yes)",
    "engine_p": "the engine's P(yes) from the draws, None when unpriced", "engine_unpriced_reason": "why engine_p is None",
    "engine_mc_se": "Monte Carlo se of engine_p", "engine_resolved": ">=5 hits and misses in the draws",
    "draws": "model_id, seed, n, as_of, inputs_stamp of the GameDraws read", "dual": "router.DualRoute.record() (serving + engine route)",
    "yes_bid": "book at build time", "yes_ask": "book at build time", "orders": "always false", "kelly_fraction": "always 0",
    "mid": "mid of a two-sided book (NFL player rows, W175.1; else None)", "arm": "NFL player rows: NO_BET (no rule is tested); else None",
    "arm_reason": "why that arm", "game_facts": "W180.6 game facts {filters, note} from filter_supply under the game's own event name; None unless PM_BOARD_FACTS is on; logged only", "context": "W176.4 player-prop context (player type, role, who is out); None unless PM_PROPS_CONTEXT is on; logged only", "candidate_arms": "ride | fade | momentum | model | rest -> side and the price it would pay; logged, never ordered",
    "band_reason": "why band is None: no_tip | started | outside_band_windows",
    "reason_score": "W177.2 NBA game rows: one score from all the reasons, its arm and the reasons for / against in words; None unless PM_REASON_SCORE is on",
    # --- v2 ---
    "anchored_p": "engine P(yes) with the draws re-weighted to the market's quotes (None until an anchor_fn is given, or status != ok)",
    "anchored_mc_se": "Monte Carlo se of anchored_p (effective sample size)", "anchor_status": "ok | fallback_raw | infeasible | no_quotes | error:<T> | pricer_unweighted",
    "anchor_ess": "effective sample size of the weights", "anchor_on": "tickers whose quotes set the tilt", "quote_ts": "latest quote time used by the anchor",
    "row_source": "shadow (a serving-priced market) | board (every priced ticker of the slate, serving_p None)",
    "engine_route_basis": "anchored | raw_engine | prop_shape | None: which price the engine route used",
    # --- v2, W165.5 (prop rows only; None when PM_BOARD_PROP_SHAPES is OFF, for a non-prop row, or when no shape priced it) ---
    "prop_shape": "the shape that priced this player-prop rung (board_draws/prop_shapes.ROUTES; a fallback names the generic that priced it)",
    "prop_shape_evidence": "evidence id of the route row, e.g. 'W163.2 n=30g'; 'unmeasured' when the (sport, stat) has no row",
    "prop_shape_route": "routed | provisional | unmeasured: the status of the route row that priced it (prop_shapes.STATUS RULE); unmeasured = the flagged generic default",
    "prop_shape_p": "P(yes) from that shape, level solved at the ladder's main rung (engine_rung: draws tilted to it); None when unpriced",
    "prop_shape_status": "ok | fallback:<generic>:<why> | engine_unavailable:<why> | no_two_sided_main_rung | level_unsolved",
    # --- v2, W169.4 (full-game legs of the families game_routes sends to the engine; None otherwise) ---
    "gap_route": "{gap: engine_p - anchored_p, bin, changed: tree or side differs from the serving/engine route without the split, route: route_record}; challenger only",
}
COMBO_SOURCE = "combo"
# W169.4: the engine-gap split, challenger only. Its own frozen table (delta_split_config.json belongs to H-ANCHOR-CMP-1 and is not touched).
GAP_SPLIT_CONFIG = os.path.join(os.path.dirname(os.path.dirname(__file__)), "decision_trees", "leaf_maps", "engine_gap_w169.json")
_FAMILY_OF_KIND = {"ml": "moneyline", "spread": "spread", "total": "total", "team_total": "team_total"}
# W163.1: row_source "combo" = one row per Kalshi combo (MVE), built by scripts/run_pot_of_gold.py via ``build_combo_row``. Same schema id (v2); a v2
# reader that ignores unknown keys reads it, ``normalize_row`` passes it through. A combo row has its OWN key set (a combo is not a single leg).
COMBO_FIELDS = {
    "schema": "board_challenger.v2", "ts": "UTC time the row was built", "row_source": "combo", "sport": "nba|nfl|nhl|mlb|cross", "ticker": "combo market ticker",
    "collection": "mve collection series", "game_keys": "the games the legs span", "n_legs": "legs in the combo", "same_game": "one game, every leg parsed",
    "legs": "[{ticker, side}] as the combo lists them", "minutes_to_tip": "earliest game's tip minus ts, None without a tip", "band": "execution band of that horizon",
    "shape": "engine|standin: which anchored joint the arm rule and the RFQ ask were run on", "joint_version": "the joint version asked for (draws' stamp must equal it)",
    "draws": "{game_key: model_id, seed, n, as_of, inputs_stamp}", "anchor": "{game_key: status, ess, on}",
    "engine": "raw engine joint: p_all, p_priced_subset, p_naive, lift, mc_se, resolved, flags, legs_unpriced",
    "anchored_engine": "the engine joint on the anchor's weights (same fields)", "anchored_standin": "the stand-in joint on the same weights (same fields)",
    "routed_p": "anchored_<shape>.p_all, None when unpriced", "yes_bid": "combo quote at build time", "yes_ask": "combo quote at build time",
    "last_price": "last trade", "volume": "traded contracts", "quote_state": "bid|ask flags", "fee_at_ask": "taker fee at the ask (quant/money.fee at 1 contract, series default)",
    "rule": "{source, arm, edge_yes_after_fee, edge_no_after_fee, margin, pot_of_gold_ask}: the pot-of-gold entry rule evaluated at the combo's own quote",
    "rfq": "{status: quote|no_answer|not_requested|not_listed|failed, reason, rfq_id, time_to_quote_s, buy_yes_price, buy_no_price, overround, fee_at_buy_yes, fee_at_buy_no, yes_minus_routed, accept_possible}",
    "orders": "always false", "kelly_fraction": "always 0",
}


# W168.2: the fields a SETTLED COPY of a logged row adds (scripts/board_ledger_settle.py). Kept out of FIELDS / COMBO_FIELDS on purpose: those pin what the
# runner logs. A settled copy is every logged field unchanged plus these; the logged ledger is never rewritten.
SETTLEMENT_FIELDS = {
    "outcome": "the market's YES result, 1 or 0 (a combo ticker's own result on a combo row); on a player row what a YES paid, so a did-not-play row is a fraction (W175.1); absent until the market is settled, never inferred",
    "settled_at": "UTC: the market's settlement_ts, else when this copy was written (see settled_at_basis)",
    "settled_at_basis": "settlement_ts|written_at",
    "settlement_source": "kalshi_result (pregame_shadow/kalshi_results.py, the ticker-keyed source the shadow settle steps use) | kalshi_settlement_value (a player row, W175.1)",
}


def build_combo_row(*, ticker: str, collection: str, game_keys, legs, same_game: bool, ts: str, minutes_to_tip, band, shape: str, joint_version: str,
                    draws: Mapping, anchor: Mapping, engine: Mapping, anchored_engine: Mapping, anchored_standin: Mapping, quote: Mapping,
                    fee_at_ask, rule: Mapping, rfq: Mapping) -> dict:
    """One ``row_source="combo"`` ledger row. Pure: every number is passed in (the runner prices, this only shapes the row). ``routed_p`` is the
    anchored joint of ``shape``; orders false, Kelly 0 are written here, never taken from an argument."""
    if shape not in ("engine", "standin"):
        raise ValueError(f"shape must be engine|standin, got {shape!r}")
    sports = sorted({str(g).split(":", 1)[0] for g in game_keys})
    routed = (anchored_engine if shape == "engine" else anchored_standin).get("p_all")
    return {"schema": SCHEMA, "ts": ts, "row_source": COMBO_SOURCE, "sport": sports[0] if len(sports) == 1 else ("cross" if sports else ""),
            "ticker": ticker, "collection": collection, "game_keys": sorted(game_keys), "n_legs": len(legs), "same_game": bool(same_game),
            "legs": [{"ticker": t, "side": s} for t, s in legs], "minutes_to_tip": minutes_to_tip, "band": band, "shape": shape,
            "joint_version": joint_version, "draws": dict(draws), "anchor": dict(anchor), "engine": dict(engine),
            "anchored_engine": dict(anchored_engine), "anchored_standin": dict(anchored_standin), "routed_p": routed,
            "yes_bid": quote.get("yes_bid"), "yes_ask": quote.get("yes_ask"), "last_price": quote.get("last_price"), "volume": quote.get("volume"),
            "quote_state": quote.get("quote_state"), "fee_at_ask": fee_at_ask, "rule": dict(rule), "rfq": dict(rfq),
            "orders": False, "kelly_fraction": 0}


PROP_SHAPE_KEYS = ("prop_shape", "prop_shape_evidence", "prop_shape_route", "prop_shape_p", "prop_shape_status")
# W175.1, W180.6: what a row of a live sport carries about its own decision (None on a row with no parsed market or another sport)
DECISION_KEYS = ("mid", "arm", "arm_reason", "candidate_arms", "band_reason")
ARM_SPORTS = ("nfl", "nba", "nhl")          # W180.6: one decision path for every live sport, game lines and props
FACTS_SWITCH = "PM_BOARD_FACTS"            # "on" = game facts (filter_supply) are logged on each row. Default OFF (box memory unmeasured).
V2_ONLY = DECISION_KEYS + ("anchored_p", "anchored_mc_se", "anchor_status", "anchor_ess", "anchor_on", "quote_ts", "row_source", "engine_route_basis", "gap_route") + PROP_SHAPE_KEYS + ("context", "reason_score", "game_facts")


def quote_mid(bid, ask) -> Optional[float]:
    """The mid of a two-sided book, else None (an empty side is 0 or 1 on Kalshi, or missing)."""
    if bid is None or ask is None or not 0 < bid <= ask < 1:
        return None
    return round((bid + ask) / 2, 4)


PLAYERS_SWITCH = "PM_ONE_MACHINE_PLAYERS"   # W183.3, default OFF: player and hockey team-total rows read choices/<sport>_*.json


def players_enabled() -> bool:
    return os.environ.get(PLAYERS_SWITCH, "").strip().lower() == "on"


@lru_cache(maxsize=4)
def _choices(sport: str):
    return OM.load_choices(sport)


@lru_cache(maxsize=4)
def _fresh_choices(sport: str):
    """W185.5, behind PM_FRESH_WORTH (default OFF): the same file with each arm's worth moved by its own settled nights."""
    return FRESH.today(_choices(sport), sport)


def cell_choice(row: Mapping, leg, mid: Optional[float]) -> Optional[dict]:
    """The cell's own choice for a player or hockey team-total row; None for every other row (game lines are 183.2's)."""
    if mid is None or not (leg.kind == "player" or row.get("market_type") == "NHL_TEAM_TOTAL"):
        return None
    doc = _fresh_choices(leg.sport) if FRESH.enabled() else _choices(leg.sport)
    return OM.choose(doc, str(row.get("market_type")), str(row.get("band")), {"price": mid})


TIE_SWITCH = "PM_PROP_TIE_TOL"
TIE_TOL = 1e-9                       # probability units; a quote is whole cents, so anything this close is the same number (GG-2212)


def _same(a: float, b: float) -> bool:
    """``a == b``; with PM_PROP_TIE_TOL on, within TIE_TOL, so a side never comes from float rounding. Default OFF."""
    if os.environ.get(TIE_SWITCH, "").strip().lower() in ("on", "1", "true", "yes"):
        return abs(a - b) <= TIE_TOL
    return a == b


def prop_decision(row: Mapping, leg, p: Optional[float], prev_mid: Optional[float] = None) -> dict:
    """The decision fields of any live-sport row, game line or player prop (W175.1 SPEC, W180.6). The arm is NO_BET: no leaf has earned one, and no prop
    borrows a game leaf. The candidate arms are logged
    beside it with the price each would pay, so a later frozen test can score them; none is an order. ``p`` is our price, P(YES): the shape price for a prop, else the engine route price.
    Momentum follows the move in the mid since ``prev_mid`` (the previous row of the same ticker)."""
    out = dict.fromkeys(DECISION_KEYS)
    if leg.sport not in ARM_SPORTS or leg.kind is None:
        return out
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    mid = quote_mid(bid, ask)
    h = row.get("horizon_hours_to_start")
    band_reason = None
    if not row.get("band"):
        band_reason = "no_tip" if h is None else ("started" if h <= 0 else "outside_band_windows")

    def take(side):
        return {"side": side, "price": ask if side == "YES" else round(1 - bid, 4)}

    def rest(side):
        return {"side": side, "price": bid if side == "YES" else round(1 - ask, 4), "fill": "not_assumed"}

    def none(why):
        return {"side": None, "price": None, "reason": why}
    if mid is None:
        cands = {k: none("no_two_sided_quote") for k in ("ride", "fade", "momentum", "model", "rest")}
    else:
        fav = None if _same(mid, 0.5) else ("YES" if mid > 0.5 else "NO")
        other = {"YES": "NO", "NO": "YES"}
        model = None if p is None or _same(p, mid) else ("YES" if p > mid else "NO")
        why = ("no_shape_price" if leg.kind == "player" else "no_engine_price") if p is None else "price_equals_mid"
        mom = None if prev_mid is None or _same(prev_mid, mid) else ("YES" if mid > prev_mid else "NO")
        why_mom = "no_previous_quote" if prev_mid is None else "no_move"
        cands = {"ride": take(fav) if fav else none("mid_is_half"), "fade": take(other[fav]) if fav else none("mid_is_half"),
                 "momentum": take(mom) if mom else none(why_mom),
                 "model": take(model) if model else none(why), "rest": rest(model) if model else none(why)}
    out.update(mid=mid, arm="NO_BET", arm_reason="no_tested_rule", candidate_arms=cands, band_reason=band_reason)
    c = cell_choice(row, leg, mid) if players_enabled() else None
    if c:
        out.update(arm=c["pick"], arm_reason="choices_no_leaf_proven" if c["pick"] == "NO_BET" else "choices_leaf",
                   choice={"leaf": c["leaf"], "arms": c["arms"]})
    if leg.kind == "player" and resting.enabled():      # W185.1: the key exists only when PM_RESTING_ARM is on, so OFF is byte-identical
        a = resting.rest_answer(leg.sport.upper(), row.get("market_type"), row.get("band"), bid, ask)
        if a:
            out["resting"] = {**a, "judged_order": False, "note": "cell answer; only the strike declared in PREGAME_SHADOW_NBAREST is tested"}
    return out



def facts_enabled() -> bool:
    return os.environ.get(FACTS_SWITCH, "").strip().lower() == "on"


def game_event_ticker(leg) -> Optional[str]:
    """The game-series event ticker of any leg's game (W180.6): ``filter_supply`` cannot read a prop event's name for football or NBA points +
    rebounds + assists, so every market asks for its game's facts under the game's own name."""
    if leg.sport not in ARM_SPORTS or not leg.game_key:
        return None
    return f"KX{leg.sport.upper()}GAME-{leg.game_key.split(':', 1)[1]}"


def game_facts_fn(supply=None) -> Callable:
    """``fn(leg, now_iso)`` -> {"filters": dict | None, "note": why not | None}, one ``filter_supply`` answer per game. Never raises."""
    cache: dict = {}

    def fn(leg, now_iso: str) -> Optional[dict]:
        ev_tk = game_event_ticker(leg)
        if ev_tk is None:
            return None
        if ev_tk not in cache:
            try:
                nonlocal supply
                if supply is None:
                    from ..decision_trees.filter_supply import default_supply
                    supply = default_supply()
                filters, note = supply.for_row({"sport": leg.sport, "ts_utc": now_iso, "event_ticker": ev_tk, "series_ticker": ev_tk.split("-")[0]})
                cache[ev_tk] = {"filters": filters, "note": note}
            except Exception as e:  # noqa: BLE001  (facts never cost the row)
                cache[ev_tk] = {"filters": None, "note": f"error:{type(e).__name__}"}
        return cache[ev_tk]
    return fn


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


PLAYER_RUNGS_SWITCH = "PM_BOARD_PLAYER_RUNGS"        # "on" = anchor_fn_from anchors each quoted player's main rung too (W164.2). Default OFF.


def player_rungs_enabled() -> bool:
    return os.environ.get(PLAYER_RUNGS_SWITCH, "").strip().lower() == "on"


def anchor_fn_from(quotes_for: Callable[[str, str], Iterable], *, player_rungs: Optional[bool] = None, max_age_s: int = 2700,
                   ess_share: float = 0.10) -> Callable:
    """The ``anchor_fn(draws, game_key, decision_ts)`` ``run`` takes, built on ``anchor.anchor``. ``quotes_for(game_key, decision_ts)`` returns that
    game's quotes (``quotes.quotes_at`` over the slate's tickers: every ticker of the game the board rows carry, props included). ``player_rungs``
    None reads ``PM_BOARD_PLAYER_RUNGS`` (default OFF); True / False forces it. OFF is the game-lines-only anchor, byte for byte (the ledger rows
    are the same either way except ``anchor_on`` / ``anchored_p`` / ``anchor_ess``, which a player-rung run fills from the joint weights). One
    weight vector per game prices every row of that game: game lines, prop ladders and parlay legs are then consistent with each other."""
    from prediction_market_bot.board_draws import anchor as A

    def fn(draws, game_key, decision_ts):
        pr = player_rungs_enabled() if player_rungs is None else player_rungs
        return A.anchor(draws, list(quotes_for(game_key, decision_ts)), decision_ts=decision_ts, ess_floor=ess_share * draws.n,
                        max_age_s=max_age_s, player_rungs=pr)
    return fn


def situation_from_row(row: Mapping, tier: Optional[str], prev_mid: Optional[float] = None) -> Situation:
    """The same field mapping ``decision_trees/shadow_route.route_row`` uses, with the serving price as ``model_p``."""
    series = row.get("series_ticker") or str(row["market_ticker"]).split("-")[0]
    # board rows carry legs' lower-case sport; the leaf map and the skill table are keyed upper-case
    return Situation(sport=str(row.get("sport") or "").upper(), family=series, ticker=row["market_ticker"], event=row["event_ticker"], tier=tier,
                     yes_bid=row["yes_bid"], yes_ask=row["yes_ask"], half_spread=row.get("half_spread"), model_p=row.get("p_yes"),
                     market_type=row.get("market_type"), band=row.get("band"), prev_mid=prev_mid)


def _weights_uniform(w, tol: float = 1e-9) -> bool:
    import numpy as np
    w = np.asarray(w, float)
    return bool(w.size) and float(np.max(np.abs(w - 1.0 / w.size))) <= tol / w.size


def price_weighted(draws, leg, anchored) -> dict:
    """The leg priced on the anchor's weights: ``{"p", "mc_se", "status"}``. ``price.price_leg`` gets weights from 161.2; until it takes ``w``, uniform
    weights price exactly as the raw draws do and any other weights are NOT priced (status ``pricer_unweighted``), never silently unweighted."""
    import inspect
    import math
    w = getattr(anchored, "w", None)
    if w is None:
        return {"p": None, "mc_se": None, "status": "no_weights"}
    if "w" in inspect.signature(P.price_leg).parameters:
        r = P.price_leg(draws, leg, w)
        p, se = r["p"], r.get("mc_se")
    elif _weights_uniform(w):
        r = P.price_leg(draws, leg)
        p, se = r["p"], r["mc_se"]
    else:
        return {"p": None, "mc_se": None, "status": "pricer_unweighted"}
    if p is not None and se is None:
        ess = float(getattr(anchored, "ess", 0.0) or 0.0)
        se = math.sqrt(max(p * (1 - p), 0.0) / ess) if ess > 0 else None
    return {"p": p, "mc_se": se, "status": "ok"}


def _engine_only_dual(s: Situation, ev: Evidence, route_p: Optional[float]) -> dict:
    """The dual record when there is no serving price: only the engine route (the router is called on the engine p, never on a missing one)."""
    e = route_record(route(replace(s, model_p=route_p), ev)) if route_p is not None else None
    return {"serving_p": None, "engine_p": route_p, "serving": None, "engine": e, "same_tree": None, "same_side": None, "same_leaf": None}


@lru_cache(maxsize=1)
def gap_splits() -> DeltaSplits:
    return DeltaSplits.load(GAP_SPLIT_CONFIG)


def gap_route(s: Situation, ev: Evidence, leg, *, route_p: Optional[float], engine_p: Optional[float], anchored_p: Optional[float],
              splits: Optional[DeltaSplits] = None) -> Optional[dict]:
    """W169.4: the route with the engine-vs-market gap as a layer-2 split, logged beside the route without it. None for a leg outside the
    engine-routed families. The gap is engine minus anchored market; with no anchored price there is no gap. Nothing here orders or sizes."""
    fam = _FAMILY_OF_KIND.get(leg.kind)
    if fam is None or leg.period or GR.route_for(str(s.sport).lower(), fam)["route"] != "engine":
        return None
    splits = gap_splits() if splits is None else splits
    if engine_p is None or anchored_p is None or route_p is None:
        return {"gap": None, "bin": None, "changed": False, "route": None}
    gap = engine_p - anchored_p
    s2 = replace(s, model_p=route_p, engine_delta=gap)
    evc = replace(ev, delta_splits=splits)
    r = route(s2, evc)
    if any(str(x).startswith("delta_arm:") for x in r.reasons):
        r = route(replace(s2, model_p=engine_p), evc)   # a MODEL_FADE arm picks its side from the engine, not from the market's own price
    base = route(replace(s, model_p=route_p), ev)
    return {"gap": gap, "bin": splits.bin_of(gap), "changed": (r.tree, r.side) != (base.tree, base.side), "route": route_record(r)}


def build_row(row: Mapping, draws, ev: Evidence, *, tier: Optional[str], now_iso: str, prev_mid: Optional[float] = None,
              anchored=None, anchor_error: Optional[str] = None, row_source: str = "shadow", prop_shape: Optional[Mapping] = None, quote_prev: Optional[float] = None,
              reason_facts: Optional[Mapping] = None) -> dict:
    """One ledger row. ``draws`` = the game's GameDraws or None (then engine_p is None and only the serving route is recorded).
    ``anchored`` = the game's ``AnchoredDraws`` (or None); with ``row_source="board"`` there is no serving p and only the engine route is recorded.
    ``prop_shape`` = ``prop_shapes.prop_shape_fn_from``'s answer for this rung (or None = OFF / not a prop): the shape columns are filled from it and,
    when it priced the rung, the engine route runs on ``prop_shape_p`` (``engine_route_basis`` "prop_shape").
    ``reason_facts`` = the ticker's reason facts as of ``now_iso`` (``decision_trees/reasons.py``); without them only the book's reasons are known."""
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
        every = prov["inputs_stamp"].pop("minutes_priced_drawn", None)     # W187.1: a row keeps only its own player's pair
        if every and leg.player:
            prov["minutes_priced_drawn"] = json.loads(every).get(f"{leg.side}:{leg.player}")
        if pe is not None and not leg.yes:                      # a market ticker is the YES side; leg.yes is only False inside combos
            pe = 1.0 - pe
    ap = ase = None
    astatus = anchor_error
    if anchored is not None:
        astatus = anchored.status
        if anchored.status == "ok" and pe is not None:
            wp = price_weighted(draws, leg, anchored)
            astatus = "ok" if wp["status"] == "ok" else wp["status"]
            ap, ase = wp["p"], wp["mc_se"]
            if ap is not None and not leg.yes:
                ap = 1.0 - ap
    route_p, basis = (ap, "anchored") if ap is not None else ((pe, "raw_engine") if pe is not None else (None, None))
    psh = dict.fromkeys(PROP_SHAPE_KEYS)
    if prop_shape:
        sp = prop_shape.get("p")
        psh = {"prop_shape": prop_shape.get("shape"), "prop_shape_evidence": prop_shape.get("evidence_id"),
               "prop_shape_route": prop_shape.get("route_status"), "prop_shape_p": sp, "prop_shape_status": prop_shape.get("status")}
        if sp is not None:
            route_p, basis = sp, "prop_shape"
    s = situation_from_row(row, tier, prev_mid)
    rs = None
    if R.enabled():
        s = replace(s, facts=reason_facts)
        f = R.facts_from_situation(s)
        rs = None if f is None else R.decide(f, R.load_weights(), s.family, armed=R.armed())
    dual = _engine_only_dual(s, ev, route_p) if row_source == "board" else route_dual(s, ev, route_p).record()
    quote_ts = None
    if anchored is not None and getattr(anchored, "quotes_stamp", None):
        quote_ts = max(str(v).rsplit(" @ ", 1)[-1] for v in anchored.quotes_stamp.values())
    return {"schema": SCHEMA, "ts": now_iso, "sport": row.get("sport", ""), "ticker": row["market_ticker"], "event": row["event_ticker"],
            "game_key": leg.game_key, "family": s.family, "market_type": row.get("market_type"), "band": row.get("band"),
            "leg": {k: getattr(leg, k) for k in ("kind", "side", "line", "stat", "player", "period", "yes")},
            "serving_p": s.model_p, "engine_p": pe, "engine_unpriced_reason": why, "engine_mc_se": se, "engine_resolved": res,
            "draws": prov, "dual": dual, "yes_bid": row["yes_bid"], "yes_ask": row["yes_ask"], "orders": False, "kelly_fraction": 0,
            "anchored_p": ap, "anchored_mc_se": ase, "anchor_status": astatus,
            "anchor_ess": None if anchored is None else float(getattr(anchored, "ess", 0.0)),
            "anchor_on": None if anchored is None else list(getattr(anchored, "anchored_on", ())), "quote_ts": quote_ts,
            "row_source": row_source, "engine_route_basis": basis, **psh, **prop_decision(row, leg, psh["prop_shape_p"] if psh["prop_shape_p"] is not None else route_p,
                            prev_mid if quote_prev is None else quote_prev),
            "gap_route": gap_route(s, ev, leg, route_p=route_p, engine_p=pe, anchored_p=ap), "context": None, "reason_score": rs, "game_facts": None}


def normalize_row(r: Mapping) -> dict:
    """A v2-shaped view of any ledger row (a v1 row gets the v2 keys as None, ``row_source`` "shadow"). A reader of either version uses this."""
    out = dict(r)
    if out.get("schema") not in READABLE_SCHEMAS and not out.get("error"):
        raise ValueError(f"unknown board_challenger schema {out.get('schema')!r}")
    for k in V2_ONLY:
        out.setdefault(k, "shadow" if k == "row_source" else None)
    return out


def registry_names(series: str) -> tuple:
    """(family, market_type) for a series from the market-type registry, else ``("unregistered:<series>",) * 2``."""
    try:
        from prediction_market_bot.c5_execution.market_type_registry import market_type_for_series_ticker
        return series, market_type_for_series_ticker(series).name
    except (KeyError, ImportError):
        return f"unregistered:{series}", f"unregistered:{series}"


def board_rows(markets: Iterable[Mapping], *, max_rows: int = MAX_BOARD_ROWS, tip_for: Callable[[str], object] = lambda game_key: None) -> tuple:
    """(rows, stats): a challenger input row for every open ticker ``legs.parse_ticker`` prices. ``markets`` = dicts with ``ticker`` (or
    ``market_ticker``), ``yes_bid`` / ``yes_ask`` (dollars; None when that side is empty) and optionally ``event_ticker``, ``horizon_hours_to_start``.
    Rows are kept per whole game in ``tip_for(game_key)`` order (unknown tips last) until ``max_rows``; the rest are counted in ``stats``, not
    truncated mid-game. Unpriceable tickers are counted by reason."""
    from prediction_market_bot.pregame_shadow.bands import band_for_horizon
    by_game: dict = {}
    unpriced: dict = {}
    for m in markets:
        tk = m.get("market_ticker") or m.get("ticker")
        leg = L.parse_ticker(tk)
        if leg.kind is None or not leg.game_key:
            unpriced[leg.reason or "unparsed"] = unpriced.get(leg.reason or "unparsed", 0) + 1
            continue
        fam, mt = registry_names(tk.split("-")[0])
        h = m.get("horizon_hours_to_start")
        by_game.setdefault(leg.game_key, []).append({
            "market_ticker": tk, "event_ticker": m.get("event_ticker") or tk.rsplit("-", 1)[0], "sport": leg.sport, "series_ticker": tk.split("-")[0],
            "family": fam, "market_type": mt, "band": band_for_horizon(h) if h is not None else None, "horizon_hours_to_start": h,
            "yes_bid": m.get("yes_bid"), "yes_ask": m.get("yes_ask"), "p_yes": None})
    order = sorted(by_game, key=lambda g: (tip_for(g) is None, str(tip_for(g) or ""), g))
    rows, dropped_games, dropped_rows = [], 0, 0
    for g in order:
        if len(rows) + len(by_game[g]) > max_rows:
            dropped_games += 1
            dropped_rows += len(by_game[g])
            continue
        rows += sorted(by_game[g], key=lambda r: r["market_ticker"])
    return rows, {"games": len(order), "rows": len(rows), "unpriced": unpriced, "cap": max_rows, "dropped_games": dropped_games, "dropped_rows": dropped_rows}


def run(rows: Iterable[Mapping], draws_for: Callable[[str], object], ev: Evidence, *, tier_for: Callable[[Mapping], Optional[str]],
        now_iso: str, append: Callable[[dict], None], prev_mid_for: Callable[[Mapping], Optional[float]] = lambda r: None,
        force: bool = False, anchor_fn: Optional[Callable] = None, row_source: str = "shadow", prop_shape_fn: Optional[Callable] = None,
        context_fn: Optional[Callable] = None, reason_facts_fn: Optional[Callable] = None, facts_fn: Optional[Callable] = None,
        quote_prev_for: Callable[[Mapping], Optional[float]] = lambda r: None) -> list:
    """Pure core. ``draws_for(game_key)`` returns that game's GameDraws or None (a sport's adapter, cached by the caller; this never
    simulates). OFF (the default) returns [] before reading a row. A malformed row records an ERROR row, never stops the batch.
    ``anchor_fn(draws, game_key, decision_ts) -> AnchoredDraws`` (161.2's ``quotes_at`` + ``anchor``), called once per game: with it the v2 anchor
    fields are filled and the engine route runs on ``anchored_p``; without it they are None and the route is on the raw engine p (``raw_engine``).
    ``row_source="board"``: rows have no serving price (``serving_p`` None) and only the engine route is recorded.
    ``prop_shape_fn(draws, leg, now_iso) -> dict | None`` (``prop_shapes.prop_shape_fn_from``, W165.5): fills the ``prop_shape*`` columns of a player-prop
    row by its (sport, stat) route; None (the default, and the function's own OFF answer) leaves them None and the route unchanged.
    ``reason_facts_fn(ticker, now_iso) -> dict | None`` (W177.2): the reason facts for a row, read only when ``PM_REASON_SCORE`` is on."""
    if not (enabled() or force):
        return []
    if context_fn is None:  # W176.4: None again unless PM_PROPS_CONTEXT is on; logged only
        from ..decision_trees.props_context_data import context_fn as _props_context_fn
        context_fn = _props_context_fn()
    if facts_fn is None and facts_enabled():
        facts_fn = game_facts_fn()
    from ..decision_trees import game_path as GP               # here, not at the top: its player part imports this module
    out = []
    anch: dict = {}                                            # one game's anchor in hand at a time, like the draws
    for r in rows:
        try:
            leg = L.parse_ticker(r["market_ticker"])
            d = draws_for(leg.game_key) if leg.game_key else None
            a, aerr = None, None
            if anchor_fn is not None and d is not None:
                if leg.game_key not in anch:
                    anch.clear()
                    try:
                        anch[leg.game_key] = (anchor_fn(d, leg.game_key, now_iso), None)
                    except Exception as e:  # noqa: BLE001  (an anchor failure is a status on the row; the raw engine route still records)
                        anch[leg.game_key] = (None, f"error:{type(e).__name__}")
                a, aerr = anch[leg.game_key]
            ps = None
            if prop_shape_fn is not None and leg.kind == "player":
                try:
                    ps = prop_shape_fn(d, leg, now_iso)
                except Exception as e:  # noqa: BLE001  (a shape failure is a status on the row, not a lost row)
                    ps = {"shape": None, "evidence_id": None, "route_status": None, "p": None, "status": f"error:{type(e).__name__}"}
            rf = None
            if reason_facts_fn is not None and R.enabled():
                try:
                    rf = reason_facts_fn(r["market_ticker"], now_iso)
                except Exception:  # noqa: BLE001  (missing facts are unknown reasons, never a lost row)
                    rf = None
            row = build_row(r, d, ev, tier=tier_for(r), now_iso=now_iso, prev_mid=prev_mid_for(r), anchored=a, anchor_error=aerr,
                            row_source=row_source, prop_shape=ps, reason_facts=rf, quote_prev=quote_prev_for(r))
            if context_fn is not None and leg.kind == "player":
                try:
                    row["context"] = context_fn(r["market_ticker"], now_iso)
                except Exception as e:  # noqa: BLE001  (context never costs the row)
                    row["context"] = {"error": type(e).__name__}
            if facts_fn is not None:
                row["game_facts"] = facts_fn(leg, now_iso)
            if GP.parts_on():                                   # W189.2 (PM_GAME_PATH, OFF: nothing is added); the draws already in hand
                row.update(GP.decide(r, {"draws": d, "now": now_iso, "prev_mid": prev_mid_for(r)}))
            out.append(row)
        except Exception as e:  # noqa: BLE001  (logged as data; one bad row must not drop the rest)
            out.append({"schema": SCHEMA, "ts": now_iso, "ticker": r.get("market_ticker"), "error": f"{type(e).__name__}: {e}"[:200],
                        "row_source": row_source, "orders": False, "kelly_fraction": 0})
    for x in out:
        append(x)
    OC.side_log(out, draws_for, now_iso)          # W182.3: NFL at our margin, its own file, PM_NFL_OWN_CENTRE OFF
    return out


def append_jsonl(path: str) -> Callable[[dict], None]:
    def _w(row: dict) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a") as fh:
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")
    return _w
