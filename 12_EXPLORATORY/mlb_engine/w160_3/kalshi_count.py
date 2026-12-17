"""W160.3-A: COUNT-ONLY probe of Kalshi's free public market list for MLB, 2026 regular season (rule 12: count before building).
Reads market metadata only (no candles, no auth, nothing about this project sent). Writes COUNTS_KALSHI_MLB.json beside this file."""
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from _fence import safe_out  # noqa: E402

BASE = "https://api.elections.kalshi.com/trade-api/v2/markets"
LO, HI = int(datetime(2026, 3, 20, tzinfo=timezone.utc).timestamp()), int(datetime(2026, 10, 1, tzinfo=timezone.utc).timestamp())
SERIES = sys.argv[1:] or ["KXMLBGAME", "KXMLBTOTAL", "KXMLBSPREAD", "KXMLBTEAMTOTAL", "KXMLBHIT"]


def get(params, path="/markets"):
    url = BASE.rsplit("/markets", 1)[0] + path + "?" + urllib.parse.urlencode(params)
    for wait in (0, 3, 10):
        time.sleep(wait + 0.7)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-count"}), timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = str(e)
    return {"error": err, "markets": []}


SOURCES = (("historical", "/historical/markets", {}), ("live_settled", "/markets", {"status": "settled"}))
out = {"window_utc": ["2026-03-20", "2026-10-01"], "series": {},
       "note": "live /markets keeps only recent settled markets (postseason); /historical/markets holds the rest (cutoff read from /historical/cutoff)"}
for s in SERIES:
    row = {"in_window": 0, "by_close_month": Counter(), "by_source": {}, "complete": True, "error": None}
    for name, path, extra in SOURCES:
        cur, pages, seen = None, 0, 0
        while pages < 80:
            p = {"series_ticker": s, "limit": 1000, **extra}
            if cur:
                p["cursor"] = cur
            d = get(p, path)
            if "error" in d:
                row["error"], row["complete"] = d["error"], False
                break
            pages += 1
            for m in d.get("markets", []):
                seen += 1
                ct = (m.get("close_time") or "")
                if "2026-03-20" <= ct[:10] < "2026-10-01":
                    row["in_window"] += 1
                    row["by_close_month"][ct[:7]] += 1
            cur = d.get("cursor")
            if not cur:
                break
        else:
            row["complete"] = False
        row["by_source"][name] = {"markets_seen": seen, "pages": pages}
    row["by_close_month"] = dict(sorted(row["by_close_month"].items()))
    out["series"][s] = row
    print(s, row, flush=True)
safe_out(HERE / "COUNTS_KALSHI_MLB.json").write_text(json.dumps(out, indent=1))
