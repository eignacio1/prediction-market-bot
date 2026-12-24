"""W176.3 pull: Kalshi play-by-play feed (lineup changes) and 1-minute candles for 350 games of 2025-26, seeded.
One call every 1.5 s, 429 backoff 10 s doubling to 120, cap 1,400, resumable. Usage: pull.py"""
import gzip, json, random, sys, time, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tree_refit_nba"))
import lib  # noqa: E402  (W173.1: 2025-26 market lists, point-in-time expected points)

OUT = Path.home() / "Documents/Claude/Projects/Prediction Markets/exp_output/NBA_FLOOR/kalshi"
API = "https://api.elections.kalshi.com/trade-api/v2/"
CAP, ALREADY, GAMES, SEED = 1400, 8, 350, 20261223   # 8 = shape probes made by hand before this script
calls, last = ALREADY, 0.0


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
            if e.code == 429:
                time.sleep(wait)
                wait = min(wait * 2, 120)
                continue
            return {"error": e.code}
        except OSError as e:
            print("ERR", path, e, flush=True)
            time.sleep(10)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as f:
        json.dump(obj, f)
    tmp.rename(path)


def load(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def milestones():
    """{KXNBAGAME event: milestone} for 2025-26, listed once."""
    path = OUT / "milestones.json.gz"
    if path.exists():
        return load(path)
    out, cursor = {}, ""
    while True:
        d = get("milestones?limit=500&type=basketball_game&minimum_start_date=2025-10-21T00:00:00Z" + (f"&cursor={cursor}" if cursor else ""))
        page = d.get("milestones", [])
        for m in page:
            ev = m["details"].get("main_game_event_ticker", "")
            if m["details"].get("league") == "NBA" and ev.startswith("KXNBAGAME-") and m["start_date"] < "2026-07-01":
                out[ev] = dict(id=m["id"], start=m["start_date"], home=m["details"]["home_team_id"], away=m["details"]["away_team_id"])
        cursor = d.get("cursor", "")
        print("milestones", len(out), page[-1]["start_date"] if page else d, flush=True)
        if not cursor or not page or min(m["start_date"] for m in page) >= "2026-07-01":
            break
    save(path, out)
    return out


def walls(stats):
    return [e["wall_clock"] for p in stats.get("pbp", {}).get("periods", []) for e in p.get("events", []) if e.get("wall_clock")]


def candles(ticker, t0, t1):
    q = f"{ticker}/candlesticks?start_ts={t0}&end_ts={t1}&period_interval=1"
    d = get("historical/markets/" + q)
    if d.get("error") == 404:
        d = get(f"series/{ticker.split('-')[0]}/markets/" + q)
    return d


def main():
    G, _ = lib.games()
    hist = lib.box()
    mk = {}                                      # results in these lists are 2025-26 only and are not used
    for fam in ("winner", "total"):
        mk[fam] = {}
        for m in lib.jl(lib.DEPTH / f"markets_{lib.SERIES[fam]}.jsonl"):
            mk[fam].setdefault(lib.suffix(m["event_ticker"]), []).append((m["ticker"], m.get("floor_strike")))
    ms = milestones()
    usable = sorted(e for e in ms if e.split("-")[1] in G)
    random.Random(SEED).shuffle(usable)
    print(f"milestones {len(ms)} usable {len(usable)}", flush=True)
    done = 0
    for ev in usable:
        if done >= GAMES:
            break
        path = OUT / "games" / f"{ev}.json.gz"
        if path.exists():
            done += 1
            continue
        s = ev.split("-")[1]
        stats = get(f"live_data/milestone/{ms[ev]['id']}/game_stats")
        w = walls(stats)
        if not w:
            print("no feed", ev, stats.get("error"), flush=True)
            continue
        eh, ea = lib.expected(hist, G[s])
        winner = lib.rungs("winner", G[s], mk["winner"].get(s, []), eh, ea)
        strikes = [m for m in mk["total"].get(s, []) if m[1] is not None]
        total = lib.nearest(strikes, [eh + ea])
        rec = dict(event=ev, milestone=ms[ev], expected=[eh, ea], stats=stats)
        for name, pick in (("winner", winner[:1]), ("total", [t for t, _ in total])):
            if pick:
                rec[name] = dict(ticker=pick[0], strike=dict(mk[name][s]).get(pick[0]),
                                 raw=candles(pick[0], min(w) - 120, max(w) + 600))
        save(path, rec)
        done += 1
        if done % 25 == 0:
            print(f"games {done} calls {calls}", flush=True)
    print(f"DONE games {done} calls {calls}", flush=True)


if __name__ == "__main__":
    main()
