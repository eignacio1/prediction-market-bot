#!/usr/bin/env python3
"""W177.3 exit manager: one decision per open demo bet per pass; DEMO host only.

PM_EXIT_STREAMS names the order logs it reads (default empty: it does nothing). PM_EXIT_MODE is off (default) | log | on.
log writes decisions and sends nothing; on cancels resting orders and sends reduce-only closing orders. It never opens or
enlarges a bet, never reads the arm-order stream as its own (LEAF-MAP-FWD / H-EXEC-4 own it), and sends one closing order
per position. --saved <orders.jsonl> prints the decisions for a saved log with no venue: every logged order is taken as
still resting and unfilled, the book as unknown.

Rules: decision_trees/exit_rules.py. The replay behind them is NBA winners only; every other bet is held (a resting order
is still pulled when its reason is dead). Spec: 12_EXPLORATORY/exit_rules/SPEC.md.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Optional

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "src"), str(REPO), str(REPO / "scripts")]

from prediction_market_bot.c5_execution import kill_switch_state as ksw  # noqa: E402
from prediction_market_bot.c5_execution.shadow_flat_stake import demo_host_ok  # noqa: E402
from prediction_market_bot.c5_execution import demo_fill_policy as pol  # noqa: E402
from prediction_market_bot.decision_trees import exit_rules as xr  # noqa: E402

STREAMS_ENV, MODE_ENV = "PM_EXIT_STREAMS", "PM_EXIT_MODE"
OFF, LOG, ON = "off", "log", "on"
STREAMS = {"props": "props_arm_orders", "ride": "ride_board", "scorer": "scorer_rest",
           "engine": "engine_arm_orders", "shape": "props_shape_orders"}
NEVER = "arm_orders"                 # read only to find shared tickers; never acted on
REPLAYED_SERIES = ("KXNBAGAME",)     # the only kind of bet any rule has been judged on
BAND = "T4-EXIT"
STALE_DAYS = 3                       # no position this long after the order: the bet is over, stop asking


def mode() -> str:
    m = os.environ.get(MODE_ENV, OFF).strip().lower()
    return m if m in (LOG, ON) else OFF


def streams() -> list:
    return [s for s in (x.strip() for x in os.environ.get(STREAMS_ENV, "").split(",")) if s in STREAMS]


def base_dir() -> Path:
    return pol.log_path().parent


def read_rows(path: Path, needle: tuple = ()) -> Iterable[dict]:
    """Stream a jsonl log; `needle` skips lines that cannot matter without parsing them."""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if needle and not any(n in line for n in needle):
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    yield row
    except FileNotFoundError:
        return


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")
        fh.flush()


def is_order(row: dict) -> bool:
    return bool(row.get("ok") is True and row.get("order_id") and row.get("ticker")
                and row.get("side") in ("yes", "no") and "cancel" not in str(row.get("event", "")))


def load_bets(logs: dict, done: set) -> tuple[list, dict]:
    """(bets, latest_who_out by event). One bet per (ticker, side) across the named streams."""
    bets: dict = {}
    who: dict = {}
    for stream, path in logs.items():
        rows = list(read_rows(path, ('"order_id"', '"who_out"')))
        cancelled = {r.get("order_id") for r in rows if "cancel" in str(r.get("event", "")) and r.get("ok")}
        for r in rows:
            ev = r.get("event_ticker")
            if ev and isinstance(r.get("who_out"), list) and str(r.get("ts", "")) >= who.get(ev, ("",))[0]:
                who[ev] = (str(r.get("ts", "")), [dict(w, report_at=w.get("report_at") or r.get("ts")) for w in r["who_out"]])
            if not is_order(r) or r["order_id"] in done:
                continue
            b = bets.setdefault((r["ticker"], r["side"]), {"ticker": r["ticker"], "side": r["side"], "stream": stream,
                                                           "event_ticker": ev, "orders": {}})
            b["orders"][r["order_id"]] = dict(r, cancelled=r["order_id"] in cancelled)
    return list(bets.values()), {k: v[1] for k, v in who.items()}


def own_entry(row: dict) -> Optional[float]:
    if row.get("entry_price") is not None:
        return float(row["entry_price"])
    yes = row.get("price_yes")
    if yes is None:
        return None
    return float(yes) if row["side"] == "yes" else 1.0 - float(yes)


def own_book(client: Any, ticker: str, side: str) -> tuple[Optional[float], Optional[float]]:
    """(bid, ask) of the side we hold, from the DEMO book; None for an empty or unreadable side."""
    ok, book = client.get_demo_market_book(ticker)
    if not ok:
        return None, None
    yb, ya = book.get("yes_bid") or 0.0, book.get("yes_ask") or 0.0
    bid, ask = (yb, ya) if side == "yes" else (1.0 - ya if ya > 0 else 0.0, 1.0 - yb if yb > 0 else 0.0)
    return (bid if 0 < bid < 1 else None), (ask if 0 < ask < 1 else None)


def order_state(client: Any, order_id: str) -> Optional[tuple[int, int]]:
    """(filled, resting) contracts, or None when the venue cannot be read."""
    ok, data = client.get_order(order_id)
    if not ok:
        return None
    o = data.get("order", data)
    status = o.get("status")
    if status not in ("resting", "canceled", "executed"):
        return None
    try:
        filled = int(float(o.get("fill_count_fp", o.get("fill_count")) or 0))
        left = int(float(o.get("remaining_count_fp", o.get("remaining_count")) or 0))
    except (TypeError, ValueError):
        return None
    return filled, (left if status == "resting" else 0)


def position(client: Any, ticker: str) -> Optional[float]:
    """Signed net contracts on the account (+ YES, - NO), or None when unreadable."""
    ok, data = client._get("/portfolio/positions", {"ticker": ticker, "limit": 100}, authenticated=True)
    if not ok or not isinstance(data, dict) or "market_positions" not in data:
        return None
    try:
        return sum(float(p.get("position_fp", p.get("position")) or 0)
                   for p in data["market_positions"] or [] if p.get("ticker") == ticker)
    except (TypeError, ValueError):
        return None


def rule_for(ticker: str, entry: float) -> tuple[xr.Rule, str]:
    if str(ticker).split("-")[0] not in REPLAYED_SERIES:
        return xr.RULES["hold"], "not_tested"
    kind = xr.kind_of(entry)
    return xr.RULES[xr.RULE_MAP[kind]], kind


def decide(bet: dict, client: Any, now: datetime, *, shared: set, closes: set, who: dict, halted: Optional[str]) -> Optional[dict]:
    """The decision for one bet, without sending anything. None: the bet is not open (nothing resting, nothing held).
    Keys starting "_" are what `on` mode needs to act on and are not logged."""
    ticker, side, orders = bet["ticker"], bet["side"], bet["orders"]
    out = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "event": "exit_decision", "stream": bet["stream"], "ticker": ticker,
           "side": side, "order_ids": sorted(orders), "action": xr.HOLD, "contracts": 0, "_pull": [], "_close": 0}

    try:
        newest = max(str(r.get("ts", "")) for r in orders.values())
        age = (now - datetime.fromisoformat(newest.replace("Z", "+00:00"))).days
    except (ValueError, TypeError):
        age = 0
    states = {oid: order_state(client, oid) for oid in orders}
    if any(s is None for s in states.values()):
        if age >= STALE_DAYS and position(client, ticker) == 0:   # an old order the venue no longer serves
            return dict(out, _done=list(orders))
        return dict(out, reason="venue_unreadable:order")
    filled = sum(s[0] for s in states.values())
    resting = {oid: s[1] for oid, s in states.items() if s[1] > 0 and not orders[oid].get("cancelled")}
    net = position(client, ticker) if filled else 0.0
    if net is None:
        return dict(out, reason="venue_unreadable:position")
    held = int(min(filled, max(0.0, net if side == "yes" else -net)))
    if not held and not resting:
        out["_done"] = list(orders) if (not filled or age >= STALE_DAYS) else []
        return out if out["_done"] else None

    bid, ask = own_book(client, ticker, side)
    entries = [(own_entry(r), r) for r in orders.values()]
    entry = next((e for e, _ in entries if e is not None), None)
    out.update(held_contracts=held, resting_contracts=sum(resting.values()), bid=bid, entry=entry)
    if halted:
        return dict(out, reason="kill_switch_halted")

    pulls = {}
    for oid in resting:
        row = orders[oid]
        why = xr.reason_dead({"side": side, "limit": own_entry(row), "ts": row.get("ts"), "team": row.get("team"),
                              "who_out": row.get("who_out"), "reasons": row.get("reasons")},
                             latest_who_out=who.get(bet.get("event_ticker")), own_bid=bid, own_ask=ask)
        if why:
            pulls[oid] = why

    action, reason = xr.HOLD, "resting; its reason stands or is unknown" if resting else "held"
    if held:
        if ticker in shared:
            reason = "another stream holds this ticker: not ours to sell"
        elif (ticker, side) in closes:
            reason = "closing order already sent for this position"
        elif entry is None:
            reason = "no entry price on the order row"
        else:
            rule, kind = rule_for(ticker, entry)
            d = xr.evaluate(rule, entry=entry, contracts=held, bid=bid, whole=True)
            action, reason = d.action, f"{kind}:{rule.name}:{d.reason}"
            if action != xr.HOLD:
                out["_close"] = min(d.contracts, held)
                out["contracts"] = out["_close"]
    if pulls:
        out["_pull"] = sorted(pulls)
        if action == xr.HOLD:
            action, reason = xr.PULL, "; ".join(sorted(set(pulls.values())))
    if out["_close"]:                      # leaving the position: nothing of this bet may keep resting
        out["_pull"] = sorted(resting)
    return dict(out, action=action, reason=reason)


def act(d: dict, client: Any, closes_path: Path, closes: set) -> dict:
    """`on` mode: cancel what the decision pulls, then send at most one closing order. Returns what was sent."""
    sent: dict = {}
    for oid in d["_pull"]:
        ok, resp = client.cancel_order(oid, market_ticker=d["ticker"])
        sent.setdefault("cancelled", {})[oid] = bool(ok or (resp or {}).get("error") == "HTTP 404")
    if not d["_close"]:
        return sent
    if not all(sent.get("cancelled", {}).values()):
        return dict(sent, close="not_sent:cancel_failed")
    # The cancel may have raced a fill: read the position again and never send more than is held now.
    net = position(client, d["ticker"])
    bid, _ = own_book(client, d["ticker"], d["side"])
    if net is None or bid is None:
        return dict(sent, close="not_sent:venue_unreadable")
    n = min(d["_close"], int(max(0.0, net if d["side"] == "yes" else -net)))
    if n < 1:
        return dict(sent, close="not_sent:nothing_held")
    cid = str(uuid.uuid5(uuid.NAMESPACE_URL, "exit-manager/" + "|".join([d["ticker"], d["side"], *d["order_ids"]])))
    # The intent is written BEFORE the order: a crash or a timeout after this line can never produce a second close.
    append(closes_path, {"ts": d["ts"], "event": "exit_close_intent", "ticker": d["ticker"], "side": d["side"],
                         "contracts": n, "bid": bid, "client_order_id": cid})
    closes.add((d["ticker"], d["side"]))
    o = client.close_position(d["ticker"], d["side"], n, bid, client_order_id=cid, band=BAND)
    result = {"event": "exit_close", "ts": d["ts"], "ticker": d["ticker"], "side": d["side"], "asked": n,
              "filled": o.contracts, "ok": o.ok, "status": o.status, "order_id": o.order_id, "error": o.error,
              "bid": bid, "client_order_id": cid}
    append(closes_path, result)
    return dict(sent, close=result["status"], filled=o.contracts, asked=n)


def run(client: Any, now: datetime, run_mode: str, names: list, root: Path) -> dict:
    out_dir = root / "exit_manager"
    decisions, closes_path, done_path = out_dir / "decisions.jsonl", out_dir / "closes.jsonl", out_dir / "done.jsonl"
    done = {r.get("order_id") for r in read_rows(done_path)}
    bets, who = load_bets({n: root / STREAMS[n] / "orders.jsonl" for n in names}, done)
    others = [root / d / "orders.jsonl" for n, d in STREAMS.items() if n not in names]
    others += [root / NEVER / "orders.jsonl", pol.log_path()]
    wanted = {b["ticker"] for b in bets}
    shared = {r["ticker"] for p in others for r in read_rows(p, ('"order_id"',))
              if r.get("order_id") and r.get("ticker") in wanted}
    closes = {(r.get("ticker"), r.get("side")) for r in read_rows(closes_path) if r.get("event") == "exit_close_intent"}
    halted = ksw.halt_reason()           # band unnamed: any halt flag stops everything this job would send
    summ = {"mode": run_mode, "streams": names, "bets": len(bets), "decisions": 0, "actions": {}, "sent": 0, "halted": halted}
    for bet in bets:
        try:
            d = decide(bet, client, now, shared=shared, closes=closes, who=who, halted=halted)
        except Exception as e:  # noqa: BLE001 - one unreadable bet never hides the others
            d = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "event": "exit_decision", "ticker": bet["ticker"],
                 "side": bet["side"], "action": xr.HOLD, "reason": "error:" + type(e).__name__, "_pull": [], "_close": 0}
        if d is None:
            continue
        for oid in d.get("_done", []):
            append(done_path, {"order_id": oid, "ts": d["ts"]})
        if d.get("_done"):
            continue
        if run_mode == ON and not halted and (d["_pull"] or d["_close"]):
            d["sent"] = act(d, client, closes_path, closes)
            summ["sent"] += 1
        append(decisions, dict({k: v for k, v in d.items() if not k.startswith("_")}, mode=run_mode))
        summ["decisions"] += 1
        summ["actions"][d["action"]] = summ["actions"].get(d["action"], 0) + 1
    return summ


def saved_decisions(path: Path, now: datetime) -> list:
    """Dry run over a saved order log, no venue: every logged order taken as resting and unfilled, book unknown."""
    bets, who = load_bets({"saved": path}, set())

    class Saved:
        def get_order(self, oid):
            return True, {"status": "resting", "fill_count": 0, "remaining_count": 1}

        def get_demo_market_book(self, ticker):
            return False, {}

    return [{k: v for k, v in decide(b, Saved(), now, shared=set(), closes=set(), who=who, halted=None).items()
             if not k.startswith("_")} for b in bets]


def main(argv=None, client=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saved", help="print decisions for a saved order log; no venue, nothing written")
    ap.add_argument("--now", help="ISO UTC override (testing only)")
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    if a.saved:
        for d in saved_decisions(Path(a.saved), now):
            print(json.dumps(d, sort_keys=True))
        return 0
    summ: dict = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "runner": "exit_manager", "mode": mode(), "streams": streams()}

    def done(note: str) -> int:
        print(json.dumps(dict(summ, note=note), sort_keys=True))
        return 0

    if mode() == OFF or not streams():
        return done("off or no streams named: nothing read, nothing sent")
    if not demo_host_ok():
        return done("host is not demo: nothing read, nothing sent")
    if client is None:
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            return done(f"no demo client: {why}")
    root = base_dir()
    (root / "exit_manager").mkdir(parents=True, exist_ok=True)
    with open(root / "exit_manager" / "lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return done("previous pass still running")
        summ.update(run(client, now, mode(), streams(), root))
    return done("pass complete")


if __name__ == "__main__":
    raise SystemExit(main())
