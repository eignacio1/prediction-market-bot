"""Server read, writes nothing: today's newest game-line quotes through the lines part against the server's saved games, at now.
Per cell: rows asked, answered, why not, oldest game used; peak memory. No order, no ledger row, no result read."""
import json
import os
import resource
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402
from prediction_market_bot.io_jsonl import open_jsonl  # noqa: E402

MARKET = {"GAME": "moneyline", "SPREAD": "spread", "TOTAL": "game_total", "TEAMTOTAL": "team_total"}
SERIES = {f"KX{s}{k}": f"{s}_{('puck_line' if s == 'NHL' and k == 'SPREAD' else m)}".upper()
          for s in ("NBA", "NFL", "NHL") for k, m in MARKET.items() if not (s == "NHL" and k == "TEAMTOTAL")}


def newest_quotes(path):
    out = {}
    with open_jsonl(path) as fh:  # ledger-read-ok: streamed, one row per game-line ticker kept
        for line in fh:
            if '"KXN' not in line:
                continue
            r = json.loads(line)
            if r.get("series_ticker") in SERIES:
                out[r["ticker"]] = (float(r.get("yes_bid") or 0), float(r.get("yes_ask") or 0))
    return out


def main(archive=ROOT / "exp_output" / "PRICE_ARCHIVE"):
    now = datetime.now(timezone.utc)
    path = Path(archive) / f"prices_{now:%Y-%m-%d}.jsonl"
    quotes = newest_quotes(path)
    rows, answered, reasons, oldest = Counter(), Counter(), Counter(), {}
    for ticker, (bid, ask) in sorted(quotes.items()):
        if not 0 < bid <= ask < 1 or L.parse_ticker(ticker).kind is None:
            continue
        series = ticker.split("-")[0]
        for band in ("T1", "T2", "T3"):
            row = {"sport": series[2:5], "market_type": SERIES[series], "band": band, "market_ticker": ticker, "yes_bid": bid, "yes_ask": ask,
                   "ts_utc": now.isoformat()}
            d = GP.decide(row, {"ledger_path": "/nonexistent"}, env={GP.SWITCH: "lines"}).get(GP.KEY)
            if d is None:
                continue
            cell = GP.cell_of(row)
            rows[cell] += 1
            if d.get("our_p") is not None:
                answered[cell] += 1
                oldest[cell] = max(oldest.get(cell, 0), d.get("game_age_h") or 0)
            else:
                reasons["saved game too old" if "h old" in d["no_price"] else d["no_price"][:90]] += 1
    for cell in sorted(rows):
        print(f"{cell:24} rows {rows[cell]:4} answered {answered[cell]:4} oldest game used {oldest.get(cell, '-')} h")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 20 if sys.platform == "darwin" else 1 << 10)
    print(json.dumps({"at": f"{now:%Y-%m-%dT%H:%MZ}", "quotes": len(quotes), "rows": sum(rows.values()), "answered": sum(answered.values()),
                      "cells": len(rows), "reasons": dict(reasons), "peak_rss_mb": round(peak, 1)}))


if __name__ == "__main__":
    os.environ.pop("PM_ONE_MACHINE", None)
    main(*sys.argv[1:])
