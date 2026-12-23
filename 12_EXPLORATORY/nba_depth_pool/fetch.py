"""W171.5 fetch: W153.6's Kalshi public-history fetch (free, no auth) with the start moved back to 2026-02-11 and moneyline added.
Seed data/ with W153.6's cache first (resumable; only missing tickers are pulled). Hard stop at 60 minutes (COMMON_RULES 4).
  python3 fetch.py candles    1-minute candles, spread + total rungs and the home-team moneyline market of the 397 priced games
  python3 fetch.py box        2025-26 player box scores incl. play-in and playoffs (sportsdataverse release) into data/nba/"""
import csv, gzip, hashlib, json, sys, threading, time
from datetime import date, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(EXP), str(EXP / "archive_nba_split"), str(EXP.parent / "src")]
import w153_6_fetch as F  # noqa: E402
from _fence import safe_out  # noqa: E402

DATA = HERE / "data"
LO_D, HI_D = date(2026, 2, 11), date(2026, 6, 30)


def ml_keys():
    with gzip.open(EXP / "nba_arch_w109" / "applied_path_out_rows.csv.gz", "rt") as f:
        return {(r["date"], r["away"], r["home"]) for r in csv.DictReader(f)}


def wanted(series):
    mk = [json.loads(l) for l in open(DATA / f"markets_{series}.jsonl")]
    keys = ml_keys()
    for m in mk:
        e, d = m["event_ticker"], F.ev_date(m["event_ticker"])
        if not d or not LO_D <= d <= HI_D or m["result"] not in ("yes", "no"):
            continue
        if series == "KXNBAGAME":
            pair = e.split("-")[1][7:]
            if (d.isoformat(), pair[:3], pair[3:]) not in keys or m["ticker"].rsplit("-", 1)[1] != pair[3:]:
                continue
        yield m


def candles(cap_s=None):
    starts = json.loads((DATA / "starts.json").read_text())
    cap_s = cap_s or float(sys.argv[2] if len(sys.argv) > 2 else 3600)
    t0 = time.time()
    todo = []
    for series in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL"):
        outp = safe_out(DATA / f"candles_{series}.jsonl")
        done = {json.loads(l)["ticker"] for l in open(outp)} if outp.exists() else set()
        new = [(series, m) for m in wanted(series) if m["ticker"] not in done and m["event_ticker"] in starts]
        nostart = {m["event_ticker"] for m in wanted(series) if m["event_ticker"] not in starts}
        print(series, "todo", len(new), "cached", len(done), "events without start", len(nostart), flush=True)
        todo += new
    # interleaved by game (not by series), so a capped pull loses whole games at random, never one family
    todo.sort(key=lambda x: (hashlib.sha1(x[1]["event_ticker"].split("-")[1].encode()).hexdigest(), x[1]["ticker"]))
    lock, n = threading.Lock(), [0]
    files = {s: open(safe_out(DATA / f"candles_{s}.jsonl"), "a") for s in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL")}

    def one(x):
        series, m = x
        if time.time() - t0 > cap_s:
            return
        s = int(datetime.fromisoformat(starts[m["event_ticker"]].replace("Z", "+00:00")).timestamp())
        d = F.get(f"/historical/markets/{m['ticker']}/candlesticks?start_ts={s - 24 * 3600}&end_ts={s - 55 * 60}&period_interval=1")
        if d is None:
            return
        c = [[k["end_period_ts"], k["yes_bid"].get("close"), k["yes_ask"].get("close")] for k in d.get("candlesticks", [])]
        line = json.dumps({"ticker": m["ticker"], "event": m["event_ticker"], "start": s, "result": m["result"], "strike": m["floor_strike"], "c": c}) + "\n"
        with lock:
            files[series].write(line)
            files[series].flush()
            n[0] += 1
            if n[0] % 500 == 0:
                print(n[0], "of", len(todo), "at", round(time.time() - t0), "s", flush=True)

    with F.ThreadPoolExecutor(8) as ex:
        list(ex.map(one, todo))
    print("done", n[0], "of", len(todo), "at", round(time.time() - t0), "s", flush=True)


def box():
    """ESPN refused this machine (2026-12-22), so the block's fallback: the sportsdataverse release file, one season, no calls to ESPN."""
    import urllib.request
    url = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_player_boxscores/player_box_2026.parquet"
    out = safe_out(DATA / "nba" / "player_box_2026.parquet")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=200) as r:
        out.write_bytes(r.read())
    print("bytes", out.stat().st_size)


if __name__ == "__main__":
    {"candles": candles, "box": box}[sys.argv[1]]()
