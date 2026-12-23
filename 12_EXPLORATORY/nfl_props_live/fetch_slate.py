"""W175.1: save the open NFL markets of the priced series once (public API, no key, 1 call a second, at most 59 calls).

python3 12_EXPLORATORY/nfl_props_live/fetch_slate.py OUT.json   (OUT inside this folder)
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from run_board_challenger import KALSHI, board_series  # noqa: E402

KEEP = ("ticker", "event_ticker", "yes_bid_dollars", "yes_ask_dollars", "floor_strike", "status")
CAP = 59


def safe_out(path):  # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p, root = Path(path).resolve(), Path(__file__).resolve().parent
    if root != p and root not in p.parents:
        raise PermissionError(f"refusing to write outside {root}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p

out, calls, short = [], 0, {}
# the four stats, TD and the game ladders first, so a cap hit costs only period markets
series = sorted(board_series("nfl"), key=lambda s: (any(p in s[5:7] for p in ("1H", "2H", "1Q", "2Q", "3Q", "4Q")), s))
for ser in series:
    cur = ""
    while True:
        if calls >= CAP:
            short[ser] = "call_cap"
            break
        q = {"status": "open", "series_ticker": ser, "limit": 1000, **({"cursor": cur} if cur else {})}
        req = urllib.request.Request(KALSHI + "/markets?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
        calls += 1
        try:
            d = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:  # noqa: BLE001  (a series that fails to list is counted, never retried)
            short[ser] = f"{type(e).__name__}:{getattr(e, 'code', '')}"
            break
        finally:
            time.sleep(1.0)
        out += [{k: m.get(k) for k in KEEP} | {"series_ticker": ser} for m in d.get("markets", [])]
        cur = d.get("cursor") or ""
        if not cur:
            break
saved = {"saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "calls": calls, "incomplete_series": short, "markets": out}
safe_out(sys.argv[1]).write_text(json.dumps(saved, separators=(",", ":")))
print(json.dumps({"calls": calls, "markets": len(out), "incomplete_series": short}))
