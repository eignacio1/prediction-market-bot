"""W152.2 step 1b: 1-minute candles (yes_bid / yes_ask close) for the replication series, one call per market, window
[start - 36h, start - 40min] so the bot's T2 (~465 min) and T3 (~55 min) snapshots can be forward-filled. Read-only public GETs, $0.
Resumable, parallel. Season cuts (rule 3 of COMMON_RULES_W152): NFL events starting 2025-09-01..2026-03-01; NBA / NHL 2025-09-01..2026-07-01.
Nothing from the 2026-27 season is requested, so no forward row of any frozen test is ever fetched.
usage: fetch_candles.py SERIES [workers] [mod]   (mod k keeps every k-th event by crc32 of the event ticker: a sample, declared in RESULT)"""
import json, os, sys, time, threading, zlib, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from _fence import safe_out  # noqa: E402
B = "https://api.elections.kalshi.com/trade-api/v2"
DATA = os.path.join(HERE, "data")
UA = {"User-Agent": "research-client"}
CUT = {"KXNFL": ("2025-09-01", "2026-03-01"), "KXNBA": ("2025-09-01", "2026-07-01"), "KXNHL": ("2025-09-01", "2026-07-01")}


def ts(s):
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


_gate, _next = threading.Lock(), [0.0]
GAP = 0.13   # global spacing between requests (~7.5/s): the public endpoint answers 429 above roughly 10/s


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
            if e.code == 400 or e.code == 404:
                return {"candlesticks": [], "http": e.code}
            _wait(1.0 + a)
        except Exception:
            _wait(1.0 + a)
    return None


def main(series, workers=12, mod=1):
    lo, hi = (ts(x + "T00:00:00Z") for x in CUT[series[:5]])
    starts = json.load(open(os.path.join(DATA, "starts_h5_copy.json")))
    mk = [json.loads(l) for l in open(os.path.join(DATA, f"markets_{series}.jsonl"))]
    outp = str(safe_out(os.path.join(DATA, f"candles_{series}.jsonl")))
    done = set()
    if os.path.exists(outp):
        done = {json.loads(l)["ticker"] for l in open(outp)}
    todo = []
    for m in mk:
        e = m["event_ticker"]
        if e in starts and zlib.crc32(e.encode()) % mod == 0 and m["ticker"] not in done and lo <= ts(starts[e]) < hi and m["result"] in ("yes", "no"):
            todo.append((m, ts(starts[e])))
    print(series, "todo", len(todo), "done", len(done), flush=True)
    lock, cnt, f = threading.Lock(), [0], open(safe_out(outp), "a")

    def one(x):
        m, s = x
        d = get(f"/historical/markets/{m['ticker']}/candlesticks?start_ts={s - 36 * 3600}&end_ts={s - 40 * 60}&period_interval=1")
        if d is None:
            return
        c = [[k["end_period_ts"], k["yes_bid"].get("close"), k["yes_ask"].get("close")] for k in d.get("candlesticks", [])]
        line = json.dumps({"ticker": m["ticker"], "event": m["event_ticker"], "start": s, "result": m["result"], "strike": m["floor_strike"], "c": c}) + "\n"
        with lock:
            f.write(line)
            cnt[0] += 1
            if cnt[0] % 500 == 0:
                f.flush(); print(series, cnt[0], "of", len(todo), flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, todo))
    f.close(); print(series, "finished", cnt[0], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
