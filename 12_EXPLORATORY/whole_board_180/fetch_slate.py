"""W180.6: save one open-market list per sport (public API, no key, 1 call a second, at most 30 calls).

python3 12_EXPLORATORY/whole_board_180/fetch_slate.py     (writes slate_nba_nhl.json beside this file)
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY")]
from _fence import safe_out  # noqa: E402
from run_board_challenger import KALSHI  # noqa: E402

GAME = ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL")
SERIES = ([f"KXNBA{f}" for f in GAME + ("PTS", "PRA", "WINMARGIN")] + [f"KXNHL{f}" for f in GAME + ("PTS", "GOAL", "AST")]
          + ["KXNFLWINMARGIN", "KXNFLPASSINT"])
CAP = 30
out, calls, counts = [], 0, {}
for ser in SERIES:
    if calls >= CAP:
        break
    url = KALSHI + "/markets?" + urllib.parse.urlencode({"status": "open", "series_ticker": ser, "limit": 200})
    calls += 1
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=20) as r:
            ms = json.load(r).get("markets", [])
    except Exception as e:  # noqa: BLE001
        counts[ser] = f"error:{type(e).__name__}"
        ms = []
    counts.setdefault(ser, len(ms))
    out += [{"ticker": m["ticker"], "event_ticker": m["event_ticker"], "series_ticker": ser, "yes_bid_dollars": m.get("yes_bid_dollars"),
             "yes_ask_dollars": m.get("yes_ask_dollars")} for m in ms]
    time.sleep(1)
safe_out("whole_board_180/slate_nba_nhl.json").write_text(json.dumps({"saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "calls": calls, "counts": counts, "markets": out},
                                                              separators=(",", ":")))
print(calls, counts)
