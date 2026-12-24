"""W177.3 pull: winner 1-minute candles + play clock for 2025-26 NBA games not already cached by 176.3.
No key, one call per 1.5 s, 429 backoff 10 s doubling to 120, cap 1,200, resumable. Usage: pull.py <176.3 cache dir>.
The raw folder is git-ignored; move it to the main project's exp_output/ afterwards."""
import csv, gzip, json, random, sys, time, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

API = "https://api.elections.kalshi.com/trade-api/v2/"
CAP, GAMES, SEED = 1200, 550, 1773
ROWS = HERE.parent / "tree_refit_nba" / "rows_w173_1.csv.gz"
OUT = HERE / "raw"
calls, last = 0, 0.0


def get(path):
    global calls, last
    wait = 10
    while True:
        if calls >= CAP:
            raise SystemExit(f"CAP reached at {calls}")
        time.sleep(max(0.0, 1.5 - (time.time() - last)))
        last, calls = time.time(), calls + 1
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "pm-research"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429 and wait <= 120:
                time.sleep(wait)
                wait *= 2
                continue
            return {"error": e.code}
        except OSError as e:
            print("ERR", path, e, flush=True)
            time.sleep(wait)
            wait *= 2
            if wait > 120:
                return {"error": "net"}


def winners():
    """{game suffix: (date, winner ticker)} for games with a 1-h-before (T3) winner row."""
    with gzip.open(ROWS, "rt") as f:
        return {r["game"]: (r["date"], r["ticker"]) for r in csv.DictReader(f) if r["family"] == "winner" and r["band"] == "T3"}


def main(cache):
    ms = json.load(gzip.open(cache / "milestones.json.gz", "rt"))
    games = winners()
    cached = {p.name.split(".")[0].split("-", 1)[1] for p in (cache / "games").glob("*.json.gz")}
    have = sorted(set(games) & cached)
    pool = sorted(g for g in games if g not in cached and f"KXNBAGAME-{g}" in ms)
    random.Random(SEED).shuffle(pool)
    need = GAMES - len(have)
    print(f"winner games {len(games)} cached {len(have)} pool {len(pool)} need {need}", flush=True)
    done = 0
    for g in pool:
        if done >= need:
            break
        path = OUT / "games" / f"KXNBAGAME-{g}.json.gz"
        if path.exists():
            done += 1
            continue
        stats = get(f"live_data/milestone/{ms['KXNBAGAME-' + g]['id']}/game_stats")
        walls = [e["wall_clock"] for p in stats.get("pbp", {}).get("periods", []) for e in p.get("events", []) if e.get("wall_clock")]
        if not walls:
            print("no feed", g, stats.get("error"), flush=True)
            continue
        ticker = games[g][1]
        q = f"candlesticks?start_ts={min(walls) - 120}&end_ts={max(walls) + 600}&period_interval=1"
        raw = get(f"historical/markets/{ticker}/{q}")
        if raw.get("error") == 404:
            raw = get(f"series/KXNBAGAME/markets/{ticker}/{q}")
        if not raw.get("candlesticks"):
            print("no candles", g, raw.get("error"), flush=True)
            continue
        dest = safe_out(path)
        with gzip.open(dest.with_suffix(".tmp"), "wt") as f:
            json.dump(dict(event=f"KXNBAGAME-{g}", stats=stats, winner=dict(ticker=ticker, raw=raw)), f)
        dest.with_suffix(".tmp").rename(dest)
        done += 1
        if done % 25 == 0:
            print(f"games {done} calls {calls}", flush=True)
    print(f"DONE new games {done} calls {calls}", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
