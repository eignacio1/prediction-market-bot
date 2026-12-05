#!/usr/bin/env python3
"""READ-ONLY (W146.1 / B-185, B-186 / PROOF + EXECUTION): the first earned leaf's decay watch, closing-line value and capacity.

Leaf L|NFL|NFL_SPREAD|T3|4|down (LEAF-MAP-FWD first look 2026-12-05T08:50Z, BH-rejected, RIDE +0.0750 [+0.0448, +0.1041], 39 games).
Pre-registration: 12_EXPLORATORY/earned_leaf/PREREG_DECAY_WATCH_W146_1.md. Writes nothing; stdout is one compact JSON object (< 60 KB).

Streams exp_output/PREGAME_SHADOW/settled/NFL*.jsonl one line at a time and keeps only the NFL spread rows that started at or after the
LEAF-MAP-FWD freeze, each cut to the fields it reads (no whole-ledger load, no other sport). It never re-scores the frozen look: the
baseline is reconciled against the recorded numbers and reported, whatever it says. Reports its own peak RSS (resource.getrusage).
Python 3.9-safe (the box).
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import earned_leaf as el  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
LOOKS = REPO / "12_EXPLORATORY" / "retro_route" / "LEAF_MAP_FORWARD_LOOKS.json"
RSS_BOUND_MB = 60.0


def _files(directory: Path):
    pats = ("NFL*.jsonl", "*.jsonl")   # sport-prefixed ledgers first; every ledger only if that finds none
    for pat in pats:
        names = {str(p) for p in io_jsonl.ledger_files(directory, pat)} | set(io_jsonl.jsonl_files(directory, pat))
        if names:
            return sorted(names)
    return []


FIELDS = lmf.REQUIRED + ("book_yes_bid_size", "book_yes_ask_size")
I_TICKER, I_RUN, I_EVENT, I_MID, I_BID, I_ASK, I_Y, I_TS, I_START, I_BAND, I_BSZ, I_ASZ = range(12)


def stream_rows(settled: Path, stats: dict):
    """NFL spread rows at or after the freeze as compact tuples (a dict per row costs ~1.6 KB; this ~0.3 KB), strings interned.
    Counts what it drops."""
    intern = sys.intern
    for f in _files(settled):
        for r in io_jsonl.iter_ledger_rows(f):
            stats["lines"] = stats.get("lines", 0) + 1
            if not isinstance(r, dict) or r.get("sport") != el.SPORT or r.get("market_type") != el.MARKET_TYPE:
                continue
            if not lmf.is_forward(r):
                stats["before_freeze"] = stats.get("before_freeze", 0) + 1
                continue
            if any(r.get(k) is None for k in lmf.REQUIRED):
                stats["missing_field"] = stats.get("missing_field", 0) + 1
                continue
            yield (intern(str(r["market_ticker"])), intern(str(r["run_id"])), intern(str(r["event_ticker"])), float(r["mid"]),
                   float(r["yes_bid"]), float(r["yes_ask"]), float(r["y"]), intern(str(r["ts_utc"])), intern(str(r["start_time_utc"])),
                   intern(str(r["band"])), r.get("book_yes_bid_size"), r.get("book_yes_ask_size"))


def as_row(t: tuple, move) -> dict:
    return {"sport": el.SPORT, "market_type": el.MARKET_TYPE, "band": t[I_BAND], "market_ticker": t[I_TICKER], "run_id": t[I_RUN],
            "event_ticker": t[I_EVENT], "mid": t[I_MID], "yes_bid": t[I_BID], "yes_ask": t[I_ASK], "y": t[I_Y], "ts_utc": t[I_TS],
            "start_time_utc": t[I_START], "move": move, "book_yes_bid_size": t[I_BSZ], "book_yes_ask_size": t[I_ASZ]}


def build(tuples, stats: dict) -> tuple:
    """-> (leaf rows, closing map, deduped row count). Equivalent to retro_route.dedupe + add_moves + earned_leaf.leaf_rows on the
    same rows (a test pins that): one row per (ticker, run_id) from an uncrossed two-sided quote, first seen wins; move = mid minus the
    ticker's previous row's mid in ts order. Grouped by ticker so only one ticker's rows are ever turned into dicts at a time."""
    by_ticker: dict = {}
    for t in tuples:
        if 0.0 < t[I_BID] < t[I_ASK] < 1.0:                         # retro_route.dedupe: two-sided, uncrossed quote only
            by_ticker.setdefault(t[I_TICKER], {}).setdefault(t[I_RUN], t)
    leaf, closing, n = [], {}, 0
    for tk in list(by_ticker):
        rows = sorted(by_ticker.pop(tk).values(), key=lambda t: t[I_TS])
        n += len(rows)
        closing[tk] = (rows[-1][I_TS], rows[-1][I_MID])
        prev = None
        for t in rows:
            d = as_row(t, None if prev is None else t[I_MID] - prev)
            prev = t[I_MID]
            if lmf.leaf_id(d) == el.LEAF:
                leaf.append(d)
    return leaf, closing, n


def peak_rss_mb() -> float:
    """This process's own peak resident set. Linux: VmHWM from /proc/self/status (per process image). getrusage's ru_maxrss is NOT used
    there: Linux carries it across fork and exec, so a child started by a large parent (a test runner, a shell holding a big job) reports
    the parent's peak (CI read 1155 MB for a ~30 MB script). macOS (no /proc): ru_maxrss, which is bytes there."""
    try:
        with open("/proc/self/status", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / 1024.0, 1)
    except (OSError, ValueError, IndexError):
        pass
    v = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(v / (1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0), 1)


def run(settled: Path, looks_path: Path, map_path: Path, now: datetime) -> dict:
    sha = lmf.verify_map(str(map_path))
    with open(looks_path, "r", encoding="utf-8") as fh:
        look = json.load(fh)["looks"][el.TEST_ID]  # ledger-read-ok: the looks file, at most 116 small entries
    stats: dict = {}
    leaf, closing, n_rows = build(stream_rows(settled, stats), stats)
    base, post = el.split_baseline(leaf)
    clv_items, clv_none = el.clv_rows(closing, leaf)
    base_games = {rr.game_id(r) for r in base}
    clv_base = [i for i in clv_items if i["game"] in base_games]
    clv_post = [i for i in clv_items if i["game"] not in base_games]
    post_games = {rr.game_id(r) for r in post}
    out = {
        "as_of_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "leaf": el.TEST_ID, "arm": el.ARM, "map_sha256": sha[:12] + " (matches frozen)",
        "look": {k: look.get(k) for k in ("mean", "lo90", "hi90", "p_gt0", "games", "games_with_position", "rows", "bh", "scored_at")},
        "population": {"nfl_spread_rows_after_freeze_deduped": n_rows, "leaf_rows_with_position": len(leaf), "stream": stats,
                       "baseline_games": len(base_games), "post_cut_games": len(post_games), "post_cut_rows": len(post),
                       "look_cut_utc": el.LOOK_CUT.strftime("%Y-%m-%dT%H:%MZ"), "freeze_utc": lmf.FREEZE.strftime("%Y-%m-%dT%H:%MZ")},
        "baseline_check": el.baseline_check(base, look),
        "watches": {n: el.watch(post, base, look, n) for n in el.WATCHES},
        "side_mix": {"base_NO": sum(1 for r in base if el.ride_side(r) == "NO"), "base_YES": sum(1 for r in base if el.ride_side(r) == "YES"),
                     "post_NO": sum(1 for r in post if el.ride_side(r) == "NO"), "post_YES": sum(1 for r in post if el.ride_side(r) == "YES")},
        "post_cut_net": _net(post),
        "clv": {"definition": "closing side mid (the ticker's last shadow row) minus the taker price paid (clv_ask) or the side's mid at entry (clv_mid); "
                              "descriptive, never an alarm; rows that are their ticker's last row score nothing",
                "baseline": {"ask": el.clv_summary(clv_base, "clv_ask"), "mid": el.clv_summary(clv_base, "clv_mid")},
                "post_cut": {"ask": el.clv_summary(clv_post, "clv_ask"), "mid": el.clv_summary(clv_post, "clv_mid")},
                "leaf_rows_without_later_row": clv_none},
        "capacity": el.capacity(leaf, look, now),
    }
    out["peak_rss_mb"] = peak_rss_mb()
    out["peak_rss_within_bound"] = out["peak_rss_mb"] <= RSS_BOUND_MB
    out["peak_rss_bound_mb"] = RSS_BOUND_MB
    return out


def _net(rows: list) -> dict:
    by: dict = {}
    for r in rows:
        by.setdefault(rr.game_id(r), []).append(el.ride_net(r))
    if not by:
        return {"games": 0, "rows": 0}
    mean, lo, hi, p = rr.boot_ci(by, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA)
    return {"games": len(by), "rows": sum(len(v) for v in by.values()), "mean": round(mean, 4), "lo90": round(lo, 4), "hi90": round(hi, 4),
            "note": "descriptive, post-look games only; not a second look (the frozen look is never re-scored)"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--looks", default=str(LOOKS))
    ap.add_argument("--map", default=str(MAP))
    a = ap.parse_args(argv)
    out = run(Path(a.shadow) / "settled", Path(a.looks), Path(a.map), datetime.now(timezone.utc))
    print(json.dumps(out, separators=(",", ":"), sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
