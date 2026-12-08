#!/usr/bin/env python3
"""W141.5: what would placement change? Per sport x arm x hours-to-start, from the demo arm orders already placed. READ-ONLY.

Writes nothing, switches nothing, no verdict (H-EXEC-4 and H-EXEC-5 are judged by their own frozen files). It answers three questions
for the operator's Look-2 brief (12_EXPLORATORY/placement_decision/BRIEF.md):

  1. Distance. For unfilled orders, how far did they rest from the price that traded? (public trades in the order's 60 s life; a sample
     per sport x arm, because the trade endpoint is one call per order.)
  2. Cost. What would crossing to the far touch, or paying 1-2 ticks more, have cost? Settled counterfactual per contract after the
     exact Kalshi fee (taker at the far touch, maker inside), and the markout against the last archive quote before the start.
  3. The pre-registered rule. H-EXEC-5's cross rule (placement_branch.branch: edge arm FADE / MODEL_FADE, model own-side p - far touch
     - taker fee >= 0) re-applied to EVERY placed order from the shadow row the order came from, because the branch field was only
     logged from 2026-12-01. Checked against the logged field wherever both exist (agreement is reported).

Counterfactuals are NOT fills that happened. A crossed order is assumed to fill at the far touch only if the far-touch size logged at
submit covers the contracts asked for; orders failing that are counted and left out, never imputed. Improving by k ticks has no
certain fill: its fill chance comes from the sampled prints (a print at or below the new limit inside the 60 s life).
Output is bounded for the box-task bridge (60 KB): JSON by default, --text for a table.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
if not (REPO / "src").is_dir():  # run from stdin (`python - < this_file`) on the box: __file__ is "<stdin>", the repo is the cwd
    REPO = Path.cwd()
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.c5_execution.placement import archive_book as ab  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.c5_execution.placement.fill_model import family_of  # noqa: E402
from prediction_market_bot.decision_trees import placement_branch as pb  # noqa: E402
from prediction_market_bot.quant import money  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
POLICY = REPO / "logs" / "demo_fill_policy.jsonl"
SHADOW = REPO / "exp_output" / "PREGAME_SHADOW"
ARCHIVE = REPO / "exp_output" / "PRICE_ARCHIVE"
FORWARD_START = datetime(2026, 11, 20, 20, 0, tzinfo=timezone.utc)  # H-EXEC-4's forward population starts here (LOOK_1.md)
Z90 = 1.645   # two-sided 90% interval, game-clustered, like W125.1
TICK = 0.01
CLOSE_MAX_AGE = timedelta(minutes=45)  # the archive samples about every 20 min; a quote up to ~2 cycles before the start is the nearest


# ---------------------------------------------------------------- pure helpers

def hours_bucket(h) -> str:
    try:
        h = float(h)
    except (TypeError, ValueError):
        return "unk"
    return "0-2h" if h < 2 else "2-6h" if h < 6 else "6-24h" if h < 24 else "24h+"


def game_of(event_ticker: Optional[str]) -> str:
    """The date-coded game key shared by every series on one game: KXNBASPREAD-26DEC04PHIATL -> 26DEC04PHIATL."""
    e = str(event_ticker or "")
    return e.split("-", 1)[1] if "-" in e else e


def clustered(vals: List[float], games: List[str]) -> dict:
    """Mean per contract with a game-clustered 90% interval (each order weighted equally). Interval None below 2 games."""
    n = len(vals)
    if n == 0:
        return {"n": 0, "games": 0, "mean": None, "lo": None, "hi": None}
    m = sum(vals) / n
    by: Dict[str, float] = defaultdict(float)
    for v, g in zip(vals, games):
        by[g] += v - m
    G = len(by)
    out = {"n": n, "games": G, "mean": round(m, 4), "lo": None, "hi": None}
    if G >= 2:
        se = math.sqrt(sum(s * s for s in by.values()) / (n * n) * G / (G - 1))
        out["lo"], out["hi"] = round(m - Z90 * se, 4), round(m + Z90 * se, 4)
    return out


def own_prints(trades: List[dict], side: str, t0: float, t1: float) -> List[int]:
    """Own-side trade prices in cents for public trades in [t0, t1] (same field choice as fill_cause.trade_through)."""
    out: List[int] = []
    for t in trades or []:
        ts = parse_ts(t.get("created_time"))
        if ts is None or not (t0 <= ts.timestamp() <= t1):
            continue
        key, key2 = ("yes_price_dollars", "yes_price") if side == "yes" else ("no_price_dollars", "no_price")
        p = t.get(key)
        cents = float(p) * 100 if p is not None else (float(t[key2]) if t.get(key2) is not None else None)
        if cents is not None:
            out.append(int(round(cents)))
    return out


def cf_nets(won: bool, limit: float, bid: float, ask: float, series: str, ks: Tuple[int, ...] = (1, 2)) -> dict:
    """Counterfactual net per contract after the exact fee, if the order had been placed at the far touch (taker) or k ticks inside
    the touch (maker, only while still strictly below the ask). Keys: cross, k1, k2; None when the price does not exist."""
    w = 1.0 if won else 0.0
    out: Dict[str, Optional[float]] = {}
    pa = min(max(ask, 0.01), 0.99)
    out["cross"] = round(w - ask - money.fee_rate(series, pa, "taker"), 5)
    for k in ks:
        p = round(limit + k * TICK, 4)
        out[f"k{k}"] = round(w - p - money.fee_rate(series, min(max(p, 0.01), 0.99), "maker"), 5) if p < ask - 1e-9 else None
    return out


# ---------------------------------------------------------------- loading

def load_extra(path, wanted: set) -> Dict[str, dict]:
    """order_id -> the keys the slim loader drops (row_id, event_ticker, start_time_utc, far-touch size)."""
    out: Dict[str, dict] = {}
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            if '"arm_order"' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            oid = str(r.get("order_id"))
            if r.get("event") == "arm_order" and r.get("ok") and oid in wanted:
                b = r.get("book_at_submit") or {}
                out[oid] = {"row_id": r.get("row_id"), "event_ticker": r.get("event_ticker"), "start": r.get("start_time_utc"),
                            "yes_ask_size": b.get("yes_ask_size"), "yes_bid_size": b.get("yes_bid_size"), "series_ticker": r.get("ticker")}
    return out


def shadow_inputs(shadow_dir, row_ids: set) -> Dict[str, dict]:
    """row_id (run_id|market_ticker) -> {p_yes, yes_bid, yes_ask, hours, sport, logged_branch} from the shadow row the order came from."""
    runs = {r.split("|", 1)[0] for r in row_ids}
    out: Dict[str, dict] = {}
    for f in sorted(glob.glob(str(Path(shadow_dir) / "*.jsonl*"))):
        if f.endswith(".lock"):
            continue
        with io_jsonl.open_jsonl(f) as fh:
            for line in fh:
                i = line.find('"run_id": "')
                if i < 0 or line[i + 11:i + 27].split('"')[0] not in runs:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                k = f"{r.get('run_id')}|{r.get('market_ticker')}"
                if k in row_ids:
                    out[k] = {"p_yes": r.get("p_yes"), "yes_bid": r.get("yes_bid"), "yes_ask": r.get("yes_ask"),
                              "hours": r.get("horizon_hours_to_start"), "sport": r.get("sport"),
                              "logged": (r.get("router") or {}).get("placement_branch")}
    return out


# ---------------------------------------------------------------- build one analysis row per resolved order

def build_rows(recs: List[dict], orders: List[dict], extra: Dict[str, dict], shadow: Dict[str, dict], since: datetime) -> Tuple[List[dict], dict]:
    by_o = {str(o["order_id"]): o for o in orders}
    rows: List[dict] = []
    drop = defaultdict(int)
    agree = {"both": 0, "same": 0}
    for r in recs:
        if r.get("placement") == "earned_leaf_taker":  # W152.4 (GG-2064): a crossed taker order is not a resting order; reported by fill_join_read
            drop["earned_leaf_taker"] += 1
            continue
        if r.get("unresolved") or r.get("filled") is None:
            drop["unresolved"] += 1
            continue
        o = by_o.get(str(r["order_id"]))
        t = parse_ts(r.get("ts"))
        if o is None or t is None or t < since:
            drop["before_window" if t is not None and t < since else "no_order"] += 1
            continue
        tch = fc.touch_of(o)
        if tch is None:
            drop["no_book_at_submit"] += 1
            continue
        x = extra.get(str(o["order_id"]), {})
        series = str(r.get("series") or "")
        side = str(o.get("side"))
        sh = shadow.get(str(x.get("row_id")))
        br = None
        if sh and sh.get("yes_bid") is not None:
            br = pb.branch(str(r.get("sport") or ""), series, str(r.get("arm")), side, sh["yes_bid"], sh["yes_ask"], sh["p_yes"], sh["hours"])
            if sh.get("logged") and br:
                agree["both"] += 1
                agree["same"] += 1 if sh["logged"].get("option") == br.get("option") else 0
        won = r.get("won")
        row = {
            "oid": str(o["order_id"]), "arm": str(r.get("arm")), "sport": str(r.get("sport") or "").upper(),
            "family": family_of(series), "side": side, "hb": hours_bucket(o.get("hours_to_start")), "game": game_of(x.get("event_ticker")),
            "t": t, "series": series, "ticker": str(o.get("ticker")), "filled": bool(r["filled"]), "won": won,
            "limit": float(o["entry_price"]), "bid": tch["bid"], "ask": tch["ask"], "offset": tch["offset_ticks"],
            "spread_t": round(tch["spread"] / TICK), "queue": tch["queue"], "ordered": o.get("ordered"),
            "fill_price": r.get("fill_price"), "fee": r.get("fee_per_contract"), "contracts": r.get("contracts") or 0.0,
            "start": parse_ts(x.get("start")), "branch": (br or {}).get("option"), "cross_net_model": (br or {}).get("cross_net"),
            "edge_vs_mid": (br or {}).get("edge_vs_mid"),
        }
        # Own-side far-touch size: a YES buyer lifts the YES ask; a NO buyer lifts the NO ask = the YES bid (size yes_bid_size).
        row["ask_size"] = x.get("yes_ask_size") if side == "yes" else x.get("yes_bid_size")
        if won is not None:
            row["cf"] = cf_nets(bool(won), row["limit"], row["bid"], row["ask"], series)
            if row["filled"] and row["fill_price"] is not None and row["fee"] is not None:
                row["net_today"] = round((1.0 if won else 0.0) - row["fill_price"] - row["fee"], 5)
        row["crossable"] = (row["ask_size"] is not None and row["ordered"] is not None and float(row["ask_size"]) >= float(row["ordered"]))
        rows.append(row)
    meta = {"dropped": dict(drop), "branch_reconstructed": sum(1 for x in rows if x["branch"]),
            "branch_logged_vs_reconstructed": {"orders_with_both": agree["both"], "same_option": agree["same"]}}
    return rows, meta


def add_close(rows: List[dict], archive_dir) -> dict:
    """Own-side close mid = the last two-sided archive quote at or before the start (<= 45 min old); markouts vs it."""
    need = [r for r in rows if r["start"] is not None]
    days = set()
    for r in need:
        days.update({r["start"].strftime("%Y-%m-%d"), (r["start"] - timedelta(days=1)).strftime("%Y-%m-%d")})
    ticks = ab.load_ticks(Path(archive_dir), {r["ticker"] for r in need}, days)
    got = 0
    for r in need:
        b = ab.book_from_ticks(ticks, r["ticker"], r["start"], CLOSE_MAX_AGE)
        if b:
            mid = (b["yes_bid"] + b["yes_ask"]) / 2.0
            r["close_mid"] = mid if r["side"] == "yes" else 1.0 - mid
            got += 1
    return {"rows_with_start": len(need), "rows_with_close_quote": got}


# ---------------------------------------------------------------- distance to the price that traded (sampled)

def sample_prints(rows: List[dict], get: Callable, cancels: Dict[str, datetime], per_cell: int, sleep: float = 0.05) -> Tuple[dict, dict]:
    """Per (sport, arm): sampled unfilled orders resting at/inside the touch -> nearest own-side print inside the life, in ticks above
    the limit (negative = a print through the limit that did not fill us: anomaly). Evenly spaced, deterministic."""
    cells: Dict[Tuple[str, str], List[dict]] = defaultdict(list)
    for r in rows:
        if not r["filled"] and r["offset"] <= 0:
            cells[(r["sport"], r["arm"])].append(r)
    stats = {"trade_calls": 0, "trade_failed": 0}
    out = {}
    for key, items in sorted(cells.items()):
        items.sort(key=lambda r: r["t"])
        step = max(1, len(items) // per_cell)
        dist: List[Optional[int]] = []
        hit = {1: [0, 0], 2: [0, 0]}  # k -> [eligible (room below the ask), with a print at or below limit + k]
        for r in items[::step][:per_cell]:
            t0 = r["t"].timestamp()
            end = cancels.get(r["oid"])
            t1 = end.timestamp() if end else t0 + fc.LIFE_S
            tr = fc.fetch_trades(get, r["ticker"], t0, t1, stats)
            time.sleep(sleep)
            if tr is None:
                continue
            ps = own_prints(tr, r["side"], t0, t1)
            lim = int(round(r["limit"] * 100))
            dist.append(min(ps) - lim if ps else None)
            for k in (1, 2):
                if round(r["limit"] * 100) + k < round(r["ask"] * 100):
                    hit[k][0] += 1
                    hit[k][1] += 1 if ps and min(ps) <= lim + k else 0
        n = len(dist)
        have = sorted(d for d in dist if d is not None)
        out[f"{key[0]}|{key[1]}"] = {
            "unfilled_at_or_inside_touch": len(items), "sampled": n, "no_print_in_life": sum(1 for d in dist if d is None),
            "print_through_limit": sum(1 for d in have if d <= 0),
            "within_1_tick": sum(1 for d in have if d <= 1), "within_2_ticks": sum(1 for d in have if d <= 2),
            "within_3_ticks": sum(1 for d in have if d <= 3),
            "median_ticks_when_print": have[len(have) // 2] if have else None,
            "p_fill_k1": {"eligible": hit[1][0], "with_print": hit[1][1]}, "p_fill_k2": {"eligible": hit[2][0], "with_print": hit[2][1]}}
    return out, stats


# ---------------------------------------------------------------- tables

def _cell(rows: List[dict], weeks: float) -> dict:
    """One table cell. 'rule' = H-EXEC-5: orders whose reconstructed branch is cross AND whose far touch covers the contracts asked."""
    res = [r for r in rows if r.get("won") is not None]
    fills = [r for r in rows if r["filled"]]
    sfill = [r for r in fills if "net_today" in r]
    unf = [r for r in res if not r["filled"] and r.get("cf")]
    unf_x = [r for r in unf if r["crossable"]]
    flag = [r for r in rows if r["branch"] == "cross"]
    flag_ok = [r for r in flag if r["crossable"] and r.get("cf")]
    flag_unf = [r for r in flag_ok if not r["filled"]]
    flag_fil = [r for r in flag_ok if r["filled"] and "net_today" in r]
    g = lambda xs: [x["game"] for x in xs]
    games_today = {r["game"] for r in fills}
    games_rule = games_today | {r["game"] for r in flag_unf}
    out = {
        "placed": len(rows), "settled": len(res), "filled": len(fills),
        "fill_rate": round(len(fills) / len(rows), 4) if rows else None,
        "today_net_per_fill": clustered([r["net_today"] for r in sfill], g(sfill)),
        "fills_wk": round(len(fills) / weeks, 2), "games_wk": round(len(games_today) / weeks, 2),
        "cross_all_unfilled": clustered([r["cf"]["cross"] for r in unf_x], g(unf_x)),
        "cross_all_unfilled_not_crossable": len(unf) - len(unf_x),
        "k1_if_filled": clustered([r["cf"]["k1"] for r in unf if r["cf"]["k1"] is not None], [r["game"] for r in unf if r["cf"]["k1"] is not None]),
        "k2_if_filled": clustered([r["cf"]["k2"] for r in unf if r["cf"]["k2"] is not None], [r["game"] for r in unf if r["cf"]["k2"] is not None]),
        "rule_cross_flagged": len(flag), "rule_flagged_crossable": len(flag_ok),
        "rule_flagged_unfilled_today": len(flag_unf),
        "rule_incremental_net_per_fill": clustered([r["cf"]["cross"] for r in flag_unf], g(flag_unf)),
        "rule_flagged_filled_today_cost_per_order": clustered([r["cf"]["cross"] - r["net_today"] for r in flag_fil], g(flag_fil)),
        "rule_fills_wk": round((len(fills) + len(flag_unf)) / weeks, 2), "rule_games_wk": round(len(games_rule) / weeks, 2),
    }
    cl = [r for r in rows if "close_mid" in r]
    cx = [r for r in cl if not r["filled"] and r["crossable"]]
    out["close_markout"] = {"fills_at_touch": clustered([r["close_mid"] - r["fill_price"] for r in cl if r["filled"] and r["fill_price"] is not None],
                                                         [r["game"] for r in cl if r["filled"] and r["fill_price"] is not None]),
                            "cross_if_unfilled": clustered([r["close_mid"] - r["ask"] for r in cx], g(cx))}
    return out


def tables(rows: List[dict], weeks: float, min_orders: int = 15) -> dict:
    groups: Dict[Tuple, List[dict]] = defaultdict(list)
    for r in rows:
        groups[("cell", r["sport"], r["arm"], r["hb"])].append(r)
        groups[("arm", r["sport"], r["arm"], "all")].append(r)
        groups[("sport", r["sport"], "all", "all")].append(r)
        groups[("all", "all", "all", "all")].append(r)
        if r["arm"] in ("FADE", "MODEL_FADE"):
            groups[("edge_arms", r["sport"], "FADE+MODEL_FADE", "all")].append(r)
    out: Dict[str, dict] = {}
    small = 0
    for k, v in sorted(groups.items()):
        if k[0] == "cell" and len(v) < min_orders:
            small += 1
            continue
        out["|".join(k)] = _cell(v, weeks)
    out["_cells_below_min_orders_dropped"] = small
    return out


def compute(since: datetime = FORWARD_START, per_cell: int = 60, client=None, orders_path=ORDERS, policy=POLICY, shadow=SHADOW,
            archive=ARCHIVE, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    if client is None:
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            return {"error": why}
    get = client._get
    orders, meta = fc.load_orders(orders_path)
    j = fj.run(orders, get, now)
    recs = j.pop("records")
    extra = load_extra(orders_path, {str(o["order_id"]) for o in orders})
    sh = shadow_inputs(shadow, {str(e["row_id"]) for e in extra.values() if e.get("row_id")})
    rows, bmeta = build_rows(recs, orders, extra, sh, since)
    close = add_close(rows, archive)
    cancels = fc.cancel_times(policy)
    prints, tstats = sample_prints(rows, get, cancels, per_cell)
    last = max((r["t"] for r in rows), default=now)
    weeks = max((last - since).total_seconds() / 604800.0, 1e-9)
    return {"read_utc": j["read_utc"], "window_since": since.isoformat(), "window_last_order": last.isoformat(), "weeks": round(weeks, 3),
            "horizon": j["horizon"], "orders": meta, "rows_analysed": len(rows), **bmeta, "close_quote": close,
            "trade_stats": tstats, "distance_to_trade": prints, "tables": tables(rows, weeks)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=FORWARD_START.isoformat(), help="ISO time; default = H-EXEC-4 forward start")
    ap.add_argument("--per-cell", type=int, default=60, help="unfilled orders per sport x arm checked against public trades")
    a = ap.parse_args(argv)
    res = compute(parse_ts(a.since), a.per_cell)
    s = json.dumps(res, default=str, separators=(",", ":"))
    print(s if len(s) <= 58000 else json.dumps({"error": "output over the 58 KB bridge cap", "bytes": len(s)}))
    return 0 if not res.get("error") else 1


if __name__ == "__main__":
    sys.exit(main())
