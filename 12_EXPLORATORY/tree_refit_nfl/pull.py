"""W173.6 pull: rungs per SPEC.md (chosen on start-24h mids), one-minute candles, read-only public GETs at 1 a second, $0.
Reads the saved 2025 spread candles and milestone starts read-only; every fetched market is appended to data/raw.jsonl so a restart resumes.
Writes data/quotes.jsonl: one line per game-family with the chosen rungs and their T1/T2/T3 quotes. usage: pull.py <saved_spread_data_dir>"""
import csv, json, os, sys, time, urllib.error, urllib.request, zlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
B = "https://api.elections.kalshi.com/trade-api/v2"
CAP = 3000
TIMES = {"T1": 24 * 3600, "T2": 465 * 60, "T3": 55 * 60}
FAMS = {"SPREAD": "KXNFLSPREAD", "TOTAL": "KXNFLTOTAL"}
ALIAS = {"JAX": "JAC", "WAS": "WAS", "LA": "LA"}  # nflverse -> Kalshi; LAR tried as well
calls, gap, slow_until, last = 0, 1.0, 0.0, 0.0


class CapHit(Exception):
    pass


def get(path):
    global calls, gap, slow_until, last
    for attempt in range(6):
        if calls >= CAP:
            raise CapHit()
        if time.time() > slow_until:
            gap = 1.0
        time.sleep(max(0.0, last + gap - time.time()))
        last = time.time()
        calls += 1
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(B + path, headers={"User-Agent": "research-client"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5)
                gap, slow_until = gap * 2, time.time() + 60
            elif e.code in (400, 404):
                return {"candlesticks": [], "markets": [], "http": e.code}
            else:
                time.sleep(3)
        except Exception:
            time.sleep(3)
    return None


def iso(s):
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def market_list(series):
    path = os.path.join(DATA, f"markets_{series}.jsonl")
    if not os.path.exists(path):
        out, cur = [], ""
        while True:
            d = get(f"/historical/markets?series_ticker={series}&limit=1000" + (f"&cursor={cur}" if cur else ""))
            if d is None:
                raise SystemExit("list failed " + series)
            out += [{k: m.get(k) for k in ("ticker", "event_ticker", "result", "floor_strike")} for m in d["markets"]]
            cur = d.get("cursor") or ""
            if not cur or not d["markets"]:
                break
        with open(safe_out(path), "w") as f:
            f.writelines(json.dumps(m) + "\n" for m in out)
    events = {}
    for line in open(path):
        m = json.loads(line)
        events.setdefault(m["event_ticker"], []).append(m)
    return events


def schedule():
    """Kalshi event suffix (yyMONdd + away + home) -> nflverse row, 2025 season and 2026 Sep-Oct kickoffs."""
    out, rows = {}, []
    for g in csv.DictReader(open(os.path.join(DATA, "games.csv"))):
        d = datetime.strptime(g["gameday"], "%Y-%m-%d")
        if not (g["season"] == "2025" or (g["season"] == "2026" and "2026-09-01" <= g["gameday"] <= "2026-10-31")):
            continue
        kick = datetime.strptime(g["gameday"] + " " + (g["gametime"] or "13:00"), "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York"))
        g["kickoff"] = int(kick.timestamp())
        codes = lambda t: {t, ALIAS.get(t, t), "LAR" if t == "LA" else t, "JAC" if t == "JAX" else t}
        day = d.strftime("%y%b%d").upper()
        for a in codes(g["away_team"]):
            for h in codes(g["home_team"]):
                out[day + a + h] = (g, a, h)
        rows.append(g)
    return out, rows


def quote(c, t):
    """Last candle close bid/ask at or before t; None unless two-sided and uncrossed."""
    q = None
    for ts, b, a in c:
        if ts > t:
            break
        q = (b, a)
    if not q or q[0] in (None, "") or q[1] in (None, ""):
        return None
    b, a = float(q[0]), float(q[1])
    return (b, a) if 0 < b < a < 1 else None


cache = {}


def candles(ticker, start):
    if ticker not in cache:
        d = get(f"/historical/markets/{ticker}/candlesticks?start_ts={start - 36 * 3600}&end_ts={start - 50 * 60}&period_interval=1")
        if d is None:
            return []
        c = sorted([k["end_period_ts"], k["yes_bid"].get("close"), k["yes_ask"].get("close")] for k in d.get("candlesticks", []))
        cache[ticker] = c
        with open(safe_out(os.path.join(DATA, "raw.jsonl")), "a") as f:
            f.write(json.dumps({"ticker": ticker, "c": c}) + "\n")
    return cache[ticker]


def rungs(ladder, start, seed_x, parity):
    """ladder = [(x, market, flip)] sorted by x, where P(outcome above x) = mid, or 1 - mid when flip. Returns (three, deep, why)."""
    seen = {}

    def p(i):
        if i not in seen:
            _, m, flip = ladder[i]
            q = quote(candles(m["ticker"], start), start - TIMES["T1"])
            seen[i] = None if q is None else (1 - (q[0] + q[1]) / 2 if flip else (q[0] + q[1]) / 2)
        return seen[i]

    n = len(ladder)
    i = min(range(n), key=lambda k: abs(ladder[k][0] - seed_x))
    for d in (0, 1, -1, 2, -2, 3, -3):  # nearest quoted strike to the seed
        if 0 <= i + d < n and p(i + d) is not None:
            i += d
            break
    else:
        return None, None, "no_quote_at_seed"

    def step(k, d):
        for j in range(k + d, max(-1, min(n, k + d * 4)), d):
            if p(j) is not None:
                return j
        return None

    d = 1 if p(i) > 0.5 else -1
    while True:  # walk until 0.50 is bracketed (or the ladder ends)
        j = step(i, d)
        if j is None or (p(j) > 0.5) != (d == 1) or len(seen) > 12:
            break
        i = j
    lo, hi = (i, j) if d == 1 else (j, i)
    window = [k for k in (lo, hi) if k is not None]
    for k, dd in ((lo, -1), (hi, 1)):
        if k is not None and step(k, dd) is not None:
            window.append(step(k, dd))
    if len(window) < 3:
        return None, None, "under_three_quoted"
    three = sorted(sorted(window, key=lambda k: abs(p(k) - 0.5))[:3])
    if parity is None:
        return three, None, "ok"
    # deep rung: nearest 0.80 favoured, on the end of the ladder fixed by parity (spreads: see caller)
    end = parity  # -1 = low-x end (above x favoured), +1 = high-x end
    fav = lambda k: p(k) if end == -1 else 1 - p(k)
    want = seed_x + end * 11.0
    k = min(range(n), key=lambda k: abs(ladder[k][0] - want))
    if p(k) is None:
        k2 = step(k, -end) or step(k, end)
        k = k2 if k2 is not None else None
    deep = None
    if k is not None:
        if fav(k) >= 0.8:
            while True:
                j = step(k, -end)
                if j is None or fav(j) < 0.8 or j in three:
                    break
                k = j
            deep = k
        else:
            for _ in range(5):
                k = step(k, end)
                if k is None or fav(k) >= 0.8:
                    break
            deep = k if k is not None and fav(k) >= 0.8 else None
    if deep in three:
        deep = None
    return three, deep, "ok"


def main(saved):
    for path in (os.path.join(DATA, "raw.jsonl"),):
        if os.path.exists(path):
            for line in open(path):
                r = json.loads(line)
                cache[r["ticker"]] = r["c"]
    for line in open(os.path.join(saved, "candles_KXNFLSPREAD.jsonl")):
        r = json.loads(line)
        cache[r["ticker"]] = sorted(r["c"])
    starts25 = json.load(open(os.path.join(saved, "starts_nfl_2025.json")))
    sched, games = schedule()
    lists = {f: market_list(s) for f, s in FAMS.items()}
    ev_by_game = {}
    for fam, events in lists.items():
        for e, ms in events.items():
            hit = sched.get(e.split("-", 1)[1])
            if hit:
                ev_by_game[(hit[0]["game_id"], fam)] = (e, ms, hit)
    order = [(g, "TOTAL") for g in games if g["season"] == "2025"] + [(g, "SPREAD") for g in games if g["season"] == "2025"]
    late = sorted((g for g in games if g["season"] == "2026"), key=lambda g: zlib.crc32(g["game_id"].encode()))
    order = sorted(order, key=lambda x: x[1] != "SPREAD")  # 2025 spreads first: saved, no calls
    order += [(g, f) for g in late for f in ("TOTAL", "SPREAD")]
    out = open(safe_out(os.path.join(DATA, "quotes.jsonl")), "w")
    stats = {}
    for n, (g, fam) in enumerate(order):
        key = f"{g['season']}|{fam}"
        st = stats.setdefault(key, {"games": 0, "no_event": 0, "no_start": 0, "left_out": 0, "deep": 0, "no_deep": 0, "cap": 0})
        st["games"] += 1
        hit = ev_by_game.get((g["game_id"], fam))
        if not hit:
            st["no_event"] += 1
            continue
        e, ms, (_, away, home) = hit
        start = iso(starts25[e]) if g["season"] == "2025" and e in starts25 else g["kickoff"] if g["season"] == "2026" else None
        if start is None:
            st["no_start"] += 1
            continue
        parity = -1 if zlib.crc32(g["game_id"].encode()) % 2 == 0 else 1
        settled = [m for m in ms if m["result"] in ("yes", "no") and m["floor_strike"] is not None]
        if fam == "TOTAL":
            ladder = sorted(((float(m["floor_strike"]), m, False) for m in settled), key=lambda t: t[0])
            seed = float(g["total_line"] or 44.5)
        else:  # x = home margin: home strikes x = k (YES = above x), away strikes x = -k (YES = below x)
            ladder = []
            for m in settled:
                team = m["ticker"].rsplit("-", 1)[1].rstrip("0123456789")
                if team == home:
                    ladder.append((float(m["floor_strike"]), m, False))
                elif team == away:
                    ladder.append((-float(m["floor_strike"]), m, True))
            ladder.sort(key=lambda t: t[0])
            seed = float(g["spread_line"] or 0)
        if len(ladder) < 3:
            st["left_out"] += 1
            continue
        try:
            if fam == "SPREAD":
                three, _, why = rungs(ladder, start, seed, None)
                if why == "ok":  # even = a strike on the T1 favourite, odd = a strike on the other team; NO side favoured
                    def p_at(k):
                        v = sum(quote(candles(ladder[k][1]["ticker"], start), start - TIMES["T1"])) / 2
                        return 1 - v if ladder[k][2] else v
                    home_fav = ladder[min(three, key=lambda k: abs(p_at(k) - 0.5))][0] > 0
                    end = 1 if (home_fav == (parity == -1)) else -1
                    three, deep, why = rungs(ladder, start, seed, end)
            else:
                three, deep, why = rungs(ladder, start, seed, parity)
        except CapHit:
            st["cap"] += 1
            continue
        if why != "ok":
            st["left_out"] += 1
            st[why] = st.get(why, 0) + 1
            continue
        st["deep" if deep is not None else "no_deep"] += 1
        chosen = [(ladder[k][1], "main") for k in three] + ([(ladder[deep][1], "deep")] if deep is not None else [])
        out.write(json.dumps({"game_id": g["game_id"], "season": g["season"], "family": fam, "event": e, "start": start,
                              "rungs": [{"ticker": m["ticker"], "result": m["result"], "strike": m["floor_strike"], "kind": kind,
                                         "q": {b: quote(cache[m["ticker"]], start - s) for b, s in TIMES.items()}} for m, kind in chosen]}) + "\n")
        out.flush()
        if n % 50 == 0:
            print(n, len(order), "calls", calls, flush=True)
    json.dump({"calls": calls, "stats": stats}, open(safe_out(os.path.join(DATA, "pull_stats.json")), "w"), indent=1)
    print("done calls", calls, json.dumps(stats), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
