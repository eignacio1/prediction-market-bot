"""W165.4 collection: NBA player-prop ladders (KXNBAPTS / REB / AST / 3PT) + the game families for the anchor, newest games first, resumable.
Universe = the games the engine can price (out/inputs.pkl from build_inputs.py: 2025-26 regular season from 2025-11-01, true tips).
Public Kalshi candles only ($0). Coverage is printed before anything is scored; no outcome is read here.

  python3 collect.py --budget-s 3300 --shard 0/4        (run shards in parallel; each writes out/nba_<i>of<n>.jsonl)
"""
import argparse, json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402
_orig_batch = ppl.batch_candles


def batch_with_historical(fetch, tickers, start, end, size=ppl.BATCH):
    """163.2's fix: the live batch candle endpoint answers EMPTY for markets settled before the historical cutoff, so a batch whose tickers ALL
    come back empty is re-read ticker by ticker from /historical (the schema ``quote_at`` already reads)."""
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


def universe(path=os.path.join(HERE, "out", "inputs.pkl")):
    d = pickle.load(open(path, "rb")); out = []
    for gm in d["games"]:
        suf = gm["inp"].game_id.split(":", 1)[1]
        tip = gm["tip"].replace("+00:00", "Z")
        if "." in tip: tip = tip.split(".")[0] + "Z"
        out.append(dict(sport="nba", suffix=suf, tip=tip, season="2025-26", split=gm["split"]))
    out = [g for g in out if ppl.admissible(g["tip"])]
    return sorted(out, key=lambda g: g["tip"], reverse=True)       # NEWEST FIRST


def event_set(fetch, cache=os.path.join(HERE, "out", "events.json")):
    """Event suffixes that have a KXNBAPTS market (live + historical listings). A game with none is counted, not fetched."""
    if os.path.exists(cache):
        return set(json.load(open(cache)))
    evs = set()
    for path, ex in (("/historical/markets", {}), ("/markets", {})):
        for m in PC.paged(fetch, path, dict(series_ticker="KXNBAPTS", limit=1000, **ex), max_pages=120):
            evs.add(m["event_ticker"].split("-", 1)[1])
    json.dump(sorted(evs), open(BR.safe_out(cache), "w"))
    return evs


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget-s", type=float, default=3300); ap.add_argument("--cache", default=os.path.join(HERE, "out"))
    ap.add_argument("--sleep", type=float, default=0.3); ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    games = universe(); fetch = PC.make_fetch(sleep=a.sleep)
    evs = event_set(fetch); n_all = len(games); games = [g for g in games if g["suffix"] in evs]
    print("games in universe", n_all, "with a KXNBAPTS event", len(games), flush=True)
    si, sn = map(int, a.shard.split("/")); games = [g for i, g in enumerate(games) if i % sn == si]      # round robin keeps newest-first in every shard
    recs, prog = BR.collect(fetch, games, os.path.join(a.cache, f"nba_{si}of{sn}.jsonl"), a.budget_s, 0)
    print(prog); print(BR.fmt_cov(BR.coverage(recs)))
