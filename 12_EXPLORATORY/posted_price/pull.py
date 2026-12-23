"""W172.2 pull: minute candles + prints for a game-sampled set of markets. Resumable; raw goes to cache/ (not committed).
usage: python3 pull.py   (Kalshi public API, one request per 1.2 s, cap 2,900 calls)"""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "market_calibration"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from seal import sealed  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CAP = 2900
POSTS = (6 * 3600, 2 * 3600, 1800)
CELLS = [(sp, k) for sp, ks in (("NBA", "GAME TOTAL TEAMTOTAL PTS"), ("NHL", "GAME TOTAL TEAMTOTAL PTS"),
                                ("NFL", "TOTAL TEAMTOTAL"), ("MLB", "TOTAL TEAMTOTAL")) for k in ks.split()]


def ts(s):
    # Python < 3.11 rejects 5-digit fractions; sub-second precision matters for print order, so pad, don't drop
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s).timestamp()


FIT_END, JUDGE_END = ts("2026-11-06T00:00:00Z"), ts("2026-12-23T08:00:00Z")
OLDEST, CUTOFF = ts("2026-09-01T00:00:00Z"), ts("2026-11-02T00:00:00Z")
state = {"calls": 0, "last": 0.0, "gap": 1.2, "slow_until": 0.0}


def get(path, params):
    for a in range(8):
        if state["calls"] >= CAP:
            raise SystemExit("call cap reached")
        now = time.time()
        gap = state["gap"] * (2 if now < state["slow_until"] else 1)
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


def cached(name, fn):
    f = CACHE / name
    if f.exists():
        return json.loads(f.read_text())
    out = fn()
    safe_out(f).write_text(json.dumps(out))
    return out


def milestones():
    out, cur = {}, ""
    while True:
        d = get("/milestones", {"minimum_start_date": "2026-09-01T00:00:00Z", "maximum_start_date": "2026-12-24T00:00:00Z",
                                "limit": 500, **({"cursor": cur} if cur else {})})
        for m in d.get("milestones") or []:
            if m.get("type") in {"basketball_game", "football_game", "hockey_game", "hockey_match", "baseball_game"}:
                for e in (m.get("related_event_tickers") or []) + (m.get("primary_event_tickers") or []):
                    if "-" in e:
                        out[e[:5] + "|" + e.split("-")[1]] = ts(m["start_date"])
        cur = d.get("cursor") or ""
        if not cur or not d.get("milestones"):
            return out


def listing(series, hist):
    """[ticker, event, result, settlement value, close epoch] of settled markets with volume."""
    rows, cur = [], ""
    params = {"series_ticker": series, "limit": 1000}
    if not hist:
        params.update(status="settled", min_close_ts=int(CUTOFF))
    while True:
        d = get("/historical/markets" if hist else "/markets", {**params, **({"cursor": cur} if cur else {})})
        ms = d.get("markets") or []
        for m in ms:
            if float(m.get("volume_fp") or m.get("volume") or 0) <= 0:
                continue
            v = m.get("settlement_value_dollars")
            if v in (None, ""):
                v = {"yes": 1, "no": 0}.get(m.get("result"))
            if v is None:
                continue
            rows.append([m["ticker"], m["event_ticker"], m.get("result"), float(v), ts(m["close_time"]), hist])
        cur = d.get("cursor") or ""
        if not cur or not ms or (hist and max(ts(m["close_time"]) for m in ms) < OLDEST):
            return rows


def cents(block, k="close"):
    v = (block or {}).get(k + "_dollars", (block or {}).get(k))
    return None if v in (None, "") else float(v)


def quote_at(candles, t):
    best = None
    for c in candles:
        if c[0] <= t:
            best = c
        else:
            break
    if best is None or t - best[0] > 3600 or best[1] is None or best[2] is None or not 0 < best[1] < best[2] < 1:
        return None
    return best[1], best[2]


def pull_market(m):
    base = ("/historical/markets/" if m["hist"] else f"/series/{m['ticker'].split('-')[0]}/markets/") + m["ticker"]
    d = get(base + "/candlesticks", {"start_ts": int(m["start"] - 7 * 3600), "end_ts": int(m["start"] + 2400),
                                     "period_interval": 1})
    candles = sorted([c["end_period_ts"], cents(c.get("yes_bid")), cents(c.get("yes_ask"))]
                     for c in d.get("candlesticks") or [])
    if not any(quote_at(candles, m["start"] - s) for s in POSTS):
        return None
    path = "/historical/trades" if m["hist"] else "/markets/trades"

    def prints(lo, hi, cur=""):
        d = get(path, {"ticker": m["ticker"], "min_ts": int(lo), "max_ts": int(hi), "limit": 1000,
                       **({"cursor": cur} if cur else {})})
        rows = [[ts(t["created_time"]), float(t.get("yes_price_dollars") or t.get("yes_price")),
                 t["taker_side"], float(t.get("count_fp") or t.get("count") or 0)] for t in d.get("trades") or []]
        return rows, (d.get("cursor") or "") if rows else ""

    rows, more = prints(m["start"] - 6 * 3600, m["start"])
    windows = [[s, True] for s in POSTS]  # [post lead, complete]
    if more:
        rows = []
        for w in windows:
            lo = m["start"] - w[0]
            hi, cur = min(lo + 1800, m["start"]), ""
            for _ in range(4):
                got, cur = prints(lo, hi, cur)
                rows += got
                if not cur:
                    break
            w[1] = not cur
    return {**m, "candles": candles, "prints": sorted(rows), "complete": [w[0] for w in windows if w[1]]}


def main():
    CACHE.mkdir(exist_ok=True)
    f = CACHE / "calls.txt"
    state["calls"] = int(f.read_text()) if f.exists() else 0
    starts = cached("milestones.json", milestones)
    print("milestone games", len(starts), "calls", state["calls"], flush=True)
    queues = {}
    for sp, kind in CELLS:
        series = f"KX{sp}{kind}"
        ms = cached(f"list_{series}_hist.json", lambda: listing(series, True))
        if sp != "MLB":
            ms = ms + cached(f"list_{series}_live.json", lambda: listing(series, False))
        games = {"fit": {}, "judge": {}}
        for tk, ev, res, val, _close, hist in ms:
            start = starts.get(f"{ev[:5]}|{ev.split('-')[1]}")
            if start is None or not OLDEST <= start < JUDGE_END or sealed(series, datetime.fromtimestamp(start).astimezone()):
                continue
            split = "fit" if start < FIT_END else "judge"
            games[split].setdefault(ev.split("-")[1], []).append(
                {"ticker": tk, "sport": sp, "kind": kind, "split": split, "game": f"{sp}-{ev.split('-')[1]}",
                 "start": start, "value": val, "result": res, "hist": hist})
        for split, by_game in games.items():
            if not by_game:
                continue
            rng = random.Random(f"1722-{series}-{split}")
            order = sorted(by_game)
            rng.shuffle(order)
            queues[(sp, kind, split)] = [rng.choice(sorted(by_game[g], key=lambda x: x["ticker"])) for g in order]
            print(series, split, "games", len(order), flush=True)
    target = {k: (80 if k[2] == "judge" else 60 if k[0] == "MLB" else 45) for k in queues}

    out = CACHE / "pull.jsonl"
    done, have = set(), {k: 0 for k in queues}
    if out.exists():
        for line in out.open():
            r = json.loads(line)
            done.add(r["ticker"])
            if not r.get("unquoted"):
                have[(r["sport"], r["kind"], r["split"])] += 1
    with out.open("a") as fh:
        n = 0
        while True:
            live = [k for k in queues if have[k] < target[k] and queues[k]]
            if not live:
                break
            # keep the cells level so the call cap truncates them evenly
            k = min(live, key=lambda k: have[k] / target[k])
            m = queues[k].pop(0)
            if m["ticker"] in done:
                continue
            try:
                r = pull_market(m)
            except urllib.error.HTTPError as e:
                print("skip", m["ticker"], e.code, flush=True)
                continue
            if r is None:
                fh.write(json.dumps({**m, "unquoted": True}) + "\n")
            else:
                have[k] += 1
                fh.write(json.dumps(r) + "\n")
            fh.flush()
            n += 1
            if n % 100 == 0:
                print("markets", n, "quoted", sum(have.values()), "calls", state["calls"], flush=True)
    print("done quoted", sum(have.values()), "calls", state["calls"], {"-".join(k): v for k, v in have.items()})


if __name__ == "__main__":
    main()
