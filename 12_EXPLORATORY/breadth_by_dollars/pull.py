"""W174.5 pull: volumes, prices, spreads and combo tape from Kalshi's public API.

Reads prices and volumes only, no result field is kept. Raw responses are cached under
--cache (inside 12_EXPLORATORY, not committed); the reduced families.json goes to out/.

    python3 pull.py --cache DIR
"""
import argparse
import calendar
import json
import os
import random
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402

BASE = "https://api.elections.kalshi.com/trade-api/v2"
CALL_CAP = 850          # block cap is 900; ~40 were spent probing the API
TOP_SERIES = 230        # by lifetime contracts, plus every registered series
CANDLE_HITS = 60
TAPE_WINDOWS = 100
SEED = 1745

WINDOWS = {  # game dates counted, inclusive. MLB is off season: last two regular-season weeks.
    "NBA": ("26DEC09", "26DEC22"),
    "NFL": ("26DEC09", "26DEC22"),
    "NHL": ("26DEC09", "26DEC22"),
    "MLB": ("26SEP14", "26SEP27"),
}
DAYS = 14
MON = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
DATE_RE = re.compile(r"-(\d\d)([A-Z]{3})(\d\d)(\d{4})?")
LEAGUE_RE = re.compile(r"^KX(?:MVE)?(NBA|NFL|NHL|MLB)")
REGISTERED = """KXMLBHIT KXMLBGAME KXMLBSPREAD KXMLBTOTAL KXMLBTEAMTOTAL KXMLBF3 KXNFLGAME KXNFLSPREAD
KXNFLTOTAL KXNFLTEAMTOTAL KXNFLPASSYDS KXNHLGAME KXNHLSPREAD KXNHLTOTAL KXNBAGAME KXNBASPREAD KXNBATOTAL
KXNBATEAMTOTAL KXNBAREB KXNBAAST KXNBA3PT KXNBAPTS KXNBAWINMARGIN KXNBAPRA KXNFLWINMARGIN KXNFLPASSTDS
KXNFLPASSATT KXNFLPASSCOMP KXNFLPASSINT KXNFLRECYDS KXNFLREC KXNFLRSHYDS KXNFLRSHATT KXNFLRRYDS KXNFLTD
KXNHLTEAMTOTAL KXNHLGOAL KXNHLAST KXNHLPTS KXNHLSAVE KXNHLSAVES KXNHLFIRSTGOAL""".split()

calls = 0
cache_dir = ""


def get(path, key):
    """GET with a disk cache, one call a second, hard cap."""
    global calls
    fn = os.path.join(cache_dir, key + ".json")
    if os.path.exists(fn):
        with open(fn) as fh:
            return json.load(fh)
    if calls >= CALL_CAP:
        raise SystemExit("call cap reached")
    for attempt in range(3):
        time.sleep(1.0)
        calls += 1
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "market-research/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                doc = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(10)
                continue
            raise
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5)
    with open(safe_out(fn), "w") as fh:  # so --cache must lie inside 12_EXPLORATORY
        json.dump(doc, fh)
    return doc


def ymd(s):
    return calendar.timegm((2000 + int(s[:2]), MON[s[2:5]], int(s[5:7]), 0, 0, 0))


def iso(s):
    return calendar.timegm(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))


def game_date(event_ticker):
    m = DATE_RE.search(event_ticker)
    if not m or m.group(2) not in MON:
        return None, None
    return m.group(1) + m.group(2) + m.group(3), m.group(4)


def start_of(league, event_ticker, market):
    """Game start: MLB carries ET clock in the ticker (EDT in September); else expected end - 3 h (W172.1)."""
    date, hhmm = game_date(event_ticker)
    if league == "MLB" and hhmm:
        return ymd(date) + int(hhmm[:2]) * 3600 + int(hhmm[2:]) * 60 + 4 * 3600
    x = market.get("expected_expiration_time")
    return iso(x) - 3 * 3600 if x else None


def events_for(series, league):
    lo = ymd(WINDOWS[league][0])
    out, cursor = [], ""
    for page in range(5):
        p = f"/events?series_ticker={series}&limit=200&with_nested_markets=true&min_close_ts={lo}"
        if cursor:
            p += "&cursor=" + cursor
        d = get(p, f"ev_{series}_{page}")
        out += d.get("events") or []
        cursor = d.get("cursor") or ""
        if not cursor:
            return out, False
    return out, True


def reduce_series(series, league, meta):
    events, truncated = events_for(series, league)
    lo, hi = (ymd(x) for x in WINDOWS[league])
    fam = dict(series=series, league=league, title=meta.get("title", ""), fee_type=meta.get("fee_type"),
               fee_multiplier=meta.get("fee_multiplier"), lifetime=float(meta.get("volume_fp") or 0),
               truncated=truncated, game_contracts=0.0, game_events=0, other_contracts_24h=0.0,
               open_events=0, open_markets=0, open_two_sided=0, exclusive_events=0, events_seen=0,
               rules="", rules2="")
    settled = []   # (ticker, contracts, start)
    for e in events:
        date, _ = game_date(e["event_ticker"])
        ms = e.get("markets") or []
        fam["events_seen"] += 1
        fam["exclusive_events"] += bool(e.get("mutually_exclusive"))
        live = [m for m in ms if m.get("status") == "active"]
        if live:
            fam["open_events"] += 1
            fam["open_markets"] += len(live)
            fam["open_two_sided"] += sum(
                float(m.get("yes_bid_dollars") or 0) > 0 and 0 < float(m.get("yes_ask_dollars") or 0) < 1
                for m in live)
        if ms and not fam["rules"]:
            fam["rules"] = ms[0].get("rules_primary", "")
            fam["rules2"] = ms[0].get("rules_secondary", "")
        if date is None:
            fam["other_contracts_24h"] += sum(float(m.get("volume_24h_fp") or 0) for m in ms)
        elif lo <= ymd(date) <= hi:
            fam["game_events"] += 1
            for m in ms:
                v = float(m.get("volume_fp") or 0)
                fam["game_contracts"] += v
                if v > 0:
                    settled.append((m["ticker"], v, start_of(league, e["event_ticker"], m)))
    return fam, settled


def pps(settled, n, rng):
    """Systematic sample with probability proportional to contracts. One entry per hit, repeats kept."""
    items = sorted(settled)
    total = sum(v for _, v, _ in items)
    step = total / n
    x = rng.random() * step
    acc, hits = 0.0, []
    for t, v, s in items:
        acc += v
        while x < acc and len(hits) < n:
            hits.append((t, s))
            x += step
    return hits


def candles(tickers, lo, hi, key):
    p = (f"/markets/candlesticks?market_tickers={','.join(tickers)}"
         f"&start_ts={lo}&end_ts={hi}&period_interval=60")
    try:
        return get(p, key).get("markets") or []
    except urllib.error.HTTPError:
        if len(tickers) == 1:
            return []
        h = len(tickers) // 2
        return candles(tickers[:h], lo, hi, key + "a") + candles(tickers[h:], lo, hi, key + "b")


def price_family(fam, settled, rng):
    hits = pps(settled, CANDLE_HITS, rng)
    if not hits:
        return
    league = fam["league"]
    lo = ymd(WINDOWS[league][0]) - 10 * 86400
    hi = ymd(WINDOWS[league][1]) + 2 * 86400
    tickers = sorted({t for t, _ in hits})
    got = {}
    for i in range(0, len(tickers), 30):
        for m in candles(tickers[i:i + 30], lo, hi, f"c_{fam['series']}_{i}"):
            got[m["market_ticker"]] = m.get("candlesticks") or []
    price, pre, pre_price, spreads, used = [], [], [], [], 0
    for t, start in hits:
        con = dol = pc = pd = 0.0
        last = None
        for c in got.get(t, []):
            v = float(c.get("volume_fp") or 0)
            mean = (c.get("price") or {}).get("mean_dollars")
            end = c["end_period_ts"]
            if start:
                bid = float((c.get("yes_bid") or {}).get("close_dollars") or 0)
                ask = float((c.get("yes_ask") or {}).get("close_dollars") or 0)
                if end <= start and bid > 0 and 0 < ask < 1:
                    last = ask - bid
            if v <= 0 or mean is None:
                continue
            mean = float(mean)
            con += v
            dol += v * mean
            if start:
                share = min(1.0, max(0.0, (start - (end - 3600)) / 3600.0))
                pc += v * share
                pd += v * share * mean
        if con <= 0:
            continue
        used += 1
        price.append(dol / con)
        if start:
            pre.append(pc / con)
            pre_price.append(pd / con)
        if last is not None:
            spreads.append(last)
    if used:
        fam["price_per_contract"] = sum(price) / len(price)
        fam["sample_hits"] = used
    if pre:
        fam["pregame_contract_share"] = sum(pre) / len(pre)
        fam["pregame_dollar_share"] = sum(pre_price) / max(sum(price) / len(price) * len(pre), 1e-9)
    if spreads:
        spreads.sort()
        fam["pregame_spread_median"] = spreads[len(spreads) // 2]
        fam["spread_n"] = len(spreads)


def tape(rng):
    """Random one-page slices of the global tape over the 14 days: the only view of combo dollars."""
    lo, hi = ymd("26DEC09") + 8 * 3600, ymd("26DEC23") + 8 * 3600
    slot = (hi - lo) / TAPE_WINDOWS
    rows = []
    for i in range(TAPE_WINDOWS):
        t = int(lo + slot * (i + rng.random()))
        d = get(f"/markets/trades?limit=1000&max_ts={t}", f"tape_{i}")
        tr = d.get("trades") or []
        if len(tr) < 2:
            continue
        span = iso(tr[0]["created_time"]) - iso(tr[-1]["created_time"])
        agg = {}
        for x in tr:
            s = x["ticker"].split("-")[0]
            if not LEAGUE_RE.match(s) and not s.startswith("KXMVE"):
                s = "OTHER"
            n = float(x.get("count_fp") or 0)
            yes = float(x.get("yes_price_dollars") or 0)
            taker = yes if x.get("taker_side") == "yes" else float(x.get("no_price_dollars") or 0)
            a = agg.setdefault(s, [0, 0.0, 0.0, 0.0])
            a[0] += 1
            a[1] += n
            a[2] += n * yes
            a[3] += n * taker
        rows.append(dict(t=t, span=max(span, 1), agg=agg))
    return rows


def main():
    global cache_dir
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    cache_dir = ap.parse_args().cache
    os.makedirs(cache_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    rng = random.Random(SEED)

    listing = get("/series?category=Sports&include_volume=true", "series")["series"]
    meta = {s["ticker"]: s for s in listing}
    ours = [s for s in listing if LEAGUE_RE.match(s["ticker"])]
    ours.sort(key=lambda s: -float(s.get("volume_fp") or 0))
    want = [s["ticker"] for s in ours[:TOP_SERIES]]
    want += [s for s in REGISTERED if s in meta and s not in want]
    print(len(listing), "sports series;", len(ours), "in our leagues;", len(want), "queried", flush=True)

    tp = tape(rng)
    fams, pool = [], {}
    for i, s in enumerate(want):
        fam, settled = reduce_series(s, LEAGUE_RE.match(s).group(1), meta[s])
        fams.append(fam)
        pool[s] = settled
        if i % 25 == 0:
            print(i, s, "calls", calls, flush=True)

    # candles only where there is money to price, biggest first, until the cap is near
    order = sorted((f for f in fams if f["game_contracts"] > 0), key=lambda f: -f["game_contracts"])
    for f in order:
        if calls > CALL_CAP - 6:
            break
        price_family(f, pool[f["series"]], rng)

    out = dict(pulled_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), calls_this_run=calls,
               windows=WINDOWS, days=DAYS, sports_series=len(listing), league_series=len(ours),
               lifetime_total={lg: sum(float(s.get("volume_fp") or 0) for s in ours
                                       if LEAGUE_RE.match(s["ticker"]).group(1) == lg) for lg in WINDOWS},
               lifetime_unqueried=sum(float(s.get("volume_fp") or 0) for s in ours if s["ticker"] not in set(want)),
               families=fams, tape=tp)
    with open(safe_out(os.path.join(here, "out", "families.json")), "w") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print("done, calls", calls, file=sys.stderr)


if __name__ == "__main__":
    main()
