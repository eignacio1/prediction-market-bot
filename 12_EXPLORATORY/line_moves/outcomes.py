"""W170.4: public settlement results for archived PRE-SEAL tickers (unauthenticated GET /markets, $0, generic User-Agent).

The price archive carries no outcomes. Taking y from the venue for every archived pre-seal ticker (not from the shadow ledger)
means the opportunity set does not depend on which tickers the router happened to log (M5: logging-policy selection).
Tickers of games starting at or after the seal are never requested, so their results stay unseen.

  python3 12_EXPLORATORY/line_moves/outcomes.py --archive <dir> --starts <dir of settled shadow rows> --out line_moves/out/y.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import capture_settlements as cs  # noqa: E402
from _fence import safe_out  # noqa: E402
import line_moves as lmv  # noqa: E402

HISTORICAL = "https://api.elections.kalshi.com/trade-api/v2/historical/markets"


def y_of(market: dict):
    res = market.get("result")
    if res in ("yes", "no"):
        return 1.0 if res == "yes" else 0.0
    v = market.get("settlement_value_dollars")
    return float(v) if v not in (None, "") and market.get("status") in cs.TERMINAL_STATUS else None


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--starts", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    starts = lmv.load_starts(a.starts)
    need: dict = {}
    for r in lmv.archive_rows(a.archive):
        if lmv.eligible_start(r, starts) is not None:
            need.setdefault(r["series_ticker"], set()).add(r["ticker"])
    out = safe_out(a.out)  # must be inside 12_EXPLORATORY (fence)
    y = json.loads(out.read_text()) if out.exists() else {}
    for series, tickers in sorted(need.items()):
        todo = sorted(t for t in tickers if t not in y)
        if not todo:
            continue
        found, _ = cs.fetch_bulk(series, set(todo))
        for t, (m, _u) in found.items():
            if y_of(m) is not None:
                y[t] = y_of(m)
        missing = {t for t in todo if t not in found}
        cursor = ""
        while missing:                        # markets older than the venue's cutoff move to /historical
            q = "%s?series_ticker=%s&limit=1000%s" % (HISTORICAL, series, "&cursor=" + cursor if cursor else "")
            try:
                j = cs.http_get(q)
            except cs.FetchFailed as e:
                print(series, "historical failed:", str(e)[:120], file=sys.stderr)
                break
            for m in j.get("markets") or []:
                if m.get("ticker") in missing and y_of(m) is not None:
                    y[m["ticker"]] = y_of(m)
                    missing.discard(m["ticker"])
            cursor = j.get("cursor") or ""
            if not cursor or not j.get("markets"):
                break
        out.write_text(json.dumps(y))
        print("%-18s need %6d got %6d" % (series, len(tickers), sum(t in y for t in tickers)), flush=True)


if __name__ == "__main__":
    main()
