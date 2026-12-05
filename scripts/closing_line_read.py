#!/usr/bin/env python3
"""READ-ONLY (W147.3 / GG-2058 / PROOF): an ARCHIVE closing line for the first earned leaf, beside the frozen one that cannot be measured.

Leaf L|NFL|NFL_SPREAD|T3|4|down (arm RIDE). The frozen PREREG's close (the ticker's last SHADOW row) scores nothing: every leaf row is its
ticker's last row. This reads the leaf's rows exactly as scripts/earned_leaf_read.py does, then streams exp_output/PRICE_ARCHIVE
(prices_YYYY-MM-DD.jsonl, plain or .gz, a .gz day read as a stream and never decompressed to disk) keeping ONE (ts, mid) per leaf ticker:
the last archive mid strictly after the row and strictly before kickoff. Coverage is reported first; below 50% of rows no CLV is reported.
Writes nothing; stdout is one compact JSON object. Reports its own peak RSS against a 60 MB bound. Python 3.9-safe (the box).
Spec: quant/closing_line.py docstring. The frozen PREREG is not edited; an amendment is the operator's call.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import closing_line as cl  # noqa: E402
from prediction_market_bot.quant import earned_leaf as el  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
import earned_leaf_read as elr  # noqa: E402

RSS_BOUND_MB = 60.0


def stream_rows(settled: Path, stats: dict, horizons: dict):
    """earned_leaf_read.stream_rows, plus a side dict (ticker, ts_utc) -> horizon_hours_to_start for the kickoff cross-check."""
    intern = sys.intern
    for f in elr._files(settled):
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
            horizons[(str(r["market_ticker"]), str(r["ts_utc"]))] = r.get("horizon_hours_to_start")
            yield (intern(str(r["market_ticker"])), intern(str(r["run_id"])), intern(str(r["event_ticker"])), float(r["mid"]),
                   float(r["yes_bid"]), float(r["yes_ask"]), float(r["y"]), intern(str(r["ts_utc"])), intern(str(r["start_time_utc"])),
                   intern(str(r["band"])), r.get("book_yes_bid_size"), r.get("book_yes_ask_size"))


def kickoff_report(leaf: list) -> dict:
    d = [x for x in (cl.kickoff_agreement(r) for r in leaf) if x is not None]
    if not d:
        return {"rows_with_horizon": 0, "note": "no row carries horizon_hours_to_start; kickoff = start_time_utc"}
    bad = sum(1 for x in d if abs(x) > cl.KICKOFF_AGREE_MIN)
    return {"kickoff_used": "row start_time_utc", "cross_check": "start_time_utc minus (ts_utc + horizon_hours_to_start), minutes",
            "rows_with_horizon": len(d), "rows_differ_over_%dmin" % int(cl.KICKOFF_AGREE_MIN): bad,
            "min": round(min(d), 1), "median": el.pct(d, .5), "max": round(max(d), 1)}


def run(settled: Path, archive: Path, now: datetime) -> dict:
    stats: dict = {}
    horizons: dict = {}
    leaf, shadow_closing, n_rows = elr.build(stream_rows(settled, stats, horizons), stats)
    for r in leaf:
        r["horizon_hours_to_start"] = horizons.get((r["market_ticker"], r["ts_utc"]))
    starts: dict = {}
    conflicts = 0
    for r in leaf:
        if starts.setdefault(r["market_ticker"], r["start_time_utc"]) != r["start_time_utc"]:
            conflicts += 1
    out = {"as_of_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "leaf": el.TEST_ID, "arm": el.ARM,
           "population": {"leaf_rows": len(leaf), "tickers": len(starts), "ticker_start_conflicts": conflicts, "nfl_spread_rows_after_freeze_deduped": n_rows,
                          "stream": stats},
           "kickoff": kickoff_report(leaf)}
    if leaf:
        first_day = min(r["ts_utc"] for r in leaf)[:10]
        last_day = max(starts.values())[:10]
        paths, missing = cl.archive_days(archive, first_day, last_day)
        astats: dict = {}
        closes = cl.scan_closes(paths, starts, astats)
        out["archive"] = {"dir": str(archive), "span": [first_day, last_day], "days_read": len(paths), "days_missing": missing,
                          "stream": astats, "tickers_with_any_pre_kickoff_mid": len(closes)}
        out["clv_archive"] = cl.measure(leaf, closes)
    else:
        out["clv_archive"] = {"status": "no leaf rows"}
    out["clv_preregistered_beside"] = cl.preregistered_beside(leaf, shadow_closing)
    out["limits"] = ["the close is the last archive poll before kickoff (cadence ~20 min), not kickoff itself",
                     "the archive holds only OPEN markets: a market closed to trading before kickoff has no later row",
                     "descriptive only: CLV is never a verdict here (H-MEAS-1: 1 of 50 cells); the frozen PREREG's CLV stays 'not measurable'",
                     "paper rows at the taker touch, not fills (GG-527)"]
    out["peak_rss_mb"] = elr.peak_rss_mb()
    out["peak_rss_bound_mb"] = RSS_BOUND_MB
    out["peak_rss_within_bound"] = out["peak_rss_mb"] <= RSS_BOUND_MB
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--archive", default=os.environ.get("PM_PRICE_ARCHIVE_DIR", str(REPO / "exp_output" / "PRICE_ARCHIVE")))
    a = ap.parse_args(argv)
    out = run(Path(a.shadow) / "settled", Path(a.archive), datetime.now(timezone.utc))
    print(json.dumps(out, separators=(",", ":"), sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
