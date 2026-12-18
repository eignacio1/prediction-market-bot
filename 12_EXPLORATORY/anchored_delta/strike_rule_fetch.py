"""GG-2084 evidence fetch (W161.5): settled Kalshi markets of games that closed before the GG-2075 floor, public API, $0, read-only.

For each series it pages ``/markets?status=settled&max_close_ts=<floor>`` and keeps the fields that settle the strike rule: ticker, the
strike suffix N, ``expiration_value`` (the realised stat Kalshi settled on), ``result`` (yes / no), ``floor_strike`` and the rules text.
Only markets with ``close_time <= FLOOR`` AND ``occurrence_datetime < FLOOR`` are kept (no outcome of a later game is read). Never routes
around a refusal: a non-200 stops that series and says so.
Run: python3 strike_rule_fetch.py <out.json> [--pages 3] [series ...]
"""
from __future__ import annotations

import calendar
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

BASE = "https://api.elections.kalshi.com/trade-api/v2/markets"
FLOOR = "2026-11-06T01:03:00Z"
KEEP = ("ticker", "event_ticker", "floor_strike", "cap_strike", "strike_type", "expiration_value", "result", "close_time", "occurrence_datetime",
        "yes_sub_title", "no_sub_title", "rules_primary")
DEFAULT = ["KXNBATOTAL", "KXNBASPREAD", "KXNBATEAMTOTAL", "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT", "KXNBAPRA", "KXNBAWINMARGIN",
           "KXNBA1HTOTAL", "KXNBA1HSPREAD",
           "KXNFLTOTAL", "KXNFLSPREAD", "KXNFLTEAMTOTAL", "KXNFLPASSYDS", "KXNFLRECYDS", "KXNFLRSHYDS", "KXNFL1HTOTAL", "KXNFLWINMARGIN",
           "KXNHLTOTAL", "KXNHLSPREAD", "KXNHLTEAMTOTAL", "KXNHLGOAL", "KXNHL1PTOTAL",
           "KXMLBTOTAL", "KXMLBHIT"]


def epoch(s: str) -> int:
    return calendar.timegm(datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timetuple())


def fetch(series: str, pages: int) -> tuple:
    out, cur, note = [], None, ""
    for _ in range(pages):
        q = f"?series_ticker={series}&status=settled&limit=1000&max_close_ts={epoch(FLOOR)}" + (f"&cursor={cur}" if cur else "")
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + q, headers={"User-Agent": "research-client"}), timeout=40) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            note = f"http_{e.code}"
            break
        except Exception as e:                                   # network: report, never retry around a refusal
            note = f"error_{type(e).__name__}"
            break
        for m in d.get("markets", []):
            if (m.get("close_time") or "9") <= FLOOR and (m.get("occurrence_datetime") or m.get("close_time") or "9") < FLOOR:
                out.append({k: m.get(k) for k in KEEP})
        cur = d.get("cursor")
        time.sleep(0.4)
        if not cur:
            break
    return out, note


if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    pages = 3
    if "--pages" in args:
        i = args.index("--pages")
        pages = int(args[i + 1])
        del args[i:i + 2]
    outp, series = args[0], args[1:] or DEFAULT
    res = {"floor": FLOOR, "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "series": {}}
    for s in series:
        rows, note = fetch(s, pages)
        res["series"][s] = {"n": len(rows), "note": note, "markets": rows}
        print(s, len(rows), note, flush=True)
    safe_out(outp).write_text(json.dumps(res))
