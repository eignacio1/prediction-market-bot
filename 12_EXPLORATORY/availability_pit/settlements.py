"""W168.4: Kalshi's own settlement per prop market (public read, no key): {ticker: [result, settlement_value_dollars, status]} per series.

    python3 12_EXPLORATORY/availability_pit/settlements.py --out <dir> KXNBAPTS KXNFLREC ...

``result`` is yes / no / scalar (fair price: the player never took the field) / "" (not settled)."""
import argparse
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://api.elections.kalshi.com/trade-api/v2/markets"
SINCE = int(datetime(2026, 11, 9, tzinfo=timezone.utc).timestamp())


def get(query: dict) -> dict:
    url = BASE + "?" + urllib.parse.urlencode(query)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except OSError:
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"settlement fetch failed: {url}")


def fetch(series: str) -> dict:
    out, cursor = {}, None
    while True:
        page = get({"series_ticker": series, "limit": 1000, "min_close_ts": SINCE, **({"cursor": cursor} if cursor else {})})
        for m in page.get("markets", []):
            out[m["ticker"]] = [m.get("result"), m.get("settlement_value_dollars"), m.get("status")]
        cursor = page.get("cursor")
        if not cursor or not page.get("markets"):
            return out
        time.sleep(0.2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("series", nargs="+")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for s in a.series:
        d = fetch(s)
        (a.out / f"{s}.json").write_text(json.dumps(d))
        print(s, len(d), flush=True)
