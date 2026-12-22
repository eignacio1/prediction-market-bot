#!/usr/bin/env python3
"""W170.1 box key `flb_confirm_read`: forward read of PREREG_H-FLB-TT-1.md (DRAFT). READ-ONLY: stdout only.

Quotes from the price archive (one day, one line at a time), start times and settled results from Kalshi's public API.
Between looks only the game count comes out.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for p in ("src", "12_EXPLORATORY", "12_EXPLORATORY/exec_backfill", "12_EXPLORATORY/market_calibration"):
    sys.path.insert(0, str(REPO / p))

import builder  # noqa: E402
import scorer_flb as sc  # noqa: E402
from prediction_market_bot.io_jsonl import iter_jsonl, jsonl_files  # noqa: E402
from prediction_market_bot.pregame_shadow.kalshi_results import classify  # noqa: E402

ARCHIVE = REPO / "exp_output" / "PRICE_ARCHIVE"


def fetch_markets() -> dict:
    """{ticker: (game, start, y)} for settled forward markets."""
    since = sc.FORWARD_START.strftime("%Y-%m-%dT%H:%M:%SZ")
    starts = {}
    for page in builder.pages("/milestones", {"minimum_start_date": since, "limit": 500}, "milestones"):
        for m in page:
            if m.get("type") == "football_game":
                for e in (m.get("related_event_tickers") or []) + (m.get("primary_event_tickers") or []):
                    if e.startswith("KXNFL"):
                        starts[builder.suffix(e)] = builder.ts(m["start_date"])
    params = {"series_ticker": sc.SERIES, "status": "settled", "limit": 1000, "min_close_ts": int(sc.FORWARD_START.timestamp())}
    out = {}
    for page in builder.pages("/markets", params, "markets"):
        for m in page:
            sfx = builder.suffix(m.get("event_ticker", ""))
            y = classify(m)
            if sfx in starts and y is not None:
                out[m["ticker"]] = ("NFL-" + sfx, starts[sfx], int(y))
    return out


def records(markets: dict, archive: Path) -> list:
    best: dict = {}  # ticker -> (run epoch, bid, ask)
    first_file = "prices_2026-12-22"
    for path in jsonl_files(str(archive), "prices_*.jsonl*"):
        if re.sub(r"\.jsonl.*$", "", Path(str(path)).name) < first_file:
            continue
        for r in iter_jsonl(path):
            m = markets.get(r.get("ticker"))
            if m is None or r.get("status") != "active":
                continue
            t = builder.ts(r["run_ts"])
            if not sc.WINDOW_S[0] <= m[1] - t <= sc.WINDOW_S[1]:
                continue
            try:
                bid, ask = float(r["yes_bid"]), float(r["yes_ask"])
            except (KeyError, TypeError, ValueError):
                continue
            if 0 < bid < ask < 1 and (r["ticker"] not in best or t > best[r["ticker"]][0]):
                best[r["ticker"]] = (t, bid, ask)
    recs = (sc.record(markets[tk][0], markets[tk][1], bid, ask, markets[tk][2]) for tk, (_, bid, ask) in best.items())
    return [x for x in recs if x]


def main() -> int:
    now = datetime.now(timezone.utc)
    markets = fetch_markets() if now >= sc.FORWARD_START else {}
    out = sc.report(records(markets, ARCHIVE))
    print(json.dumps({"test": "H-FLB-TT-1", "status": "DRAFT, not frozen", "forward_start": sc.FORWARD_START.isoformat(), **out}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
