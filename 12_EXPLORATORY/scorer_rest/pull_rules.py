"""W176.5 (SPEC.md, second half): give-up, gap, and three pull rules. Raw goes to cache/ (not committed).

usage: python3 -I pull_rules.py pull OLD_CACHE    (at most 1,300 public calls in all, resumable)
       python3 -I pull_rules.py count OLD_CACHE   (bid counts, no score)
       python3 -I pull_rules.py score OLD_CACHE   (writes results_w176_5.json and bids_w176_5.csv)
       python3 -I pull_rules.py diag OLD_CACHE    (what moved before the fill; spends the calls left under the cap)
"""
import csv
import json
import random
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent.parent / "src")]
import replay as base  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import scorer_rest_orders as sr  # noqa: E402
from prediction_market_bot.quant import money  # noqa: E402

CACHE = HERE / "cache"
SEED, CAP = 1765, 1300
NHL_NFL_CALLS, NBA_CALLS = 520, 520          # the rest is for the old fills' next rung and totals
PROBES = 10
NBA_SERIES = ("KXNBAPTS", "KXNBA3PT")
NBA_FIRST, NBA_LAST = date(2025, 10, 22), date(2026, 6, 10)
CHECK_S, LAST_CHECK_S = 300, 300
RULES = ("R0", "R1", "R2", "R3")
MAKER_LEAD = base.LEAD_ROWS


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


def lead_rows():
    return list(csv.DictReader(MAKER_LEAD.open()))


# ---------- pull ----------

def pull_game(cli, game, markets):
    random.Random(f"{SEED}:{game['event']}").shuffle(markets)
    return {"game": game, "listed": len(markets), "contracts": [base.pull_contract(cli, game, m) for m in markets[:PROBES]]}


def pull_scorers(cli, old):
    used = {f.stem for f in (old / "games").glob("*.json")}
    seen = {r["ticker"] for r in lead_rows()}
    games = [g for g in base.lead_games() if f"{g['sport']}_{g['game']}" not in used]
    by = [sorted((g for g in games if g["sport"] == sp), key=lambda g: (g["start"], g["game"])) for sp in ("NHL", "NFL")]
    for sp, g in zip(("NHL", "NFL"), by):
        random.Random(f"{SEED}:{sp}").shuffle(g)
    start = cli.n
    for i in range(max(map(len, by))):
        for g in (s[i] for s in by if i < len(s)):
            f = f"new/{g['sport']}_{g['game']}.json"
            if (CACHE / f).exists():
                continue
            if cli.n - start > NHL_NFL_CALLS - 2 * PROBES - 2:
                return
            ms = [m for m in base.event_markets(cli, g) if m["ticker"] not in seen]
            cached(f, lambda: pull_game(cli, g, ms))


def nba_day_games(cli, day):
    """NBA games starting within the 24 h from 12:00 UTC of `day`: suffix -> start epoch."""
    lo = datetime(day.year, day.month, day.day, 12, tzinfo=timezone.utc)
    hi = lo + timedelta(days=1)
    d = cli.get("/milestones", {"minimum_start_date": sr.iso(lo), "maximum_start_date": sr.iso(hi), "limit": 500}) or {}
    out = {}
    for m in d.get("milestones") or []:
        for e in m.get("primary_event_tickers") or []:
            if e.startswith("KXNBAGAME-"):
                t = int(datetime.fromisoformat(m["start_date"].replace("Z", "+00:00")).timestamp())
                if lo.timestamp() <= t < hi.timestamp():
                    out[e.split("-")[1]] = t
    return out


def pull_nba(cli):
    days = [NBA_FIRST + timedelta(days=i) for i in range((NBA_LAST - NBA_FIRST).days + 1)]
    random.Random(f"{SEED}:NBA").shuffle(days)
    start = cli.n
    for day in days:
        if cli.n - start > NBA_CALLS - 2 * (2 * PROBES + 2) - 1:
            return
        games = cached(f"nba_days/{day}.json", lambda: nba_day_games(cli, day))
        picks = sorted(games)
        random.Random(f"{SEED}:{day}").shuffle(picks)
        for n, suffix in enumerate(picks[:2]):
            series = NBA_SERIES[(day.toordinal() + n) % 2]
            f = f"new/NBA_{series}_{suffix}.json"
            if (CACHE / f).exists() or cli.n - start > NBA_CALLS - 2 * PROBES - 2:
                continue
            g = {"sport": "NBA", "game": suffix, "start": games[suffix], "series": series, "event": f"{series}-{suffix}"}
            d = cli.get("/historical/markets", {"event_ticker": g["event"], "limit": 1000}) or {}
            ms = []
            for m in d.get("markets") or []:
                v = m.get("settlement_value_dollars")
                v = {"yes": 1, "no": 0}.get(m.get("result")) if v in (None, "") else v
                ms.append({"ticker": m["ticker"], "settle": None if v in (None, "") else float(v)})
            cached(f, lambda: pull_game(cli, g, sorted(ms, key=lambda m: m["ticker"])))


def pull(old):
    for d in ("new", "nba_days", "diag"):
        (CACHE / d).mkdir(parents=True, exist_ok=True)
    cli = Client()
    pull_scorers(cli, old)
    print("scorers done; calls", cli.n, flush=True)
    pull_nba(cli)
    print("nba done; calls", cli.n, flush=True)


# ---------- bids and rules ----------

def games_in(folder):
    return [json.loads(f.read_text()) for f in sorted(Path(folder).glob("*.json"))]


def mid(candles, t):
    return base.mid_at(candles, t)


def player(ticker):
    """The player's part of the ticker, without a rung suffix."""
    parts = ticker.split("-")
    return "-".join(parts[:3])


def others_mean(game, c, t0, t):
    pairs = []
    for o in game["contracts"]:
        if player(o["ticker"]) == player(c["ticker"]) or not o.get("candles"):
            continue
        a, b = mid(o["candles"], t0), mid(o["candles"], t)
        if a is not None and b is not None:
            pairs.append((a, b))
    return None if not pairs else (sum(b - a for a, b in pairs) / len(pairs))


def segments(game, c, price, rule):
    """[(from, to, resting price)]: what rests when, under one rule. Checks every 5 minutes from posting."""
    t0, end = c["start"] - sr.POST_LEAD_S, c["start"] - sr.CANCEL_LEAD_S
    if rule == "R0":
        return [(t0, end, price)]
    if rule == "R1":
        return [(t0, c["start"] - 2 * 3600, price)]
    out, at, cur = [], t0, price
    for t in range(t0 + CHECK_S, end, CHECK_S):
        if rule == "R2":
            q = sr.quote_at(c["candles"], t)
            if q:
                p = round(q[0] + sr.TICK if q[1] - q[0] > sr.TICK + 1e-9 else q[0], 4)
                if sr.TICK - 1e-9 <= p < cur - 1e-9:
                    out.append((at, t, cur))
                    at, cur = t, p
        elif rule == "R3":
            d = others_mean(game, c, t0, t)
            if d is not None and d <= -0.01 + 1e-9:
                return [(t0, t, price)]
    return out + [(at, end, cur)]


def first_fill(prints, segs, worst):
    """(time, price) of the first NO-taker print that reaches the resting bid, or None."""
    i = 0
    for ts, yes, taker, _ in sorted(prints):
        if taker != "no":
            continue
        while i < len(segs) and ts > segs[i][1]:
            i += 1
        if i == len(segs):
            return None
        lo, _, p = segs[i]
        if ts >= lo and (yes < p - 1e-9 if worst else yes <= p + 1e-9):
            return ts, p
    return None


def one_sided_mid(candles, t):
    """ask/2 when the newest quote at or before t (at most 1 h old) has no bid. Sensitivity only."""
    last = [c for c in candles if c[0] <= t]
    if last and t - last[-1][0] <= 3600 and not last[-1][1] and 0 < last[-1][2] < 1:
        return last[-1][2] / 2
    return None


def bids(games, age, wide=False):
    """wide=True (sensitivity): also non-binary settlements, and a bidless last quote valued at ask/2."""
    out, counts = [], defaultdict(int)
    for g in games:
        for c in g["contracts"]:
            if not c.get("eligible"):
                counts["not_eligible"] += 1
                continue
            if c["settle"] is None:
                counts["no_settlement"] += 1
                continue
            if not wide and c["settle"] not in (0.0, 1.0):  # as W175.4
                counts["non_binary_settlement"] += 1
                continue
            last = mid(c["candles"], c["start"])
            if last is None and wide:
                last = one_sided_mid(c["candles"], c["start"])
            if last is None:
                counts["no_last_mid"] += 1
                continue
            price, _ = sr.price_rule(*c["quote"])
            row = {"age": age, "sport": c["sport"], "series": c["series"], "game": f"{c['sport']}-{g['game']['game']}",
                   "ticker": c["ticker"], "start": c["start"], "post_bid": c["quote"][0], "post_ask": c["quote"][1],
                   "price": price, "tier": "3-10" if sum(c["quote"]) / 2 < 0.10 else "10-20", "last_mid": last,
                   "settle": c["settle"]}
            for rule in RULES:
                segs = segments(g, c, price, rule)
                for place in ("worst", "best"):
                    hit = first_fill(c["prints"], segs, place == "worst")
                    k = f"{rule}_{place}"
                    row[f"{k}_filled"] = hit is not None
                    if hit:
                        fee = money.fee_rate(c["series"], hit[1], side="maker")
                        row[f"{k}_t"], row[f"{k}_price"] = hit[0], hit[1]
                        row[f"{k}_giveup"] = last - hit[1] - fee
                        row[f"{k}_net"] = c["settle"] - hit[1] - fee
                    else:
                        row[f"{k}_t"] = row[f"{k}_price"] = row[f"{k}_giveup"] = row[f"{k}_net"] = None
            out.append(row)
    return out, dict(counts)


def load(old, wide=False):
    return bids(games_in(old / "games"), "old", wide), bids(games_in(CACHE / "new"), "new", wide)


def count(old):
    (o, oc), (n, nc) = load(old)
    for name, rows, c in (("old", o, oc), ("new", n, nc)):
        by = defaultdict(int)
        games = defaultdict(set)
        for r in rows:
            by[r["sport"]] += 1
            games[r["sport"]].add(r["game"])
        print(name, "bids", len(rows), {k: (v, len(games[k])) for k, v in by.items()}, "(bids, games)", c)
    print("calls", (CACHE / "calls.txt").read_text())


# ---------- score ----------

def gap_rows(old):
    """Settled minus last mid on every 3c-20c contract we hold, traded or not."""
    used = {f.stem for f in (old / "games").glob("*.json")}
    out = []
    for r in lead_rows():
        m = (float(r["bid"]) + float(r["ask"])) / 2
        if 0.03 - 1e-9 <= m <= 0.20 + 1e-9 and r["settle"]:
            game = f"{r['sport']}-{r['game']}"
            out.append({"set": "lead_175games" if f"{r['sport']}_{r['game']}" in used else "lead_other", "sport": r["sport"],
                        "game": game, "tier": "3-10" if m < 0.10 else "10-20", "gap": float(r["settle"]) - m})
    for g in games_in(CACHE / "new"):
        for c in g["contracts"]:
            candles = c.get("candles")
            m = mid(candles, c["start"]) if candles else None
            if m is None and c.get("quote") and not candles:
                continue
            if m is None or c["settle"] is None or not 0.03 - 1e-9 <= m <= 0.20 + 1e-9:
                continue
            out.append({"set": "new", "sport": c["sport"], "game": f"{c['sport']}-{g['game']['game']}",
                        "tier": "3-10" if m < 0.10 else "10-20", "gap": c["settle"] - m})
    return out


def weighted_gap(gaps, fills):
    """Gap interval with the tiers weighted as the fills are (game-clustered bootstrap over the gap rows)."""
    w = {t: sum(f["tier"] == t for f in fills) / len(fills) for t in ("3-10", "10-20")}
    by = defaultdict(list)
    for r in gaps:
        by[r["game"]].append((r["tier"], r["gap"]))
    games = sorted(by)
    rng = random.Random(SEED)

    def stat(sample):
        s, n = defaultdict(float), defaultdict(int)
        for g in sample:
            for t, v in by[g]:
                s[t] += v
                n[t] += 1
        if any(w[t] and not n[t] for t in w):
            return None
        return sum(w[t] * s[t] / n[t] for t in w if w[t])

    draws = sorted(x for x in (stat(rng.choices(games, k=len(games))) for _ in range(4000)) if x is not None)
    return {"mean": stat(games), "lo": draws[int(0.05 * len(draws))], "hi": draws[int(0.95 * len(draws)) - 1],
            "rows": len(gaps), "games": len(games), "weights": w}


def side(rows, k):
    fill = [r for r in rows if r[f"{k}_filled"]]
    unfill = [r for r in rows if not r[f"{k}_filled"]]
    drift = [{"game": r["game"], "v": r["last_mid"] - r["price"]} for r in unfill]
    out = {"bids": len(rows), "filled": len(fill), "fill_share": len(fill) / len(rows) if rows else None,
           "give_up_filled": base.interval(fill, f"{k}_giveup"), "net_filled": base.interval(fill, f"{k}_net"),
           "unfilled_last_mid_minus_our_price": base.interval(drift, "v"),
           "unfilled_net_if_it_had_filled": base.interval(
               [{"game": r["game"], "v": r["settle"] - r["price"] - money.fee_rate(r["series"], r["price"], side="maker")}
                for r in unfill], "v")}
    return out


def per_bid(rows, rule, gap_tier):
    return sum(r[f"{rule}_worst_giveup"] + gap_tier[r["tier"]] for r in rows if r[f"{rule}_worst_filled"]) / len(rows)


def saving(rows, rule):
    d = [{"game": r["game"], "v": (r[f"{rule}_worst_giveup"] or 0.0) - (r["R0_worst_giveup"] or 0.0)} for r in rows]
    return base.interval(d, "v")


def night_pnl(rows, k):
    """$ per night at $1 a bid (whole contracts), by the US date of the start."""
    nights = defaultdict(float)
    for r in rows:
        d = datetime.fromtimestamp(r["start"] - 8 * 3600, timezone.utc).date().isoformat()
        nights[d] += 0.0
        if r[f"{k}_filled"]:
            nights[d] += int(sr.STAKE_USD / r[f"{k}_price"] + 1e-9) * r[f"{k}_net"]
    return nights


def resampled_nights(rows, k, per_night=16, b=20000):
    by = defaultdict(float)
    for r in rows:
        by[r["game"]] += int(sr.STAKE_USD / r[f"{k}_price"] + 1e-9) * r[f"{k}_net"] if r[f"{k}_filled"] else 0.0
    vals, rng = list(by.values()), random.Random(SEED)
    draws = sorted(sum(rng.choices(vals, k=per_night)) for _ in range(b))
    worst = draws[: b // 100]
    return {"one_in_100": worst[-1], "mean_of_worst_1pct": sum(worst) / len(worst), "worst_game": min(vals)}


def score(old):
    (o, _), (n, nc) = load(old)
    gaps = gap_rows(old)
    lead = [g for g in gaps if g["set"] != "new" and g["sport"] != "NBA"]
    gap_tier = {t: sum(g["gap"] for g in lead if g["tier"] == t) / sum(g["tier"] == t for g in lead) for t in ("3-10", "10-20")}
    choice = {rule: per_bid(o, rule, gap_tier) for rule in RULES}
    chosen = max(RULES, key=lambda r: choice[r])
    res = {"calls": int((CACHE / "calls.txt").read_text()), "interval": "90% game-cluster bootstrap", "new_excluded": nc,
           "lead_gap_tier": gap_tier, "old_value_per_bid": choice, "chosen_on_old": chosen, "groups": {}, "gap": {}}
    for age, rows in (("old", o), ("new", n), ("all", o + n)):
        for sp in ("pooled", "NHL", "NFL", "NBA"):
            sub = [r for r in rows if sp in ("pooled", r["sport"])]
            if sub:
                res["groups"][f"{age}_{sp}"] = {f"{rule}_{place}": side(sub, f"{rule}_{place}") for rule in RULES
                                                for place in ("worst", "best")}
    for s in ("lead_175games", "lead_other", "new", "all"):
        for sp in ("pooled", "NHL", "NFL", "NBA"):
            for t in ("3-10", "10-20", "3-20"):
                sub = [g for g in gaps if (s == "all" or g["set"] == s) and sp in ("pooled", g["sport"]) and t in ("3-20", g["tier"])]
                if sub:
                    res["gap"][f"{s}_{sp}_{t}"] = base.interval(sub, "gap")
    res["saving_per_bid_new"] = {rule: saving(n, rule) for rule in RULES[1:]}
    res["saving_per_bid_old"] = {rule: saving(o, rule) for rule in RULES[1:]}
    fills = [r for r in n if r[f"{chosen}_worst_filled"]]
    ice = [f for f in fills if f["sport"] != "NBA"]
    hoops = [f for f in fills if f["sport"] == "NBA"]
    res["verdict_inputs"] = {
        "give_up_new": base.interval(fills, f"{chosen}_worst_giveup"),
        "give_up_new_nhl_nfl": base.interval(ice, f"{chosen}_worst_giveup"),
        "gap_all_nhl_nfl": weighted_gap([g for g in gaps if g["sport"] != "NBA"], ice),
        "gap_new_nhl_nfl": weighted_gap([g for g in gaps if g["set"] == "new" and g["sport"] != "NBA"], ice),
        "gap_nba": weighted_gap([g for g in gaps if g["sport"] == "NBA"], hoops) if hoops else None}
    for sp in ("NHL", "NFL", "NBA"):
        sub = [f for f in fills if f["sport"] == sp]
        if sub:
            res["verdict_inputs"][f"give_up_new_{sp}"] = base.interval(sub, f"{chosen}_worst_giveup")
    both = o + n
    (ow, _), (nw, _) = load(old, wide=True)
    res["sensitivity_all_rows"] = {
        f"{age}_{rule}_{place}": {"bids": len(rows), "filled": sum(r[f"{rule}_{place}_filled"] for r in rows),
                                  "give_up": base.interval([r for r in rows if r[f"{rule}_{place}_filled"]], f"{rule}_{place}_giveup")}
        for age, rows in (("old", ow), ("new", nw)) for rule in {"R0", chosen} for place in ("worst", "best")}
    res["nights"] = {}
    for rule in {"R0", chosen}:
        nights = night_pnl(both, f"{rule}_worst")
        res["nights"][rule] = {"worst_observed": min(nights.values()), "nights": len(nights),
                               "nhl_nfl_16_game_nights": resampled_nights([r for r in both if r["sport"] != "NBA"], f"{rule}_worst")}
    safe_out(HERE / "results_w176_5.json").write_text(json.dumps(res, indent=1))
    keys = list(both[0])
    with safe_out(HERE / "bids_w176_5.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(both)
    print(json.dumps({k: res[k] for k in ("calls", "old_value_per_bid", "chosen_on_old", "verdict_inputs")}, indent=1))


# ---------- what moved before the fill (described, no verdict) ----------

def candles_of(cli, ticker, start):
    def get():
        d = cli.get(f"/historical/markets/{ticker}/candlesticks",
                    {"start_ts": start - 7 * 3600, "end_ts": start, "period_interval": 1}) or {}
        return sorted([c["end_period_ts"], sr.cents(c.get("yes_bid")), sr.cents(c.get("yes_ask"))]
                      for c in d.get("candlesticks") or [])
    return cached(f"diag/{ticker}.json", get)


def next_rung(ticker):
    series, event, who = ticker.split("-")[:3]
    return f"{'KXNFLTD' if series == 'KXNFLANYTD' else series}-{event}-{who}-2"


def total_candles(cli, ticker, start):
    """The game total at the middle listed strike (a proxy for the main line)."""
    series, event = ticker.split("-")[:2]
    sport = "NHL" if series.startswith("KXNHL") else "NFL" if series.startswith("KXNFL") else "NBA"
    name = f"KX{sport}TOTAL-{event}"

    def get():
        d = cli.get("/historical/markets", {"event_ticker": name, "limit": 1000}) or {}
        ms = sorted((m for m in d.get("markets") or [] if m.get("floor_strike") is not None), key=lambda m: m["floor_strike"])
        return ms[len(ms) // 2]["ticker"] if ms else None
    t = cached(f"diag/{name}.json", get)
    return candles_of(cli, t, start) if t else []


def move(candles, a, b):
    x, y = mid(candles, a), mid(candles, b)
    return None if x is None or y is None else y - x


def diag(old):
    (o, _), (n, _) = load(old)
    contracts, games = {}, {}
    for g in games_in(old / "games") + games_in(CACHE / "new"):
        for c in g["contracts"]:
            contracts[c["ticker"]], games[c["ticker"]] = c, g
    fills = [r for r in o + n if r["R0_worst_filled"]]
    random.Random(SEED).shuffle(fills)
    cli, rng, got = Client(), random.Random(f"{SEED}:ctl"), []
    for r in fills:
        c, g = contracts[r["ticker"]], games[r["ticker"]]
        t0, t = r["start"] - sr.POST_LEAD_S, int(r["R0_worst_t"])
        row = {"minutes_after_post": (t - t0) / 60, "minutes_before_start": (r["start"] - t) / 60}
        hi = max(t - 60, t0)
        lo = max(hi - 1800, t0)
        ctl = rng.randrange(int(t0), int(r["start"] - 2100))  # a random 30-minute window of the same market day
        for name, fn in (("own", lambda: c["candles"]), ("next_rung", lambda: candles_of(cli, next_rung(r["ticker"]), r["start"])),
                         ("total", lambda: total_candles(cli, r["ticker"], r["start"]))):
            try:
                k = fn()
            except SystemExit:
                continue
            row[name], row[name + "_control"] = move(k, lo, hi), move(k, ctl, ctl + (hi - lo))
        for name, a, b in (("others", lo, hi), ("others_control", ctl, ctl + (hi - lo))):
            row[name] = others_mean(g, c, a, b)
        got.append(row)

    def summary(name):
        v = [x[name] for x in got if x.get(name) is not None]
        if not v:
            return {"n": 0}
        return {"n": len(v), "mean_cents": 100 * sum(v) / len(v), "share_down_1c": sum(x <= -0.01 + 1e-9 for x in v) / len(v),
                "share_up_1c": sum(x >= 0.01 - 1e-9 for x in v) / len(v)}

    def quart(name):
        v = sorted(x[name] for x in got)
        return [round(v[int(q * (len(v) - 1))]) for q in (0.25, 0.5, 0.75)]

    out = {"fills": len(got), "minutes_after_post_quartiles": quart("minutes_after_post"),
           "minutes_before_start_quartiles": quart("minutes_before_start"), "calls": int((CACHE / "calls.txt").read_text()),
           "moves_30min_before_fill": {k: summary(k) for k in ("own", "next_rung", "others", "total")},
           "moves_random_30min": {k: summary(k + "_control") for k in ("own", "next_rung", "others", "total")}}
    safe_out(HERE / "diag_w176_5.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd, old_cache = sys.argv[1], Path(sys.argv[2])
    {"pull": pull, "count": count, "score": score, "diag": diag}[cmd](old_cache)
