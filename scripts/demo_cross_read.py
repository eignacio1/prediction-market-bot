#!/usr/bin/env python3
"""W163.3 step 1+3: book states of the DEMO-book orders, per arm family, and the DERIVED fill projection for DEMO_BOOK_CROSSING=edge. READ-ONLY,
COUNTS AND BOOK STATES ONLY: no settlement, outcome, close, markout, P&L or model probability is read or printed.

Population: arm-order log rows with event arm_order, ok, book_at_submit.book_source == "demo" (the demo-book orders since the 2026-12-17 flip). Per arm family:
  spread at submit (ticks), own-touch size and far-touch size buckets, how far our submitted price sat from our own touch (ticks) and from the far touch,
  the BREAKEVEN edge to cross = half-spread + exact taker fee at the far touch (what the arm's edge over the mid must beat), fills per order resting vs crossed
  (venue /portfolio/fills joined on order_id; is_taker per fill row).
Projection (DERIVED, labelled so): for an assumed own edge e over the mid, an edge arm (FADE, MODEL_FADE) crosses a share of its orders = those with breakeven < e
and a known far-touch size > 0; a crossed order is FULLY fillable when far size >= contracts wanted (stake / far price). Orders per week = the observed daily
mean x 7. E1/week = crossed x fillable + resting x the measured resting fill rate. Tree-state arms rest (no model edge), so their line is today's rate.
Python 3.9-safe. Stdout bounded; one DCR_JSON line."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, Optional, Set

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
import demo_book_funnel_read as dbf  # noqa: E402

SCHEMA = "demo_cross_read/1"
JSON_TAG = "DCR_JSON: "
EDGE_ARMS = ("FADE", "MODEL_FADE")
EDGE_GRID = (0.02, 0.05, 0.10)
SIZE_BUCKETS = ((0, 10, "0-10"), (10, 50, "10-50"), (50, float("inf"), "50+"))
TAKER_PLACEMENTS = ("demo_cross", "earned_leaf_taker", "branch_cross")
LABEL = ("COUNTS AND BOOK STATES ONLY. Demo-book orders (book_at_submit.book_source = demo). No outcome, settlement, price-after, P&L or model probability read. "
         "Projection lines are DERIVED from these book states and an ASSUMED edge grid, not measured crossing fills.")


def _fee(series: str, own_ask: float) -> Optional[float]:
    try:
        from prediction_market_bot.quant import money
        return float(money.fee_rate(series, min(max(own_ask, 0.01), 0.99), "taker"))
    except Exception:  # noqa: BLE001
        return None


def _bucket(v: Optional[float]) -> str:
    if v is None:
        return "unknown"
    return next(lbl for lo, hi, lbl in SIZE_BUCKETS if lo <= v < hi)


def _f(x) -> Optional[float]:
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def order_state(r: dict) -> Optional[dict]:
    """One demo-book arm_order row -> its book state (None when the row lacks a usable two-sided book)."""
    b = r.get("book_at_submit") or {}
    bid, ask, px, side = _f(b.get("yes_bid")), _f(b.get("yes_ask")), _f(r.get("price_yes")), r.get("side")
    if bid is None or ask is None or px is None or side not in ("yes", "no") or not (0 < bid < ask < 1):
        return None
    own_bid, own_ask = (bid, ask) if side == "yes" else (1 - ask, 1 - bid)
    own_px = px if side == "yes" else 1 - px
    far_size = _f(b.get("yes_ask_size") if side == "yes" else b.get("yes_bid_size"))
    own_size = _f(b.get("yes_bid_size") if side == "yes" else b.get("yes_ask_size"))
    fee = _fee(str(r.get("ticker") or "").split("-")[0], own_ask)
    stake = _f(r.get("stake_usd"))
    return {"arm": str(r.get("arm")), "spread_ticks": round((ask - bid) * 100), "own_size": _bucket(own_size), "far_size": _bucket(far_size),
            "from_own_touch_ticks": round((own_bid - own_px) * 100), "from_far_touch_ticks": round((own_ask - own_px) * 100),
            "breakeven": None if fee is None else round((own_ask - own_bid) / 2 + fee, 4), "far_known": far_size is not None and far_size > 0,
            "fillable": None if (far_size is None or not stake or own_ask <= 0) else far_size >= stake / own_ask,
            "taker_tag": r.get("placement") in TAKER_PLACEMENTS, "night": dbf.night_of(parse_ts(r.get("ts")) or datetime(1970, 1, 1, tzinfo=timezone.utc)),
            "oid": str(r.get("order_id") or "")}


def scan(path: Path, since: Optional[datetime]):
    per: Dict[str, Counter] = defaultdict(Counter)
    ids: Dict[str, Set[str]] = defaultdict(set)
    nights: Dict[str, Set[str]] = defaultdict(set)
    if not path.exists():
        return per, ids, nights
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            if '"arm_order"' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not (isinstance(r, dict) and dbf.classify(r) == "order"):
                continue
            t = parse_ts(r.get("ts"))
            if t is None or (since is not None and t < since):
                continue
            s = order_state(r)
            c = per[str(r.get("arm"))]
            c["orders"] += 1
            if s is None:
                c["book_unusable"] += 1
                continue
            nights[s["arm"]].add(s["night"])
            c["spread_ticks:" + (str(s["spread_ticks"]) if s["spread_ticks"] <= 4 else "5+")] += 1
            c["own_size:" + s["own_size"]] += 1
            c["far_size:" + s["far_size"]] += 1
            c["from_own_touch:" + (str(s["from_own_touch_ticks"]) if abs(s["from_own_touch_ticks"]) <= 3 else "4+")] += 1
            if s["far_known"] and s["breakeven"] is not None:
                for e in EDGE_GRID:
                    if s["breakeven"] < e:
                        c["crossable@%.2f" % e] += 1
                        if s["fillable"]:
                            c["crossable_fillable@%.2f" % e] += 1
            if s["taker_tag"]:
                c["tagged_taker"] += 1
            if s["oid"]:
                ids[s["arm"] + ("|taker" if s["taker_tag"] else "|resting")].add(s["oid"])
    return per, ids, nights


def project(per: Dict[str, Counter], fills: Dict[str, Counter], nights: Dict[str, Set[str]]) -> list:
    """DERIVED E1 per week per arm family at each assumed edge (see the module docstring)."""
    out = []
    for arm in sorted(per):
        c = per[arm]
        n_orders, n_nights = c["orders"], max(1, len(nights.get(arm, ())))
        rest = fills.get(arm + "|resting", Counter())
        o_rest = c["orders"] - c["tagged_taker"]
        rate = None if not o_rest else round(rest["filled_orders"] / o_rest, 4)
        per_week = round(n_orders / n_nights * 7)
        line = {"arm": arm, "orders": n_orders, "nights": n_nights, "orders_per_week": per_week, "resting_fills_per_order": rate, "rows": {}}
        for e in EDGE_GRID:
            if arm not in EDGE_ARMS:
                line["rows"]["%.2f" % e] = {"cross_share": 0.0, "e1_per_week": None if rate is None else round(per_week * rate, 1), "note": "tree-state arm rests"}
                continue
            cs = (c["crossable@%.2f" % e] / n_orders) if n_orders else 0.0
            fs = (c["crossable_fillable@%.2f" % e] / c["crossable@%.2f" % e]) if c["crossable@%.2f" % e] else 0.0
            e1 = None if rate is None else round(per_week * (cs * fs + (1 - cs) * rate), 1)
            line["rows"]["%.2f" % e] = {"cross_share": round(cs, 3), "fully_fillable_share_of_crossed": round(fs, 3), "e1_per_week": e1}
        out.append(line)
    return out


def run(path: Path, get: Optional[Callable], since: Optional[datetime], seconds: float) -> dict:
    per, ids, nights = scan(path, since)
    fills, meta = {}, {"pages": 0, "rows_seen": 0, "complete": False, "error": "no demo client" if get is None else "no orders"}
    if get is not None and any(ids.values()):
        first = since or datetime(2026, 12, 17, tzinfo=timezone.utc)
        fills, meta = dbf.fills_for(get, first.timestamp(), ids, seconds)
    arms = []
    for arm in sorted(per):
        f = {k: fills.get(arm + "|" + k, Counter()) for k in ("resting", "taker")}
        arms.append({"arm": arm, **dict(per[arm]), "fills_resting": dict(f["resting"]), "fills_tagged_taker": dict(f["taker"])})
    return {"schema": SCHEMA, "read_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "label": LABEL, "fills_pull": meta,
            "by_arm": arms, "projection_derived": project(per, fills, nights)}


def render(res: dict) -> str:
    L = ["demo cross read " + res["read_utc"], res["label"], "", "ARM  orders  spread_ticks  own_size  far_size  crossable@.02/.05/.10 (fully fillable)  resting fills/order"]
    for a, p in zip(res["by_arm"], res["projection_derived"]):
        cr = "/".join("%d(%d)" % (a.get("crossable@%.2f" % e, 0), a.get("crossable_fillable@%.2f" % e, 0)) for e in EDGE_GRID)
        L.append("  %-12s %5d  %s | %s | %s | %s | %s" % (a["arm"], a["orders"], {k[13:]: v for k, v in a.items() if k.startswith("spread_ticks:")},
                 {k[9:]: v for k, v in a.items() if k.startswith("own_size:")}, {k[9:]: v for k, v in a.items() if k.startswith("far_size:")}, cr, p["resting_fills_per_order"]))
    L += ["", JSON_TAG + json.dumps(res, separators=(",", ":"), default=str)]
    return "\n".join(L)


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=None)
    ap.add_argument("--seconds", type=float, default=600.0)
    ap.add_argument("--game-log", type=Path, default=dbf.LOGS["game_arms"])
    a = ap.parse_args(argv)
    import demo_fill_counterparty_read as dfc
    demo_get, _prod, why = dfc.make_getters()
    if demo_get is None:
        print("demo_cross_read: " + why + " (logs only; no fill counts)")
    print(render(run(a.game_log, demo_get, parse_ts(a.since) if a.since else None, a.seconds)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
