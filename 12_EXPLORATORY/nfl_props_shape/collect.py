"""W163.2 collection: ALL pre-floor NFL games (2025 regular season from the nflverse games table + 2026 from data/schedules), props series
PASSYDS/RECYDS/RSHYDS/REC, resumable. Public Kalshi candles only ($0). Coverage is printed before anything is scored; no outcome is read here."""
import argparse, json, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402
ppl.SERIES["nfl"]["props"] = ["KXNFLPASSYDS", "KXNFLRECYDS", "KXNFLRSHYDS", "KXNFLREC"]
_orig_batch = ppl.batch_candles


def batch_with_historical(fetch, tickers, start, end, size=ppl.BATCH):
    """162.2's batch layer + a fallback: the live batch endpoint answers EMPTY for markets settled before the historical cutoff, so a batch whose
    tickers ALL come back empty is re-read ticker by ticker from /historical (the schema ``quote_at`` already reads). A live event with real
    candles on any ticker of the batch never pays the extra calls."""
    out, failed = {}, []
    for i in range(0, len(tickers), size):
        chunk = list(tickers[i:i + size])
        o, f = _orig_batch(fetch, chunk, start, end, size)
        if f == [] and not any(o.get(t) for t in chunk):
            for t in chunk:
                c = PC.fetch_candles_one(fetch, t, start, end, 1)
                o[t] = c
        out.update(o); failed += f
    return out, failed


ppl.batch_candles = batch_with_historical
ET = ZoneInfo("America/New_York"); MON = BR.MON
FIX = {"LA": "LAR", "JAX": "JAC"}
CACHE = "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output/NFL/passyds_cache/games.parquet"

def universe_2025(path=CACHE):
    g = pd.read_parquet(path); g = g[(g.season == 2025) & (g.game_type == "REG")]
    out = []
    for r in g.itertuples():
        dt = datetime.strptime(r.gameday, "%Y-%m-%d"); hh, mm = map(int, r.gametime.split(":"))
        tip = datetime(dt.year, dt.month, dt.day, hh, mm, tzinfo=ET).astimezone(timezone.utc)
        a, h = FIX.get(r.away_team, r.away_team), FIX.get(r.home_team, r.home_team)
        out.append(dict(sport="nfl", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{a}{h}", tip=tip.strftime("%Y-%m-%dT%H:%M:%SZ"), season="2025", week=int(r.week)))
    return [x for x in out if ppl.admissible(x["tip"])]

def universe_2026():
    d = json.load(open(os.path.join(BR.REPO, "data/schedules/nfl_2026.json"))); wk = {}
    for g in d["games"]: wk[g["game_id"]] = g["week"]
    us = BR.universe("nfl")
    return us

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget-s", type=float, default=3000); ap.add_argument("--cache", default=os.path.join(HERE, "out"))
    ap.add_argument("--sleep", type=float, default=0.3); ap.add_argument("--only", default=""); ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    games = universe_2025() + universe_2026()
    fetch0 = PC.make_fetch(sleep=a.sleep)
    evs = set()                                      # prop events that exist (live + historical listings); a game with none is counted, not fetched
    for s_ in ppl.SERIES["nfl"]["props"]:
        for path, ex in (("/historical/markets", {}), ("/markets", {})):
            for m in PC.paged(fetch0, path, dict(series_ticker=s_, limit=1000, **ex), max_pages=80):
                evs.add(m["event_ticker"].split("-", 1)[1])
    n_all = len(games); games = [g for g in games if g["suffix"] in evs]
    if a.shard.startswith("0/"): json.dump(dict(universe=n_all, with_prop_event=len(games), by_season={s: [sum(g["season"] == s for g in games), sum(g["season"] == s for g in universe_2025() + universe_2026())] for s in ("2025", "2026")}), open(BR.safe_out(os.path.join(a.cache, "universe.json")), "w"))
    print("games with a prop event", len(games), "of", n_all, flush=True)
    if a.only: games = [g for g in games if g["season"] == a.only]
    si, sn = map(int, a.shard.split("/")); games = [g for i, g in enumerate(sorted(games, key=lambda g: g["suffix"])) if i % sn == si]
    print("universe", len(games), {s: sum(g["season"] == s for g in games) for s in ("2025", "2026")}, flush=True)
    fetch = PC.make_fetch(sleep=a.sleep)
    recs, prog = BR.collect(fetch, games, os.path.join(a.cache, f"nfl_{si}of{sn}.jsonl"), a.budget_s, 0)
    print(prog)
    print(BR.fmt_cov(BR.coverage(recs)))
