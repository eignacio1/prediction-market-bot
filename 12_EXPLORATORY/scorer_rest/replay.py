"""W175.4 pull + replay (SPEC.md). Resumable; raw goes to cache/ (not committed).

usage: python3 -I replay.py pull      (Kalshi public API, 1 a second, cap 3,000 calls, stops itself after --minutes)
       python3 -I replay.py score     (writes results.json and rows.csv)
"""
import csv
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE.parent), str(ROOT / "src")]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import scorer_rest_orders as sr  # noqa: E402
from prediction_market_bot.quant import inference, money, variance  # noqa: E402

CACHE = HERE / "cache"
LEAD_ROWS = HERE.parent / "scorer_props" / "rows.csv"
SEED, CAP, MAX_PROBES = 20261223, 3000, 10
MARKOUTS = (60, 300, 1800)


# ---------- pull ----------

class Client(sr.PublicClient):
    def __init__(self):
        super().__init__(gap=1.0)
        self.f = CACHE / "calls.txt"
        self.n = int(self.f.read_text()) if self.f.exists() else 0

    def get(self, path, params):
        if self.n >= CAP:
            raise SystemExit("call cap reached")
        self.n += 1
        safe_out(self.f).write_text(str(self.n))
        return super().get(path, params)


def cached(name, fn):
    f = CACHE / name
    if f.exists():
        return json.loads(f.read_text())
    out = fn()
    safe_out(f).write_text(json.dumps(out))
    return out


def lead_games():
    """One entry per game of the lead's rows.csv: sport, game, start, series, event ticker; seeded, sports alternating."""
    games = {}
    for r in csv.DictReader(LEAD_ROWS.open()):
        games[(r["sport"], r["game"])] = {"sport": r["sport"], "game": r["game"], "start": int(r["start"]),
                                          "series": r["series"], "event": "-".join(r["ticker"].split("-")[:2])}
    by_sport = []
    for sp in ("NHL", "NFL"):
        g = sorted((v for k, v in games.items() if k[0] == sp), key=lambda v: (v["start"], v["game"]))
        random.Random(f"{SEED}:{sp}").shuffle(g)
        by_sport.append(g)
    return [s[i] for i in range(max(map(len, by_sport))) for s in by_sport if i < len(s)]


def event_markets(cli, game):
    d = cli.get("/historical/markets", {"event_ticker": game["event"], "limit": 1000}) or {}
    keep = []
    for m in d.get("markets") or []:
        if not sr.is_scorer_market(game["series"], m):
            continue
        v = m.get("settlement_value_dollars")
        if v in (None, ""):
            v = {"yes": 1, "no": 0}.get(m.get("result"))
        keep.append({"ticker": m["ticker"], "settle": None if v in (None, "") else float(v)})
    return sorted(keep, key=lambda m: m["ticker"])


def pull_contract(cli, game, m):
    """Candles start-7h..start; prints over the resting window only if the price rule passes."""
    t0 = game["start"] - sr.POST_LEAD_S
    d = cli.get(f"/historical/markets/{m['ticker']}/candlesticks",
                {"start_ts": game["start"] - 7 * 3600, "end_ts": game["start"], "period_interval": 1}) or {}
    candles = sorted([c["end_period_ts"], sr.cents(c.get("yes_bid")), sr.cents(c.get("yes_ask"))]
                     for c in d.get("candlesticks") or [])
    q = sr.quote_at(candles, t0)
    out = {**m, **game, "quote": q, "eligible": bool(q) and sr.price_rule(*q) is not None}
    if not out["eligible"]:
        return out
    prints, cur = [], ""
    for _ in range(10):
        d = cli.get("/historical/trades", {"ticker": m["ticker"], "min_ts": t0, "max_ts": game["start"] - sr.CANCEL_LEAD_S,
                                           "limit": 1000, **({"cursor": cur} if cur else {})}) or {}
        got = sr.parse_prints(d)
        prints += got
        cur = d.get("cursor") or ""
        if not got or not cur:
            break
    return {**out, "candles": candles, "prints": sorted(prints), "truncated": bool(cur)}


def pull(minutes):
    CACHE.mkdir(exist_ok=True)
    cli = Client()
    stop = time.time() + 60 * minutes
    done = 0
    for g in lead_games():
        f = f"games/{g['sport']}_{g['game']}.json"
        if (CACHE / f).exists():
            done += 1
            continue
        if time.time() > stop or cli.n > CAP - 2 * MAX_PROBES - 2:
            break
        ms = event_markets(cli, g)
        random.Random(f"{SEED}:{g['event']}").shuffle(ms)
        cached(f, lambda: {"game": g, "listed": len(ms), "contracts": [pull_contract(cli, g, m) for m in ms[:MAX_PROBES]]})
        done += 1
        if done % 20 == 0:
            print(done, "games; calls", cli.n, flush=True)
    print("done:", done, "games; calls", cli.n)


# ---------- score ----------

def mid_at(candles, t):
    q = sr.quote_at(candles, t)
    return None if q is None else (q[0] + q[1]) / 2


def row_of(c):
    bid, ask = c["quote"]
    price, joined = sr.price_rule(bid, ask)
    t0 = c["start"] - sr.POST_LEAD_S
    maker = money.fee_rate(c["series"], price, side="maker")
    r = {"sport": c["sport"], "game": f"{c['sport']}-{c['game']}", "ticker": c["ticker"], "bid": bid, "ask": ask,
         "price": price, "joined": joined, "settle": c["settle"], "net_if_filled": c["settle"] - price - maker,
         "take_net": c["settle"] - ask - money.fee_rate(c["series"], ask, side="taker")}
    size = max(1, int(sr.STAKE_USD / price))
    for k, f in sr.replay(c["prints"], price, t0, c["start"] - sr.CANCEL_LEAD_S).items():
        r[f"{k}_filled"] = f["filled"]
        r[f"{k}_full"] = f["volume"] >= size
        for h in MARKOUTS:
            m = mid_at(c["candles"], f["t"] + h) if f["filled"] and f["t"] + h <= c["start"] else None
            r[f"{k}_mk{h}"] = None if m is None else m - price
    return r


def interval(rows, key):
    by = defaultdict(list)
    for r in rows:
        if r.get(key) is not None:
            by[r["game"]].append(r[key])
    if len(by) < 2:
        return {"n": sum(map(len, by.values())), "games": len(by), "mean": None, "lo": None, "hi": None}
    mean, lo, hi = inference.cluster_bootstrap(by, b=4000, alpha=0.10)
    return {"n": sum(map(len, by.values())), "games": len(by), "mean": mean, "lo": lo, "hi": hi}


def side(rows, k):
    fill = [r for r in rows if r[f"{k}_filled"]]
    unfill = [r for r in rows if not r[f"{k}_filled"]]
    out = {"bids": len(rows), "filled_n": len(fill), "fill_share": len(fill) / len(rows) if rows else None,
           "full_size_share": sum(r[f"{k}_full"] for r in fill) / len(fill) if fill else None,
           "filled": interval(fill, "net_if_filled"), "unfilled": interval(unfill, "net_if_filled"),
           "markouts": {str(h): interval(fill, f"{k}_mk{h}") for h in MARKOUTS}}
    if len(fill) > 1:
        se = variance.clustered_mean([r["net_if_filled"] for r in fill], [r["game"] for r in fill])["se"]
        out["clustered_se"], out["detectable_80pct"] = se, (1.959964 + 0.841621) * se
    if fill and unfill:
        out["filled_minus_unfilled"] = out["filled"]["mean"] - out["unfilled"]["mean"]
    return out


def verdict(iv):
    if iv["hi"] is None:
        return "not answered"
    return "stop" if iv["hi"] < 0 else "install (still a candidate)" if iv["lo"] > 0 else "not answered"


def score():
    rows, counts = [], defaultdict(int)
    for f in sorted((CACHE / "games").glob("*.json")):
        g = json.loads(f.read_text())
        counts[f"games_{g['game']['sport']}"] += 1
        counts["probed"] += len(g["contracts"])
        for c in g["contracts"]:
            if not c["quote"]:
                counts["no_quote_at_6h"] += 1
            elif not c["eligible"]:
                counts["outside_3c_20c"] += 1
            elif c["settle"] not in (0.0, 1.0):
                counts["no_binary_settlement"] += 1
            else:
                counts["truncated_prints"] += c["truncated"]
                rows.append(row_of(c))
    groups = {"pooled": rows, "NHL": [r for r in rows if r["sport"] == "NHL"], "NFL": [r for r in rows if r["sport"] == "NFL"],
              "joined_1c_spread": [r for r in rows if r["joined"]], "bid_plus_1c": [r for r in rows if not r["joined"]]}
    res = {"counts": dict(counts), "calls": int((CACHE / "calls.txt").read_text()), "interval": "90% game-cluster bootstrap",
           "groups": {name: {"all_bids_if_every_one_filled": interval(g, "net_if_filled"),
                             "take_at_ask_control": interval(g, "take_net"),
                             "best": side(g, "best"), "worst": side(g, "worst")} for name, g in groups.items() if g}}
    res["verdict_primary_pooled_worst"] = verdict(res["groups"]["pooled"]["worst"]["filled"])
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    with safe_out(HERE / "rows.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "pull":
        pull(float(sys.argv[2]) if len(sys.argv) > 2 else 55)
    else:
        score()
