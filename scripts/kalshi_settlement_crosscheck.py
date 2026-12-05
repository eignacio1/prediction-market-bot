#!/usr/bin/env python3
"""W59.2 Part D (GG-487) / W146.5: READ-ONLY cross-check of settled shadow rows against Kalshi's own market settlement.

For every distinct market_ticker in the given settled dir (NFL / MLB / NBA game markets), GET the public Kalshi market and compare
the assigned outcome with Kalshi's `result`. Never writes to any ledger. Prints, per sport and per game date, agreements /
disagreements / voids / unresolved, then lists every non-agreement.

W146.5 (NBA second source): NBA is judged here too. One fetch per market_ticker (a terminal result is cached on disk and never
fetched again), a per-run call cap (--max-calls; the rest report NOT_CHECKED_CAP and the next run continues from the cache), the
run time is measured and printed. Streaming: files are read line by line and only ticker -> (sport, file, y, date, flags) is held.
"""
import argparse, glob, json, os, re, sys, time
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from prediction_market_bot.pregame_shadow.kalshi_results import ResultCache  # noqa: E402

SPORTS = ("NFL", "MLB", "NBA")
_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})")


def _game_date(r):
    for k in ("game_key", "game_date"):
        m = _DATE.match(str(r.get(k) or ""))
        if m:
            return m.group(1)
    return "unknown"


def tickers(d, sports=SPORTS):
    """ticker -> (sport, file, y, game_date, excluded_from_judged_n). NBA player-prop files are not game markets: skipped."""
    out = {}
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        base = os.path.basename(f)
        sp = base.split("_")[0]
        if sp not in sports or "PLAYER" in base:
            continue
        with open(f) as fh:
            for l in fh:
                try: r = json.loads(l)
                except ValueError: continue
                y = r.get("y", r.get("outcome"))
                if y is None or "market_ticker" not in r: continue
                excl = bool(r.get("excluded_from_judged_n") or r.get("season_phase") == "preseason")
                out.setdefault(r["market_ticker"], (sp, base, float(y), _game_date(r), excl))
    return out


def classify(y, m):
    """AGREE / DISAGREE / VOID_OR_OTHER / UNRESOLVED_AT_KALSHI / MISSING / FETCH_ERROR / NOT_CHECKED_CAP for one market."""
    res = m.get("result")
    if m.get("_capped"): return "NOT_CHECKED_CAP"
    if m.get("_missing"): return "MISSING"
    if m.get("_error"): return "FETCH_ERROR"
    if res in ("yes", "no"):
        return "AGREE" if y in (0.0, 1.0) and (res == "yes") == (y == 1.0) else "DISAGREE"
    if res in ("", None): return "UNRESOLVED_AT_KALSHI"
    return "VOID_OR_OTHER"


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("settled_dir"); ap.add_argument("--out", required=True)
    ap.add_argument("--sports", default=",".join(SPORTS)); ap.add_argument("--max-calls", type=int, default=1500)
    ap.add_argument("--cache", default=None, help="result cache path (default data/cache/kalshi_settled_results.jsonl)")
    a = ap.parse_args(argv)
    t0 = time.monotonic()
    ts = tickers(a.settled_dir, tuple(a.sports.split(","))); rows = []
    cache = ResultCache(a.cache, max_calls=a.max_calls)
    for t, (sp, f, y, gd, excl) in ts.items():
        m = cache.get(t)
        rows.append(dict(sport=sp, file=f, ticker=t, assigned_y=y, game_date=gd, excluded_from_judged_n=excl,
                         kalshi_result=m.get("result"), kalshi_status=m.get("status"), cls=classify(y, m)))
    json.dump(rows, open(a.out, "w"), indent=1)
    by_sport = Counter((r["sport"], r["cls"]) for r in rows)
    print("by_sport:", dict(by_sport))
    by_date = defaultdict(Counter)
    for r in rows:
        by_date[(r["sport"], r["game_date"])][r["cls"]] += 1
    print("AGREEMENT TABLE (sport game_date: agree/disagree/void/unresolved/other)")
    for (sp, gd), c in sorted(by_date.items()):
        other = sum(c.values()) - c["AGREE"] - c["DISAGREE"] - c["VOID_OR_OTHER"] - c["UNRESOLVED_AT_KALSHI"]
        print(f"  {sp} {gd}: {c['AGREE']}/{c['DISAGREE']}/{c['VOID_OR_OTHER']}/{c['UNRESOLVED_AT_KALSHI']}/{other}")
    print(f"DISAGREEMENTS: {sum(1 for r in rows if r['cls'] == 'DISAGREE')} (target 0)")
    for r in rows:
        if r["cls"] not in ("AGREE", "NOT_CHECKED_CAP"): print(r)   # capped rows are in --out and the table, not 1500 lines of stdout
    print(json.dumps({"markets": len(rows), "live_calls": cache.calls, "cache_hits": cache.hits, "capped": cache.capped,
                      "seconds": round(time.monotonic() - t0, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
