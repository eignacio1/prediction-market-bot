"""W176.6: the switch, the open orders and the permit log around ``order_permit``. No order is placed or cancelled here.

``PM_ORDER_PERMIT``: off (default, and any unknown value) | log | on. Off returns before anything is read or written. ``log`` writes
the permit to ``order_permit/permits.jsonl`` and lets every order go. ``on`` withholds an order whose permit is NONE, and also when
the permit cannot be worked out or recorded (fail closed). Open bets = every order already submitted on the game by any stream,
filled or not; no result is read.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib  # type: ignore

from prediction_market_bot.c4_risk_engine import slate_exposure as se
from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.decision_trees import order_permit as op

SWITCH_ENV = "PM_ORDER_PERMIT"
OFF, LOG, ON = "off", "log", "on"
BUDGET_ENV = "PM_ONE_BUDGET"  # W183.5: log (anything else is off). There is no "on": it never changes what is sent.
HERE = Path(__file__).parent
CONFIG_PATH = HERE / "order_permit_tests.toml"
EVIDENCE_PATH = HERE / "order_permit_evidence.json"  # absent today: no leaf is proven (W173.7)
# order logs under the demo log directory
STREAM_LOGS = {"arm": "arm_orders", "props_arm": "props_arm_orders", "props_shape": "props_shape_orders",
               "engine_arm": "engine_arm_orders", "ride": "ride_board", "scorer_rest": "scorer_rest"}
ORDER_EVENTS = ("arm_order", "ride_order", "scorer_rest_order", "shadow_order")
CARRIED = ("row_id", "decision_id", "ticker", "sport", "market_type", "band", "arm", "leaf_id", "route")


def mode() -> str:
    v = str(pol.switch_value(SWITCH_ENV) or "").strip().lower()
    return v if v in (LOG, ON) else OFF


def permit_log_path() -> Path:
    return pol.log_path().parent / "order_permit" / "permits.jsonl"


def budget_log_path() -> Path:
    return pol.log_path().parent / "order_permit" / "one_budget.jsonl"


def log_one_budget(stream: str, order: Dict[str, Any], now: datetime) -> None:
    """W183.5: write what one budget a game would have said. Returns nothing and never raises: no caller can act on it."""
    try:
        if str(pol.switch_value(BUDGET_ENV) or "").strip().lower() != LOG:
            return
        entry = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "stream": stream, **{k: order[k] for k in CARRIED if k in order},
                 **{k: order.get(k) for k in ("side", "price_yes", "stake_usd")}}
        try:
            with CONFIG_PATH.open("rb") as fh:
                limit = op.load_config(tomllib.load(fh))["game_limit_usd"]
            game = se.game_key(order.get("ticker"))
            # "open" is what the budget itself let through: an order it refused is not held against the next one
            cut = {(r.get("stream"), r.get("ticker"), r.get("side"))
                   for r in _rows(budget_log_path(), game.split("|", 1)[1] if game else "") if r.get("allow") is False}
            legs = [o for o in (open_legs(game) if game else []) if (o["stream"], o["ticker"], o["side"]) not in cut]
            entry.update(op.one_budget(order, legs, limit))
        except Exception as e:  # noqa: BLE001
            entry.update(allow=None, reason="budget_error:" + type(e).__name__)
        path = budget_log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a") as fh:
            fh.write(json.dumps(entry, default=str) + "\n")
    except Exception:  # noqa: BLE001 - a log-only reading must never touch an order
        return


def order_logs() -> Dict[str, Path]:
    root = pol.log_path().parent
    out = {stream: root / folder / "orders.jsonl" for stream, folder in STREAM_LOGS.items()}
    out["shadow_flat_stake"] = pol.log_path()  # has no permit of its own; its orders still count against the game
    return out


def _rows(path: Path, needle: str = ""):
    """Parsed rows, one line at a time (GG-2014). A missing log is empty; any other read error raises."""
    if not path.exists():
        return
    with path.open() as fh:
        for line in fh:
            if needle and needle not in line:
                continue
            try:
                yield json.loads(line)
            except ValueError:
                continue  # a torn line


def open_legs(game: str) -> List[dict]:
    code = game.split("|", 1)[1]
    legs = []
    for stream, path in order_logs().items():
        for r in _rows(path, code):
            if r.get("event") not in ORDER_EVENTS or not r.get("ok") or se.game_key(r.get("ticker")) != game:
                continue
            side, price = r.get("side"), r.get("price_yes")
            if stream == "scorer_rest":  # its rows carry the YES limit as ``price`` and only ever buy YES
                side, price = side or "yes", r.get("price") if price is None else price
            legs.append({"ticker": r.get("ticker"), "side": side, "price_yes": price, "stake_usd": r.get("stake_usd"),
                         "leaf_id": r.get("leaf_id"), "stream": stream})
    return legs


def used_games(tests: List[dict]) -> Dict[str, Set[str]]:
    """test id -> games it has had an allowed order on, from the permit log."""
    capped = {t["id"] for t in tests if t["max_games"] is not None}
    used: Dict[str, Set[str]] = {}
    if capped:
        for r in _rows(permit_log_path()):
            if r.get("permit") != op.NONE and r.get("game"):
                for tid in capped.intersection(r.get("permit_tests") or ()):
                    used.setdefault(tid, set()).add(r["game"])
    return used


def permit_for(stream: str, order: Dict[str, Any], now: datetime) -> op.Permit:
    with CONFIG_PATH.open("rb") as fh:
        config = op.load_config(tomllib.load(fh))
    today = now.date()
    raw = json.loads(EVIDENCE_PATH.read_text()) if EVIDENCE_PATH.exists() else None
    family = op.load_evidence(raw, today)
    game = se.game_key(order.get("ticker"))
    return op.decide(stream, order, config, family, open_legs(game) if game else [], used_games(config["tests"]), today)


def _write(entry: dict) -> None:
    path = permit_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(entry, default=str) + "\n")


def check(stream: str, order: Dict[str, Any], now: datetime) -> Tuple[bool, str]:
    """The one call before a submit: (send the order?, why). Never raises."""
    log_one_budget(stream, order, now)
    try:
        m = mode()
    except Exception as e:  # noqa: BLE001 - an unreadable switch cannot be assumed off
        return False, "permit_error:" + type(e).__name__
    if m == OFF:
        return True, OFF
    entry = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "stream": stream, "permit_mode": m,
             **{k: order[k] for k in CARRIED if k in order},
             **{k: order.get(k) for k in ("side", "price_yes", "stake_usd")}}
    try:
        p = permit_for(stream, order, now)
        _write({**entry, **p.as_fields()})
        return (True, p.reason) if m == LOG else (p.allow, p.reason)
    except Exception as e:  # noqa: BLE001 - M12: under ``on`` any failure is no order
        why = "permit_error:" + (type(e).__name__ + ":" + str(e))[:120]
        try:
            _write({**entry, "permit": op.NONE, "permit_reason": why, "game": se.game_key(order.get("ticker"))})
        except Exception:  # noqa: BLE001
            pass
        return m == LOG, why
