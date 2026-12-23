"""W173.2: one snapshot of resting size on the NO side of low-priced NHL total and goal markets open now. Read only, <= 45 calls."""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CAP = 45
calls = 0


def get(path, **p):
    global calls
    calls += 1
    time.sleep(1.2)
    req = urllib.request.Request(B + path + ("?" + urllib.parse.urlencode(p) if p else ""), headers={"User-Agent": "research-client"})
    return json.load(urllib.request.urlopen(req, timeout=60))


out = {"taken_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "markets": []}
cand = []
for s, hi in (("KXNHLTOTAL", 0.25), ("KXNHLGOAL", 0.20)):
    for m in get("/markets", series_ticker=s, status="open", limit=1000)["markets"]:
        bid, ask = float(m.get("yes_bid_dollars") or 0), float(m.get("yes_ask_dollars") or 1)
        if bid >= 0.01 and ask - bid <= 0.15 and 0.02 <= (bid + ask) / 2 <= hi:
            cand.append((s, m["ticker"], m["event_ticker"], bid, ask, m.get("occurrence_datetime") or m.get("expected_expiration_time")))
out["eligible_markets"] = len(cand)
out["events"] = len({c[2] for c in cand})
step = max(len(cand) / (CAP - calls), 1)
for i in range(min(len(cand), CAP - calls)):
    s, t, ev, bid, ask, when = cand[int(i * step)]
    book = get(f"/markets/{t}/orderbook")
    b = book.get("orderbook_fp") or book.get("orderbook") or {}
    yes = [(float(p), float(q)) for p, q in (b.get("yes_dollars") or [])]
    if not yes:
        continue
    top = max(p for p, _ in yes)
    out["markets"].append({"series": s, "ticker": t, "yes_bid": top, "yes_ask": ask, "when": when,
                           # a NO buyer takes resting YES bids: contracts and NO dollars at the touch and within 2c of it
                           "touch_contracts": sum(q for p, q in yes if p >= top - 1e-9),
                           "within2c_no_dollars": sum(q * (1 - p) for p, q in yes if p >= top - 0.02 - 1e-9)})
out["calls"] = calls
safe_out(HERE / "book.json").write_text(json.dumps(out, indent=1))
print({k: v for k, v in out.items() if k != "markets"}, len(out["markets"]))
