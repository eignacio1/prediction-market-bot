"""W164.4 collection: NHL player-prop ladders (KXNHLGOAL anytime goal + 2+, KXNHLPTS points) at tip - 1 h, NEWEST FIRST, resumable, public Kalshi candles
only ($0). Addendum 164.4 (operator 15:01 PT): no pre-floor limit; NHL props are in no frozen test. Games = finished regular-season games of the NHL
event store (``exp_output/NHL_EVENTS``) whose Kalshi event exists. Tip = the store's true start time. Coverage is printed before anything is scored."""
import argparse, json, os, sys, time
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import pandas as pd
import ppl  # noqa: E402  (puts src on the path)
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import quotes as Q  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
STORE = os.environ.get("NHL_STORE", "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output/NHL_EVENTS")
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
TO_KALSHI = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}
WINDOW_S = 6 * 3600
PROPS, GAME = ppl.SERIES["nhl"]["props"], ppl.SERIES["nhl"]["game"]
_orig_batch = ppl.batch_candles


def batch_with_historical(fetch, tickers, start, end, size=ppl.BATCH):
    """Live batch answers EMPTY for markets settled before the historical cutoff: a batch whose tickers ALL come back empty is re-read per ticker
    from /historical (163.2's fallback)."""
    out, failed = {}, []
    for i in range(0, len(tickers), size):
        chunk = list(tickers[i:i + size])
        o, f = _orig_batch(fetch, chunk, start, end, size)
        if f == [] and not any(o.get(t) for t in chunk):
            for t in chunk:
                o[t] = PC.fetch_candles_one(fetch, t, start, end, 1)
        out.update(o); failed += f
    return out, failed


ppl.batch_candles = batch_with_historical


def store_games(root=STORE):
    g = pd.concat([pd.read_parquet(f"{root}/games_{s}.parquet") for s in (2025, 2026)], ignore_index=True)
    # the local store was last refreshed 2026-11-02: later games are still FUT here but are over (Kalshi settles them), so a game is in when it is
    # OFF or its tip is more than 5 h ago. The store's own state is NOT the settlement; Kalshi's ``result`` is.
    cut = (datetime.now(timezone.utc) - pd.Timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    g = g[(g.game_type == 2) & ((g.game_state == "OFF") | (g.start_time_utc < cut))]
    out = []
    for r in g.itertuples():
        dt = datetime.strptime(r.game_date_et, "%Y-%m-%d")
        k = lambda c: TO_KALSHI.get(c, c)  # noqa: E731
        out.append(dict(sport="nhl", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{k(r.away)}{k(r.home)}", tip=r.start_time_utc, gid=int(r.game_id), season=int(r.season)))
    return sorted(out, key=lambda x: x["tip"], reverse=True)       # NEWEST FIRST


def prop_events(fetch, cache):
    if os.path.exists(cache):
        return set(json.load(open(cache)))
    evs = set()
    for path in ("/historical/markets", "/markets"):
        for m in PC.paged(fetch, path, dict(series_ticker="KXNHLGOAL", limit=1000), max_pages=120):
            evs.add(m["event_ticker"].split("-", 1)[1])
    json.dump(sorted(evs), open(safe_out(cache), "w"))
    return evs


def collect_game(fetch, g):
    dec = ppl.decision_ts(g["tip"]); t = int(Q.parse_ts(dec))
    rec = dict(sport="nhl", suffix=g["suffix"], gid=g["gid"], tip=g["tip"], decision=dec, season=g["season"], main=[], families={}, failed=[])
    for kind, series_list in (("game", GAME), ("props", PROPS)):
        for s in series_list:
            mk = ppl.list_event(fetch, s, g["suffix"]); tickers = sorted(mk)
            cs, failed = ppl.batch_candles(fetch, tickers, t - WINDOW_S, t)
            qs = Q.quotes_from_candles(cs, dec, max_age_s=Q.DEFAULT_MAX_AGE_S)
            rec["failed"] += failed
            res = {tk: m.get("result") for tk, m in mk.items()}
            qd = lambda q: dict(ticker=q.ticker, bid=q.yes_bid, ask=q.yes_ask, ts=q.ts)  # noqa: E731
            if kind == "game":
                rec["main"] += [qd(q) for q in qs]
            rec["families"][s] = dict(kind=kind, markets=len(tickers), settled=sum(v in ("yes", "no") for v in res.values()), quoted=len(qs),
                                      two_sided=sum(Q.two_sided(q) for q in qs), quotes=[dict(qd(q), result=res.get(q.ticker)) for q in qs])
    return rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget-s", type=float, default=3600); ap.add_argument("--sleep", type=float, default=0.25)
    ap.add_argument("--out", default=os.path.join(HERE, "out")); ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    t0 = time.time(); fetch = PC.make_fetch(sleep=a.sleep)
    evs = prop_events(fetch, os.path.join(a.out, "events.json"))
    games = store_games(); n_all = len(games)
    games = [g for g in games if g["suffix"] in evs]
    print(f"store games {n_all}; with a KXNHLGOAL event {len(games)}; unmatched {n_all-len(games)} (listing {time.time()-t0:.0f}s)", flush=True)
    si, sn = map(int, a.shard.split("/"))
    allhave = set()
    for q in os.listdir(a.out):
        if q.startswith("nhl_props") and q.endswith(".jsonl"):
            allhave |= {json.loads(l)["suffix"] for l in open(os.path.join(a.out, q)) if l.strip()}
    games = [g for i, g in enumerate(games) if i % sn == si]                       # newest-first order kept inside every shard
    path = os.path.join(a.out, f"nhl_props_{si}of{sn}.jsonl" if sn > 1 else "nhl_props.jsonl"); have = allhave
    done = 0
    with open(safe_out(path), "a") as fh:
        for g in games:
            if g["suffix"] in have: continue
            if time.time() - t0 > a.budget_s: break
            fh.write(json.dumps(collect_game(fetch, g)) + "\n"); fh.flush(); done += 1
            if done % 10 == 0: print(f"{done} games {time.time()-t0:.0f}s newest-first at {g['tip']}", flush=True)
    print(json.dumps(dict(universe=len(games), had=len(have), collected_now=done, not_collected=len(games) - len(have) - done, seconds=round(time.time() - t0))))
