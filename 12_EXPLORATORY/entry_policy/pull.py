"""W173.4 pull: minute candles up to start, plus prints for markets the router gives a side at 6 h. Resumable; raw goes to cache/.
usage: python3 pull.py   (Kalshi public API, 1 request per second, cap 2,400 calls). Loads no outcome column."""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(HERE), str(EXP / "market_calibration"), str(EXP), str(EXP.parent / "src")]
from _fence import safe_out  # noqa: E402
from intents import could_route, route_at  # noqa: E402
from seal import sealed  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CAP, SEED, TARGET = 2400, 1734, 1200
END = datetime(2026, 12, 23, tzinfo=timezone.utc)
state = {"calls": 0, "last": 0.0, "slow_until": 0.0}


def ts(s):
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s).timestamp()


def get(path, params):
    for a in range(8):
        if state["calls"] >= CAP:
            raise SystemExit(f"call cap reached at {state['calls']}")
        now = time.time()
        gap = 2.0 if now < state["slow_until"] else 1.0
        time.sleep(max(0.0, state["last"] + gap - now))
        state["last"] = time.time()
        state["calls"] += 1
        safe_out(CACHE / "calls.txt").write_text(str(state["calls"]))
        try:
            req = urllib.request.Request(B + path + "?" + urllib.parse.urlencode(params),
                                         headers={"User-Agent": "research-client"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                state["slow_until"] = time.time() + 60
                time.sleep(5)
            elif e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            pass
        time.sleep(1 + 2 * a)
    raise RuntimeError("gave up on " + path)


def cents(block):
    v = (block or {}).get("close_dollars", (block or {}).get("close"))
    return None if v in (None, "") else float(v)


def candidates():
    """Per stratum, a queue of markets: games in turn, seed 1734."""
    d = pd.read_parquet(EXP / "market_calibration" / "rows.parquet",
                        columns=["ticker", "series", "sport", "family", "game", "start_ts", "horizon", "mid"])
    d = d[d.sport.isin(["NBA", "NHL", "NFL"]) & d.family.isin(["SPREAD", "TOTAL", "TEAMTOTAL"])]
    order = {"6h": 0, "2h": 1, "30m": 2, "24h": 3}
    d = d.assign(o=d.horizon.map(order)).sort_values(["ticker", "o"]).drop_duplicates("ticker")
    queues = {}
    for (sport, family), g in d.groupby(["sport", "family"]):
        rng = random.Random(f"{SEED}-{sport}-{family}")
        by_game = {}
        for r in g.sort_values("ticker").itertuples():
            start = datetime.fromisoformat(r.start_ts.replace("Z", "+00:00"))
            if start >= END or sealed(r.series, start) or not could_route(sport, r.series, r.mid):
                continue
            by_game.setdefault(r.game, []).append(
                {"ticker": r.ticker, "series": r.series, "sport": sport, "family": family, "game": f"{sport}-{r.game}",
                 "start": start.timestamp()})
        games = sorted(by_game)
        rng.shuffle(games)
        for v in by_game.values():
            rng.shuffle(v)
        q = []
        while any(by_game.values()):
            q += [by_game[x].pop() for x in games if by_game[x]]
        queues[(sport, family)] = q
        print(sport, family, "games", len(games), "markets", len(q), flush=True)
    return queues


def pull_market(m):
    d = get(f"/series/{m['series']}/markets/{m['ticker']}/candlesticks",
            {"start_ts": int(m["start"] - 14 * 3600), "end_ts": int(m["start"]), "period_interval": 1})
    candles = sorted([c["end_period_ts"], cents(c.get("yes_bid")), cents(c.get("yes_ask"))]
                     for c in d.get("candlesticks") or [])
    r = route_at(m, candles, 6 * 3600, "T2")
    if r is None:
        return {**m, "skip": "no_quote_6h"}
    if r["side"] is None:
        return {**m, "skip": "no_bet", "reason": r["reason"]}

    def prints(lo, hi, cur=""):
        d = get("/markets/trades", {"ticker": m["ticker"], "min_ts": int(lo), "max_ts": int(hi), "limit": 1000,
                                    **({"cursor": cur} if cur else {})})
        rows = [[ts(t["created_time"]), float(t.get("yes_price_dollars") or t.get("yes_price")), t["taker_side"]]
                for t in d.get("trades") or []]
        return rows, (d.get("cursor") or "") if rows else ""

    lo, hi = m["start"] - 6 * 3600, m["start"] - 600
    rows, cur = prints(lo, hi)
    for _ in range(5):
        if not cur:
            break
        got, cur = prints(lo, hi, cur)
        rows += got
    # prints arrive newest first: if the page limit cut the window, everything at or after the oldest print held is complete
    cut = min((r[0] for r in rows), default=None) if cur else None
    return {**m, "candles": candles, "prints": sorted(rows), "cut_before": cut, "route": r}


def main():
    CACHE.mkdir(exist_ok=True)
    f = CACHE / "calls.txt"
    state["calls"] = int(f.read_text()) if f.exists() else 0
    queues = candidates()
    out = CACHE / "pull.jsonl"
    done, have, tried = set(), {k: 0 for k in queues}, {k: 0 for k in queues}
    if out.exists():
        for line in out.open():
            r = json.loads(line)
            done.add(r["ticker"])
            tried[(r["sport"], r["family"])] += 1
            have[(r["sport"], r["family"])] += "skip" not in r
    with out.open("a") as fh:
        n = 0
        while sum(have.values()) < TARGET:
            live = [k for k in queues if queues[k]]
            if not live:
                break
            k = min(live, key=lambda k: (have[k], tried[k]) if tried[k] < 4 * have[k] + 40 else (10**6, tried[k]))
            m = queues[k].pop(0)
            if m["ticker"] in done:
                continue
            try:
                r = pull_market(m)
            except urllib.error.HTTPError as e:
                r = {**m, "skip": f"http_{e.code}"}
            tried[k] += 1
            have[k] += "skip" not in r
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            n += 1
            if n % 100 == 0:
                print("markets", n, "intents", sum(have.values()), "calls", state["calls"], flush=True)
    print("done intents", sum(have.values()), "calls", state["calls"], {"-".join(k): v for k, v in have.items()})


if __name__ == "__main__":
    main()
