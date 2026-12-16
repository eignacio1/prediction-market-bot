"""W160.1 item 2: one-off Kalshi series survey (MLB / NBA / NFL / NHL + combo collections), public API, $0, read-only.

For every Sports-category series whose ticker starts KXMLB / KXNBA / KXNFL / KXNHL / KXMVE: count markets open NOW (capped at
``--cap`` per series) and keep up to 3 sample market tickers + titles (fixture material, no outcomes). Writes JSON; the registry is NOT edited.
Usage: python3 scripts/board_draws_series_survey.py OUT.json [--cap 3000]
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.elections.kalshi.com/trade-api/v2"
PREFIXES = ("KXMLB", "KXNBA", "KXNFL", "KXNHL", "KXMVE")


def get(path: str, **q) -> dict:
    url = f"{BASE}{path}?{urllib.parse.urlencode(q)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "board-draws-survey"}), timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return {}


def main(out: str, cap: int = 3000) -> None:
    series = [s for s in get("/series", category="Sports").get("series", []) if s["ticker"].startswith(PREFIXES)]
    rows = []
    for s in sorted(series, key=lambda s: s["ticker"]):
        n, cur, samples = 0, None, []
        while n < cap:
            q = dict(series_ticker=s["ticker"], status="open", limit=1000)
            if cur:
                q["cursor"] = cur
            d = get("/markets", **q)
            ms = d.get("markets", [])
            n += len(ms)
            for m in ms:
                if len(samples) < 3:
                    samples.append({"ticker": m["ticker"], "title": m.get("title"), "yes_sub_title": m.get("yes_sub_title")})
            cur = d.get("cursor")
            if not cur or not ms:
                break
            time.sleep(0.1)
        rows.append({"series": s["ticker"], "title": s.get("title"), "frequency": s.get("frequency"), "open_markets": n,
                     "capped": n >= cap, "samples": samples})
        time.sleep(0.1)
    json.dump({"surveyed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cap": cap, "series": rows}, open(out, "w"), indent=1)
    print(len(rows), "series;", sum(1 for r in rows if r["open_markets"]), "with open markets")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 3000)
