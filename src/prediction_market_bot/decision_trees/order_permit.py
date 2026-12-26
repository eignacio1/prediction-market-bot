"""W176.6: one permit per order — PROVEN, MEASURING(test id) or NONE, with the reason. Pure: no I/O, no order, no clock.

Spec: ``12_EXPLORATORY/order_permit/SPEC.md``. PROVEN needs ``evidence_gate.gate``. MEASURING needs a registered test (name, scope,
end date, sample). The per-game limit is dollars of the game's worst 1% (``slate_exposure.game_worst_usd``), not a ticket count.
Anything this module cannot read or understand is NONE (M12).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np

from prediction_market_bot.c4_risk_engine import slate_exposure as se
from prediction_market_bot.decision_trees import evidence_gate as eg

PROVEN, MEASURING, NONE = "PROVEN", "MEASURING", "NONE"
STREAMS = ("arm", "props_arm", "props_shape", "engine_arm", "ride", "scorer_rest")
# leg key -> the field of an order it is matched against
SCOPE_KEYS = {"sports": "sport", "market_types": "market_type", "arms": "arm", "leaf_ids": "leaf_id"}


@dataclass(frozen=True)
class Permit:
    kind: str
    reason: str
    test_id: Optional[str] = None
    tests: Tuple[str, ...] = field(default_factory=tuple)  # every live test that names this order
    game: Optional[str] = None
    game_worst_usd: Optional[float] = None

    @property
    def allow(self) -> bool:
        return self.kind != NONE

    def as_fields(self) -> Dict[str, Any]:
        return {"permit": self.kind, "permit_reason": self.reason, "permit_test_id": self.test_id,
                "permit_tests": list(self.tests), "game": self.game, "game_worst_usd": self.game_worst_usd}


def _day(value: Any) -> date:
    return value if type(value) is date else date.fromisoformat(str(value))


def load_config(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Validated budgets. Raises on anything wrong: an unreadable budget is no permit for anybody."""
    limit = float(raw["game_limit_usd"])
    if not (math.isfinite(limit) and limit > 0):
        raise ValueError("game_limit_usd")
    tests, seen = [], set()
    for t in raw.get("test", []):
        tid, streams = str(t["id"]), tuple(t["streams"])
        if not tid or tid in seen or not streams or not set(streams) <= set(STREAMS):
            raise ValueError("test " + tid)
        unknown = set(t) - set(SCOPE_KEYS) - {"id", "streams", "starts", "ends", "max_games", "cap_exempt", "note"}
        if unknown:  # a misspelt scope key would silently widen the test
            raise ValueError(f"test {tid}: unknown keys {sorted(unknown)}")
        max_games = t.get("max_games")
        if max_games is not None and (type(max_games) is not int or max_games <= 0):
            raise ValueError("max_games " + tid)
        if type(t.get("cap_exempt", False)) is not bool:
            raise ValueError("cap_exempt " + tid)
        seen.add(tid)
        tests.append({**t, "id": tid, "streams": streams, "starts": _day(t["starts"]), "ends": _day(t["ends"]),
                      "max_games": max_games, "cap_exempt": t.get("cap_exempt", False)})
    return {"game_limit_usd": limit, "tests": tests}


def load_evidence(raw: Optional[Dict[str, Any]], today: date) -> List[eg.Leaf]:
    """The proven family, or [] when there is no file or it has expired. Raises on a malformed file."""
    if raw is None or today > _day(raw["expires"]):
        return []
    return [eg.Leaf(**row) for row in raw["family"]]


def make_leg(ticker: Any, side: Any, price_yes: Any, stake_usd: Any) -> Optional[dict]:
    """A leg ``slate_exposure`` can price, or None."""
    try:
        p, s = float(price_yes), float(stake_usd)
    except (TypeError, ValueError):
        return None
    if side not in ("yes", "no") or not (0.0 < p < 1.0) or not (math.isfinite(s) and s > 0) or se.game_key(ticker) is None:
        return None
    return {"ticker": str(ticker), "side": side, "price_yes": p, "stake_usd": s}


def matching(tests: Iterable[dict], stream: str, order: Dict[str, Any], today: date, used: Dict[str, Set[str]],
             game: str) -> List[dict]:
    """Live tests that name this order: stream and scope match, inside the dates, and the sample is not used up."""
    out = []
    for t in tests:
        if stream not in t["streams"] or not (t["starts"] <= today <= t["ends"]):
            continue
        if any(key in t and str(order.get(name) or "").upper() not in {str(v).upper() for v in t[key]}
               for key, name in SCOPE_KEYS.items()):
            continue
        games = used.get(t["id"], set())
        if t["max_games"] is not None and len(games) >= t["max_games"] and game not in games:
            continue
        out.append(t)
    return out


def decide(stream: str, order: Dict[str, Any], config: Dict[str, Any], family: Sequence[eg.Leaf], open_legs: Sequence[dict],
           used_games: Dict[str, Set[str]], today: date) -> Permit:
    """``order`` = ticker, side, price_yes, stake_usd plus sport, market_type, arm, leaf_id. ``open_legs`` = legs already ordered on
    this order's game (any stream). ``used_games`` = test id -> games it has already had a permit on."""
    if stream not in STREAMS:
        return Permit(NONE, "unknown stream")
    leg = make_leg(order.get("ticker"), order.get("side"), order.get("price_yes"), order.get("stake_usd"))
    if leg is None:
        return Permit(NONE, "bad input: ticker, side, price or stake")
    game = se.game_key(leg["ticker"])
    hits = matching(config["tests"], stream, order, today, used_games, game)
    names = tuple(t["id"] for t in hits)
    leaf = order.get("leaf_id")
    proven, why = False, "no evidence file"
    if family:
        # one game per leaf: an open order on this game from the same leaf already spent its evidence
        held = {game for o in open_legs if leaf and o.get("leaf_id") == leaf}
        proven, why = eg.gate(leaf, family, game, held)
    exempt = next((t for t in hits if t["cap_exempt"]), None)
    if exempt is not None:  # a frozen test keeps every order it would have had
        return Permit(MEASURING, "frozen test, game limit not applied", exempt["id"], names, game)
    if proven:
        kind, test_id, reason = PROVEN, None, why
    elif hits:
        kind, test_id, reason = MEASURING, hits[0]["id"], "registered test inside its budget"
    else:
        return Permit(NONE, "not proven (" + why + ") and no live test names it", None, names, game)
    same = [x for x in (make_leg(o.get("ticker"), o.get("side"), o.get("price_yes"), o.get("stake_usd")) for o in open_legs
                        if se.game_key(o.get("ticker")) == game) if x]
    if len(same) != sum(se.game_key(o.get("ticker")) == game for o in open_legs):
        return Permit(NONE, "bad input: an open order on this game cannot be priced", test_id, names, game)
    before = se.game_worst_usd(same) if same else 0.0
    after = se.game_worst_usd(same + [leg])
    if after > config["game_limit_usd"] + 1e-9 and after > before + 1e-9:
        return Permit(NONE, f"game limit: worst 1% {after:.2f} over {config['game_limit_usd']:.2f}", test_id, names, game, round(after, 2))
    return Permit(kind, reason, test_id, names, game, round(after, 2))


SAME_BET_PHI = 0.8  # structures_183/SPEC.md: (1 + phi) / 2 = 90% of the variance of the same bet twice


def one_budget(order: Dict[str, Any], open_legs: Sequence[dict], limit_usd: float, n: int = 20000) -> Dict[str, Any]:
    """W183.5: would ONE budget for the whole game, all streams together, take this order? Pure; it only cuts, and is only logged.

    Refused: the order is an opinion an open leg already holds, or the game's worst 1% passes ``limit_usd`` and rises. A pair whose link
    is not measured is never called the same bet; ``slate_exposure`` prices it as fully linked against us inside the worst case."""
    leg = make_leg(order.get("ticker"), order.get("side"), order.get("price_yes"), order.get("stake_usd"))
    if leg is None:
        return {"allow": False, "reason": "not_priced:ticker_side_price_or_stake"}
    game = se.game_key(leg["ticker"])
    raw = [o for o in open_legs if se.game_key(o.get("ticker")) == game]
    same = [x for x in (make_leg(o.get("ticker"), o.get("side"), o.get("price_yes"), o.get("stake_usd")) for o in raw) if x]
    out: Dict[str, Any] = {"game": game, "open_legs": len(raw)}
    if len(same) != len(raw):
        return {**out, "allow": False, "reason": "not_priced:an_open_order_on_this_game"}
    before = se.game_worst_usd(same, n) if same else 0.0
    after = se.game_worst_usd(same + [leg], n)
    out.update(game_worst_before_usd=round(before, 2), game_worst_after_usd=round(after, 2))
    if same:
        w = se.win_matrix(same + [leg], n, 0.0).astype(float)
        for i, o in enumerate(same):
            if se.link_missing(o["ticker"], leg["ticker"]) or not (w[i].std() > 0 and w[-1].std() > 0):
                continue
            if np.corrcoef(w[i], w[-1])[0, 1] >= SAME_BET_PHI:
                return {**out, "allow": False, "reason": "same_bet_twice", "same_as": o["ticker"] + " " + o["side"]}
    if after > limit_usd + 1e-9 and after > before + 1e-9:
        return {**out, "allow": False, "reason": "game_budget"}
    return {**out, "allow": True, "reason": "inside_the_game_budget"}
