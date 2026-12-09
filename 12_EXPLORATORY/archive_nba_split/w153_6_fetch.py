"""W153.6 fetch: Kalshi public history (free, no auth, $0), own cache under w153_6_data/ (git-ignored). Adapted from earned_leaf/replication/fetch_*.py (read-only there).
  python3 w153_6_fetch.py lists                 market lists for KXNBAGAME KXNBASPREAD KXNBATOTAL (no prices)
  python3 w153_6_fetch.py candles SERIES [workers]   1-minute candles for held-out events: ticker date 2026-03-18 .. 2026-06-30 (rule 3: nothing from 2026-27)
Candle window [start - 24 h, start - 55 min]; resumable."""
import json, os, re, sys, time, threading, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
B = "https://api.elections.kalshi.com/trade-api/v2"
DATA = os.path.join(HERE, "w153_6_data")
UA = {"User-Agent": "research-client"}
KEEP = ("ticker", "event_ticker", "open_time", "close_time", "result", "floor_strike", "strike_type", "volume_fp")
LO_D, HI_D = date(2026, 3, 18), date(2026, 6, 30)
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
_gate, _next, GAP = threading.Lock(), [0.0], 0.13


def ev_date(e):
    m = re.match(r"KX\w+-(\d\d)([A-Z]{3})(\d\d)", e)
    return date(2000 + int(m[1]), MON[m[2]], int(m[3])) if m else None


def _wait(extra=0.0):
    with _gate:
        t = max(time.time(), _next[0]) + extra
        _next[0] = t + GAP
    time.sleep(max(0.0, t - time.time()))


def get(p):
    for a in range(8):
        _wait()
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(B + p, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return {"candlesticks": [], "http": e.code}
            _wait(1.0 + a)
        except Exception:
            _wait(1.0 + a)
    return None


def lists():
    for series in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL"):
        out, cur = [], ""
        while True:
            d = get(f"/historical/markets?series_ticker={series}&limit=1000" + (f"&cursor={cur}" if cur else ""))
            if not d: raise SystemExit("list failed " + series)
            out += [{k: m.get(k) for k in KEEP} for m in d["markets"]]
            cur = d.get("cursor") or ""
            if not cur or not d["markets"]: break
        with open(safe_out(os.path.join(DATA, f"markets_{series}.jsonl")), "w") as f:
            for m in out: f.write(json.dumps(m) + "\n")
        print(series, len(out), "markets", len({m["event_ticker"] for m in out}), "events", flush=True)


def candles(series, workers=12):
    starts = json.load(open(os.path.join(DATA, "starts.json")))
    mk = [json.loads(l) for l in open(os.path.join(DATA, f"markets_{series}.jsonl"))]
    outp = str(safe_out(os.path.join(DATA, f"candles_{series}.jsonl")))
    done = {json.loads(l)["ticker"] for l in open(outp)} if os.path.exists(outp) else set()
    todo = []
    for m in mk:
        e, d = m["event_ticker"], ev_date(m["event_ticker"])
        if d and LO_D <= d <= HI_D and e in starts and m["ticker"] not in done and m["result"] in ("yes", "no"):
            todo.append((m, int(datetime.fromisoformat(starts[e].replace("Z", "+00:00")).timestamp())))
    print(series, "todo", len(todo), "done", len(done), flush=True)
    lock, cnt, f = threading.Lock(), [0], open(safe_out(outp), "a")

    def one(x):
        m, s = x
        d = get(f"/historical/markets/{m['ticker']}/candlesticks?start_ts={s - 24 * 3600}&end_ts={s - 55 * 60}&period_interval=1")
        if d is None: return
        c = [[k["end_period_ts"], k["yes_bid"].get("close"), k["yes_ask"].get("close")] for k in d.get("candlesticks", [])]
        line = json.dumps({"ticker": m["ticker"], "event": m["event_ticker"], "start": s, "result": m["result"], "strike": m["floor_strike"], "c": c}) + "\n"
        with lock:
            f.write(line); cnt[0] += 1
            if cnt[0] % 500 == 0: f.flush(); print(series, cnt[0], "of", len(todo), flush=True)

    with ThreadPoolExecutor(workers) as ex: list(ex.map(one, todo))
    f.close(); print(series, "finished", cnt[0], flush=True)


if __name__ == "__main__":
    lists() if sys.argv[1] == "lists" else candles(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
