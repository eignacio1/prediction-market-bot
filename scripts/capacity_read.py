#!/usr/bin/env python3
"""READ-ONLY (W121.3 / B-097): fillable size per cell and arm, from depth logged at submit and the depth archive's full ladders.

Two sources, never mixed in one number:
  ORDERS  logs/arm_orders/orders.jsonl (+ .gz): every arm order logs `book_at_submit` (yes_bid, yes_ask, spread, yes_bid_size,
          yes_ask_size, own_touch_size) at decision time. Depth is MEASURED LIVE per order (CLAUDE.md: never a constant). Only the
          TOUCH size is logged, so ticks 1 / 2 / 3 behind the touch are not measurable from orders (reported as null, with the reason).
  LADDER  exp_output/DEPTH_ARCHIVE/depth_*.jsonl (capture_depth.py, full ladder retained). Series: MLB and NFL only. No NBA / NHL
          ladder is captured today (a registered gap; adding series is a new live component and is not done here).

Per (sport, market_type, band, arm): n orders, own-touch size (the queue ahead of a resting order), cross-touch size (the OPPOSITE
touch: what a taker crossing the spread meets), spread, by time to start. Opportunities / day = distinct (ticker, side, arm) per UTC
day among routed rows (orders and routed skips), post-GG-1771-epoch only. Writes nothing; stdout JSON only. Python 3.9-safe.
FILLS (W137.6): `fills` = net per FILLED contract after the fee charged, by arm x sport and by cell, game-clustered 90% interval, from the
complete fill join (placement/fill_join.run, read-only demo GETs; the same pulls as fill_join_read.py, whose output drops the per-order
records and so cannot give arm x sport with an interval). --no-fills skips it.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot.io_jsonl import glob_files, iter_jsonl  # noqa: E402
from prediction_market_bot.c5_execution.placement.join import TAKER  # noqa: E402  W152.4 (GG-2064)

EPOCH = "2026-11-06T01:03:42Z"  # GG-1771 / GG-1784: post-epoch only
ARMS = ("RIDE", "FADE", "MOMENTUM", "MODEL_FADE")
NOT_ROUTED = ("no_bet", "unrouted", "production_host_refused", "kill_switch_halted", "row_missing_fields")
BUCKETS = (("0-2h", 0.0, 2.0), ("2-6h", 2.0, 6.0), ("6-24h", 6.0, 24.0), ("24h+", 24.0, 1e9))
TICKS = (0, 1, 2, 3)  # levels at the touch (0) and up to k ticks worse; one tick = 1 cent on Kalshi


def bucket(h: Optional[float]) -> str:
    if h is None:
        return "unknown"
    for name, lo, hi in BUCKETS:
        if lo <= h < hi:
            return name
    return "unknown"


def pct(v: List[float], q: float) -> Optional[float]:
    if not v:
        return None
    s = sorted(v)
    i = (len(s) - 1) * q
    lo, hi = int(i), min(int(i) + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (i - lo), 4)


def dist(v: Iterable[Optional[float]]) -> dict:
    x = [float(a) for a in v if a is not None]
    return {"n": len(x), "p25": pct(x, .25), "median": pct(x, .5), "p75": pct(x, .75)}


def _f(x: Any) -> Optional[float]:
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def order_sizes(r: dict) -> dict:
    """own-touch and cross-touch size (contracts) for one placed order. YES rests on the bid / crosses at the ask; NO the reverse."""
    b = r.get("book_at_submit") or {}
    bid, ask = _f(b.get("yes_bid_size")), _f(b.get("yes_ask_size"))
    own = _f(b.get("own_touch_size"))
    yes = r.get("side") == "yes"
    cross = ask if yes else bid
    spread = _f(b.get("spread"))
    return {"own": own, "cross": cross, "spread": spread}


def orders_table(rows: Iterable[dict]) -> dict:
    cells: Dict[str, dict] = {}
    opp: Dict[str, set] = defaultdict(set)
    days: Dict[str, set] = defaultdict(set)
    for r in rows:
        ev, ts = r.get("event"), str(r.get("ts") or "")
        if ts < EPOCH or r.get("arm") not in ARMS:
            continue
        sport = r.get("sport") or "?"
        key = f"{sport}|{r.get('market_type')}|{r.get('band')}|{r.get('arm')}"
        day = ts[:10]
        days[sport].add(day)
        placed = ev == "arm_order" and r.get("ok")
        routed_skip = ev == "arm_skip" and not any(str(r.get("reason", "")).startswith(x) for x in NOT_ROUTED)
        if placed or routed_skip or ev == "arm_would_order":
            opp[key].add((day, r.get("ticker"), r.get("side") or r.get("router_side") or "?"))
        if not placed:
            continue
        sz = order_sizes(r)
        c = cells.setdefault(key, {"sport": sport, "market_type": r.get("market_type"), "band": r.get("band"),
                                   "arm": r.get("arm"), "orders": 0, "own": [], "cross": [], "spread": [],
                                   "by_bucket": defaultdict(lambda: {"own": [], "cross": []}), "stake": [], "entry": []})
        c["orders"] += 1
        c["own"].append(sz["own"]); c["cross"].append(sz["cross"]); c["spread"].append(sz["spread"])
        c["stake"].append(_f(r.get("stake_usd"))); c["entry"].append(_f(r.get("entry_price")))
        bk = c["by_bucket"][bucket(_f(r.get("hours_to_start")))]
        bk["own"].append(sz["own"]); bk["cross"].append(sz["cross"])
    out = []
    for k, c in sorted(cells.items()):
        sport = c["sport"]
        nd = max(len(days[sport]), 1)
        out.append({"cell": k, "sport": sport, "market_type": c["market_type"], "band": c["band"], "arm": c["arm"],
                    "n_orders": c["orders"], "own_touch_contracts": dist(c["own"]), "cross_touch_contracts": dist(c["cross"]),
                    "spread": dist(c["spread"]), "stake_usd": dist(c["stake"]), "entry_price": dist(c["entry"]),
                    "by_hours_to_start": {b: {"own": dist(v["own"]), "cross": dist(v["cross"])}
                                          for b, v in sorted(c["by_bucket"].items())},
                    "opportunities": len(opp.get(k, ())), "days_sport_logged": nd,
                    "opportunities_per_day": round(len(opp.get(k, ())) / nd, 3)})
    cells_opp_only = sorted(k for k in opp if k not in cells)
    return {"cells": out, "cells_with_opportunities_but_no_placed_order": cells_opp_only,
            "days_by_sport": {s: {"n": len(d), "first": min(d), "last": max(d)} for s, d in days.items()}}


def ladder_depth(book: dict, side: str) -> Optional[dict]:
    """Contracts a taker could buy `side` within k ticks of the touch, from one full ladder {'yes': [[cents, size]], 'no': [...]}.
    Buying YES lifts the YES ask = 100 - NO bid; so its levels are the NO bids, best (highest) first. Buying NO uses the YES bids."""
    book_side = "no" if side == "yes" else "yes"
    lv = sorted(((int(p), int(s)) for p, s in (book.get(book_side) or []) if s), reverse=True)
    if not lv:
        return None
    best = lv[0][0]
    return {f"within_{k}": sum(s for p, s in lv if best - p <= k) for k in TICKS}


def ladder_table(files: List[str]) -> dict:
    agg: Dict[str, dict] = {}
    n_rows = 0
    for f in files:
        for r in iter_jsonl(f):
            book, series = r.get("book"), r.get("series_ticker")
            if not isinstance(book, dict) or not series:
                continue
            n_rows += 1
            ct = r.get("close_time")
            ts = r.get("retrieved_utc")
            try:
                h = (datetime.strptime(ct[:19], "%Y-%m-%dT%H:%M:%S") - datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S")).total_seconds() / 3600.0
            except (TypeError, ValueError):
                h = None
            for side in ("yes", "no"):
                d = ladder_depth(book, side)
                if d is None:
                    continue
                a = agg.setdefault(f"{series}|{bucket(h)}", {"series": series, "hours_to_close_bucket": bucket(h),
                                                               **{f"within_{k}": [] for k in TICKS}})
                for k in TICKS:
                    a[f"within_{k}"].append(d[f"within_{k}"])
    rows = [{"series": a["series"], "hours_to_close_bucket": a["hours_to_close_bucket"],
             **{f"within_{k}": dist(a[f"within_{k}"]) for k in TICKS}} for _, a in sorted(agg.items())]
    return {"rows": rows, "n_ladder_rows": n_rows, "files": len(files),
            "note": "hours_to_close, NOT to start: the archive stores close_time only. Series: MLB and NFL; no NBA / NHL ladder is captured."}


# ---- W137.6: net per FILLED contract by arm x sport (and cell), from the complete fill join ---------------------------------
def game_key(ticker: str) -> str:
    """Game id from a Kalshi ticker: KXNBASPREAD-26NOV28LALDEN-LAL5 -> 26NOV28LALDEN (the middle segment, shared by every
    market on the game across series). A ticker with no middle segment is its own cluster."""
    parts = str(ticker or "").split("-")
    return parts[1] if len(parts) >= 3 else str(ticker or "?")


def judged_n(sport: str, family: str) -> Optional[int]:
    """Pre-registered first-look n (calibration_engine PREREG) in games / player-games; None when the sport has none."""
    from prediction_market_bot.pregame_shadow.calibration_engine import policy_for
    pol = policy_for("NBA_PTS" if (family == "prop" and sport == "NBA") else sport)
    return pol.looks[0] if getattr(pol, "looks", None) else None


def weighted_cluster_mean(y: List[float], w: List[float], g: List[str], z: float = 1.645) -> dict:
    """Contract-weighted mean net with a game-clustered (CR1) interval, ratio estimator: m = sum(w y)/sum(w),
    se^2 = G/(G-1) * sum_g (sum_{i in g} w_i (y_i - m))^2 / (sum w)^2. 90% normal interval. Few games undercover: n_games is reported."""
    W = sum(w)
    if not y or W <= 0:
        return {"net": None, "lo": None, "hi": None, "n_fills": len(y), "n_games": len(set(g)), "contracts": round(W, 2)}
    m = sum(a * b for a, b in zip(y, w)) / W
    sums: Dict[str, float] = defaultdict(float)
    for yi, wi, gi in zip(y, w, g):
        sums[gi] += wi * (yi - m)
    G = len(sums)
    out = {"net": round(m, 4), "n_fills": len(y), "n_games": G, "contracts": round(W, 2)}
    if G < 2:
        return {**out, "lo": None, "hi": None, "why_no_interval": "fewer than 2 games"}
    se = (G / (G - 1.0) * sum(v * v for v in sums.values())) ** 0.5 / W
    return {**out, "lo": round(m - z * se, 4), "hi": round(m + z * se, 4)}


def fm_family(series: Optional[str]) -> str:
    from prediction_market_bot.c5_execution.placement.fill_model import family_of
    return family_of(series)


def _block(recs: List[dict]) -> dict:
    """One group: fill rate over orders whose fill status is known, and the settled net per filled contract."""
    from prediction_market_bot.c5_execution.placement.fill_model import net_per_filled
    known = [r for r in recs if r.get("filled") is not None]
    filled = [r for r in known if r["filled"]]
    y, w, g = [], [], []
    for r in filled:
        v = net_per_filled(r)
        if v is not None and (r.get("contracts") or 0) > 0:
            y.append(v); w.append(float(r["contracts"])); g.append(game_key(r.get("ticker")))
    nt = weighted_cluster_mean(y, w, g)
    lo, hi = nt.get("lo"), nt.get("hi")
    return {"placed": len(recs), "fill_status_known": len(known), "filled": len(filled),
            "fill_rate": round(len(filled) / len(known), 4) if known else None,
            **nt, "spans_zero": bool(lo is not None and hi is not None and lo < 0 < hi)}


def fills_table(recs: List[dict], order_meta: Optional[Dict[str, dict]] = None) -> dict:
    """E2 per filled contract after the fee actually charged, by arm x sport and by cell (sport|market_type|band|arm), from the
    fill join's per-order records. order_meta maps order_id -> {market_type, band} (from orders.jsonl). A cell is judged only when
    its settled games reach the pre-registered first-look n; otherwise 'not judged' with n shown."""
    order_meta = order_meta or {}
    by_as: Dict[str, List[dict]] = defaultdict(list)
    by_cell: Dict[str, List[dict]] = defaultdict(list)
    for r in recs:
        sport, arm = r.get("sport") or "?", r.get("arm") or "?"
        if r.get("placement") == TAKER:  # W152.4: the earned-leaf taker is its own row, never pooled into its arm's resting E2
            arm = "%s [%s]" % (arm, TAKER)
        by_as[f"{arm}|{sport}"].append(r)
        m = order_meta.get(str(r.get("order_id")), {})
        by_cell[f"{sport}|{m.get('market_type')}|{m.get('band')}|{arm}"].append(r)
    arm_sport = {k: _block(v) for k, v in sorted(by_as.items())}
    cells = {}
    for k, v in sorted(by_cell.items()):
        b = _block(v)
        need = judged_n(k.split("|")[0], fm_family(v[0].get("series")))
        b["judged_n_required_games"] = need
        b["judged"] = bool(need is not None and b["n_games"] >= need)
        cells[k] = b
    # 60 KB bridge cap: a cell with no filled settled contract carries only its placed count (n_fills 0, not judged)
    no_fill = {k: c["placed"] for k, c in cells.items() if not c["n_fills"]}
    cells = {k: c for k, c in cells.items() if c["n_fills"]}
    return {"arm_sport": arm_sport, "cells": cells, "cells_no_fills_placed": no_fill, "cells_judged": sum(1 for c in cells.values() if c["judged"]),
            "cells_total": len(cells) + len(no_fill), "net_definition": "won - fill price - fee charged, per FILLED contract, contract-weighted; "
            "interval = 90% game-clustered (CR1 ratio estimator); games = ticker middle segment"}


def fills_section(rows: List[dict], log: Path, client=None) -> dict:
    """Run the fill join (read-only demo GETs, same pulls as fill_join_read) keeping its records, then tabulate. A failure is a
    reported {"error": ...}; the depth / orders tables are unaffected."""
    try:
        from prediction_market_bot.c5_execution.placement import fill_join as fj
        if client is None:
            sys.path.insert(0, str(REPO / "scripts"))
            import arm_orders_read as aor
            client, why = aor.demo_client()
            if client is None:
                return {"error": why}
        orders, _meta = fj.load_placed(log)
        res = fj.run(orders, client._get)
        meta_by_oid = {str(r["order_id"]): {"market_type": r.get("market_type"), "band": r.get("band")}
                       for r in rows if r.get("event") == "arm_order" and r.get("order_id")}
        out = fills_table(res.get("records", []), meta_by_oid)
        out["read_utc"] = res.get("read_utc")
        return out
    except Exception as e:  # noqa: BLE001 - a read tool reports, never raises into the bridge
        return {"error": f"{type(e).__name__}: {e}"}


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--orders", default=str(REPO / "logs" / "arm_orders" / "orders.jsonl"))
    ap.add_argument("--depth-glob", default=str(REPO / "exp_output" / "DEPTH_ARCHIVE" / "depth_*.jsonl"))
    ap.add_argument("--no-fills", action="store_true", help="skip the fill join (no demo GETs)")
    a = ap.parse_args(argv)
    order_files = glob_files(a.orders) or glob_files(a.orders + ".gz")
    rows = [r for f in order_files for r in iter_jsonl(f)]
    out = {"as_of_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "epoch": EPOCH,
           "orders_files": len(order_files), "order_rows": len(rows),
           "orders": orders_table(rows),
           "ladder": ladder_table(glob_files(a.depth_glob)),
           "fills": {"skipped": True} if a.no_fills else fills_section(rows, Path(a.orders)),
           "limits": ["ORDERS log the touch size only; ticks 1 / 2 / 3 are measured from the ladder archive (MLB, NFL)",
                      "own_touch = queue ahead of a resting order; cross_touch = size a taker meets at the opposite touch"]}
    print(json.dumps(out, separators=(",", ":"), sort_keys=True))  # compact: box results cap at 60 KB
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
