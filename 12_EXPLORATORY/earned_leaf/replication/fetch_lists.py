"""W152.2 step 1a: list Kalshi's free public history for the replication series, and cache the markets + milestone starts.
Read-only public GETs, $0, no auth. Writes only under replication/data/ (untracked, large).
usage: fetch_lists.py KXNFLSPREAD KXNBASPREAD ..."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from _fence import safe_out  # noqa: E402
B = "https://api.elections.kalshi.com/trade-api/v2"
DATA = os.path.join(HERE, "data")
UA = {"User-Agent": "research-client"}


def get(p):
    for a in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(B + p, headers=UA), timeout=60))
        except Exception:
            time.sleep(2 + 3 * a)
    return None


KEEP = ("ticker", "event_ticker", "open_time", "close_time", "result", "floor_strike", "strike_type", "volume_fp", "expected_expiration_time")


def list_series(series):
    out, cur = [], ""
    while True:
        d = get(f"/historical/markets?series_ticker={series}&limit=1000" + (f"&cursor={cur}" if cur else ""))
        if not d:
            raise SystemExit("list failed " + series)
        out += [{k: m.get(k) for k in KEEP} for m in d["markets"]]
        cur = d.get("cursor") or ""
        if not cur or not d["markets"]:
            break
        time.sleep(0.2)
    with open(safe_out(os.path.join(DATA, f"markets_{series}.jsonl")), "w") as f:
        for m in out:
            f.write(json.dumps(m) + "\n")
    print(series, len(out), "markets", len({m["event_ticker"] for m in out}), "events", flush=True)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        list_series(s)
