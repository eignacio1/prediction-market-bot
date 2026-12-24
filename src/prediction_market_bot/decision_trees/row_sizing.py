"""W113.1 Part A (D6 layers 6 -> 7): where a routed row meets ``c4_risk_engine.arm_sizing.size_for``.

Two callers, one rule:
  * ``order_decision`` - the full context an arm ORDER is sized with: what is already open on the event / the day / the arm
    (read from the arm order log) and the open legs of the SAME GAME, so the same-game cluster cap can bind.
  * ``row_decision``   - the row-level decision a ROUTED SHADOW ROW carries as ``size_for`` (layer-6 evidence): the same
    rule on an empty book. Cheap and pure: no log read, no I/O. It is evidence of the rule, not an order.

Kelly stays 0 (arm_sizing never places a Kelly stake; the Kelly-shaped stake is logged only). Demo only.

SAME-GAME LEGS. The rule merges open legs whose draws move together (phi >= 0.90). Order rows do not carry the engine's
joint draws, so today a leg's draws are built from its identity: the same market and the same side is the SAME event (one
exposure), the opposite side is its complement, a different market is independent. That is a floor, not the joint: a home
moneyline and a home spread are correlated and are NOT merged until ``DRAWS_PROVIDER`` is set to the 113.3 joint
(``provider(leg) -> bool ndarray`` over shared draws). Declared here so nobody reads "correlated legs are capped" as more than it is.

W173.5: ``PM_SAME_GAME_DRAWS=on`` (default OFF) gives game-line legs the measured same-game draws of ``slate_exposure`` and cuts an arm
order so it adds no more variance to the night than an unrelated flat bet. Off = the behaviour above, unchanged.

W177.4: ``PM_PAPER_STAKE=on`` (default OFF) adds ``paper_stake_usd`` / ``paper_stake_why`` / ``paper_evidence_step`` to the row decision:
the stake ``c4_risk_engine.paper_stake`` would size by evidence, BEFORE the game and night limits. Paper only: no order reads it.
"""
from __future__ import annotations

import json
import zlib
from functools import lru_cache
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import replace
from typing import Any, Callable, Dict, Iterable, List, Optional

import numpy as np

from prediction_market_bot.c4_risk_engine import arm_sizing as asz
from prediction_market_bot.c4_risk_engine import paper_stake as ps
from prediction_market_bot.c4_risk_engine import slate_exposure as sx
from prediction_market_bot.c5_execution.demo_fill_policy import switch_value
from prediction_market_bot.decision_trees.evidence import profit_bands as pbands
from prediction_market_bot.quant import money

N_DRAWS = 2000
# 113.3 plugs the NBA joint in here: leg dict {ticker, event_ticker, side, price_yes, market_type} -> bool array or None.
DRAWS_PROVIDER: Optional[Callable[[dict], Any]] = None

_MOMENTUM = ("MOMENTUM_FOLLOW", "MOMENTUM_FADE")
_REG: Dict[tuple, Any] = {}
LOOKS_PATH = Path(__file__).resolve().parents[3] / pbands.FORWARD_LOOKS


def sizing_arm(router: Optional[dict]) -> Optional[str]:
    """The arm_sizing name for a router decision. arm_sizing has no MOMENTUM or MODEL_FADE: the router's branch names the
    momentum direction; MODEL_FADE (fade the market on the model's larger net edge) sizes as FADE. None -> unrouted."""
    if not router or router.get("branch") in (None, "ERROR"):
        return None
    branch, arm = router.get("branch"), router.get("arm")
    if branch in _MOMENTUM:
        return branch
    a = arm or branch
    if a == "MOMENTUM":
        return "MOMENTUM_FOLLOW"
    if a == "MODEL_FADE":
        return "FADE"
    return a


def cell_for(row: dict) -> Any:
    """The registry cell of a row (market_type name + band value), or None when the row names none."""
    if not _REG:
        try:
            from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY
            for (mt, band), c in MARKET_TYPE_REGISTRY.items():
                _REG[(mt.name, band.value)] = c
        except Exception:  # noqa: BLE001
            _REG[("", "")] = None
    return _REG.get((str(row.get("market_type")), str(row.get("band"))))


def _p_win(row: dict, side: Optional[str]) -> Optional[float]:
    p = row.get("p_yes")
    if p is None or side not in ("yes", "no"):
        return None
    try:
        return float(p) if side == "yes" else 1.0 - float(p)
    except (TypeError, ValueError):
        return None


def _price(row: dict, side: Optional[str]) -> Optional[float]:
    mid = row.get("mid")
    if mid is None or side not in ("yes", "no"):
        return None
    return float(mid) if side == "yes" else 1.0 - float(mid)


def game_key(event_ticker: Optional[str]) -> str:
    """KXNBAGAME-26NOV12LALBOS and KXNBASPREAD-26NOV12LALBOS are the same game: the part after the series."""
    e = str(event_ticker or "")
    return e.split("-", 1)[1] if "-" in e else e


def same_game_on() -> bool:
    return sx.enabled(switch_value(sx.SWITCH_ENV))


def leg_draws(leg: dict) -> Optional[np.ndarray]:
    """Boolean 'this leg wins' draws. The provider (113.3 joint) when set, else identity draws (see module doc)."""
    if DRAWS_PROVIDER is not None:
        d = DRAWS_PROVIDER(leg)
        if d is not None:
            return np.asarray(d, bool)
    if same_game_on():
        d = sx.draws(leg, N_DRAWS)
        if d is not None:
            return d
    t = leg.get("ticker")
    if not t:
        return None
    yes = np.random.default_rng(zlib.crc32(str(t).encode())).random(N_DRAWS) < 0.5
    return yes if leg.get("side") == "yes" else ~yes


def open_exposure(placed: Iterable[dict], event_ticker: Optional[str], day: str, arm: str) -> dict:
    """Stake already placed (arm order log, ok orders) on this event / this UTC day / this arm, and the legs of this game."""
    ev, dy, am = 0.0, 0.0, 0.0
    legs: List[dict] = []
    gk = game_key(event_ticker)
    for e in placed:
        s = float(e.get("stake_usd") or 0)
        if e.get("event_ticker") == event_ticker:
            ev += s
        if str(e.get("ts", "")).startswith(day):
            dy += s
            if (e.get("size_arm") or e.get("arm")) == arm:
                am += s
        if gk and game_key(e.get("event_ticker")) == gk:
            legs.append(e)
    return {"event": ev, "day": dy, "arm": am, "legs": legs}


def order_decision(row: dict, router: dict, side: str, flat_stake_usd: float, placed: Iterable[dict],
                   now: Optional[datetime] = None, caps: Optional[asz.DemoBookCaps] = None) -> asz.SizeDecision:
    """Size one arm order. ``placed`` = the arm order log's ok orders (read once by the caller); ``caps`` = the demo
    book's cap profile (None -> arm_sizing.BASE_CAPS)."""
    caps = caps or asz.BASE_CAPS
    now = now or datetime.now(timezone.utc)
    arm = sizing_arm(router) or "NO_BET"
    ex = open_exposure(placed, row.get("event_ticker"), now.strftime("%Y-%m-%d"), arm)
    new = {"ticker": row.get("market_ticker"), "event_ticker": row.get("event_ticker"), "side": side,
           "price_yes": row.get("mid"), "market_type": row.get("market_type")}
    open_legs = [asz.OpenLeg(float(o.get("stake_usd") or 0),
                             leg_draws({"ticker": o.get("ticker"), "event_ticker": o.get("event_ticker"),
                                        "side": o.get("side"), "price_yes": o.get("price_yes"),
                                        "market_type": o.get("market_type")}), str(o.get("order_id") or ""))
                 for o in ex["legs"]]
    ctx = asz.SizingContext(price=_price(row, side), p_win=_p_win(row, side), flat_stake_usd=float(flat_stake_usd),
                            open_event_usd=ex["event"], open_day_usd=ex["day"], open_arm_usd=ex["arm"],
                            new_leg_draws=leg_draws(new), same_game_open=tuple(open_legs),
                            event_cap_usd=caps.event_usd, day_cap_usd=caps.day_usd,
                            default_arm_budget_usd=caps.arm_budget_usd)
    d = asz.size_for(arm, cell_for(row), ctx)
    return _same_game_cut(d, ctx, ex["legs"], new) if same_game_on() else d


def _same_game_cut(d: asz.SizeDecision, ctx: asz.SizingContext, legs: List[dict], new: dict) -> asz.SizeDecision:
    """Cut (never raise) the stake by what the open legs of this game already risk in the same direction."""
    def paid(o: dict) -> Optional[float]:
        p = o.get("price_yes")
        return None if p is None else float(p) if o.get("side") == "yes" else 1.0 - float(p)

    if d.stake_usd <= 0 or ctx.price is None or ctx.new_leg_draws is None:
        return d
    held = [(float(o.get("stake_usd") or 0), paid(o), o_leg.draws) for o, o_leg in zip(legs, ctx.same_game_open)
            if paid(o) is not None and o_leg.draws is not None]
    s = sx.variance_neutral_stake(ctx.flat_stake_usd, ctx.price, ctx.new_leg_draws, held)
    if s >= d.stake_usd:
        return d
    return replace(d, stake_usd=round(s, 4), binding_caps=tuple(d.binding_caps) + ("same_game_variance",))


@lru_cache(maxsize=4)
def _looks(path: str) -> tuple:
    """(every LEAF-MAP-FWD look, the leaves that earned their arm); both empty when the file is unreadable (rows then read MEASURING)."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)  # ledger-read-ok: the looks file, at most 116 small entries
    except (OSError, ValueError):
        return {}, {}
    return doc.get("looks", doc), pbands.forward_earned(doc)


def leaf_record(leaf_id: Optional[str], arm: Optional[str], path: Optional[str] = None) -> Optional[ps.Record]:
    """What the forward look says about this leaf's arm on games it was not chosen on, or None. ``leaf_map.json`` edges are not read."""
    looks, earned = _looks(str(path or LOOKS_PATH))
    v = looks.get(f"L|{leaf_id}")
    if not v or v.get("kind") != "leaf" or not v.get("scored") or v.get("arm") != arm:
        return None
    lo, hi, mean, games = v.get("lo90"), v.get("hi90"), v.get("mean"), v.get("games_with_position") or v.get("games")
    if lo is None or hi is None or mean is None or not games:
        return None
    return ps.Record(float(mean), int(games), (float(hi) - float(lo)) / (2 * ps.Z90), str(leaf_id) in earned)


def _paper_fields(row: dict, router: dict, arm: str) -> dict:
    side = (router.get("side") or "").lower() or None
    price = _price(row, side)
    ask = row.get("yes_ask") if side == "yes" else None
    if side == "no" and row.get("yes_bid") is not None:
        ask = 1.0 - float(row["yes_bid"])
    paid = float(ask) if ask is not None else price  # the touch when the row has it, else the mid
    cost = None
    if paid is not None and 0.0 < paid < 1.0:
        series = str(row.get("market_ticker") or "").split("-")[0]
        cost = paid + money.fee(series, paid, 100) / 100
    r = ps.size(arm != "NO_BET", leaf_record(router.get("leaf_id"), router.get("arm") or router.get("branch")), cost, side,
                row.get("reasons"))
    return {"paper_stake_usd": r.usd, "paper_stake_why": r.why, "paper_evidence_step": r.step, "paper_side": side,
            "paper_price_yes": None if row.get("mid") is None else float(row["mid"])}


def row_decision(row: dict, router: dict) -> Optional[dict]:
    """``{'size_for': {...}}`` for a routed shadow row (layer-6 evidence), or None when the row is unrouted / errored."""
    arm = sizing_arm(router)
    if arm is None:
        return None
    side = (router.get("side") or "").lower() or None
    d = asz.size_for(arm, cell_for(row), asz.SizingContext(price=_price(row, side), p_win=_p_win(row, side)))
    out = d.as_row_fields()
    out["size_for"]["context"] = "row_level_empty_book"
    if arm != (router.get("arm") or router.get("branch")):
        out["size_for"]["router_arm"] = router.get("arm") or router.get("branch")
    if sx.enabled(switch_value(ps.SWITCH_ENV)):
        try:
            out.update(_paper_fields(row, router, arm))
        except Exception as e:  # noqa: BLE001 - paper sizing never costs the row its size_for or its order
            out["paper_stake_error"] = (type(e).__name__ + ":" + str(e))[:160]
    return out
