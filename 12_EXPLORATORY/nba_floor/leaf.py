"""W176.3 leaf T4-LINEUP (SPEC.md). Three stages, run in order: `build` (join changes to quotes, scores nothing),
`fit` (fit half only: freezes the minimum gap to fit.json, prints the detectable effect), `judge` (the one look).
Data: the cached feed and candles (pull.py) and the dated books (floor.py). Usage: leaf.py build|fit|judge"""
import csv, gzip, json, pickle, random, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "src")]
from floor import DATA, to_book  # noqa: E402
from prediction_market_bot.nba_engine.floor_state import feed_floors, game_seconds, gap, resolve  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap, mde_paired  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

SEED, THRESHOLDS, MIN_GAMES, LAG, HOLD, MAX_SPREAD = 20261223, (0, 2, 4, 6), 100, 60, 180, 0.10
TABLE, FIT = HERE / "data" / "changes.csv.gz", HERE / "fit.json"


def quotes(raw):
    """(ends, [(bid, ask) or None]) from a candle payload; one-sided or wider than 10c is None."""
    ends, q = [], []
    for c in sorted(raw.get("candlesticks", []), key=lambda c: c["end_period_ts"]):
        px = []
        for k in ("yes_bid", "yes_ask"):
            d = c.get(k) or {}
            v = d.get("close_dollars", d.get("close"))
            px.append(None if v is None else float(v))
        b, a = px
        ok = b is not None and a is not None and b > 0 and a < 1 and 0 <= a - b <= MAX_SPREAD + 1e-9
        ends.append(c["end_period_ts"])
        q.append((b, a) if ok else None)
    return ends, q


def window(ends, q, ready):
    """q0 = first candle ending >= ready, q1 = first ending >= HOLD after q0; None if either is missing or unusable."""
    i = bisect_left(ends, ready)
    if i >= len(ends) or q[i] is None:
        return None
    j = bisect_left(ends, ends[i] + HOLD)
    if j >= len(ends) or q[j] is None:
        return None
    return ends[i], ends[j], q[i], q[j]


def mid(x):
    return (x[0] + x[1]) / 2


def split(events):
    ev = sorted(events)
    random.Random(SEED).shuffle(ev)
    return {e: ("fit" if i < len(ev) // 2 else "judge") for i, e in enumerate(ev)}


def build():
    b = pickle.load(open(DATA / "books_2026.pkl", "rb"))
    import pandas as pd
    s = pd.read_parquet(DATA / "events/raw/schedule/schedule_2026.parquet",
                        columns=["game_date", "home_team_abbreviation", "away_team_abbreviation"])
    days = {(str(r.game_date)[:10], r.away_team_abbreviation, r.home_team_abbreviation) for r in s.itertuples()}
    files = sorted((DATA / "kalshi/games").glob("*.json.gz"))
    half = split([f.name.split(".")[0] for f in files])
    books, rows, count, missed = {}, [], Counter(), Counter()
    from datetime import datetime
    for f in files:
        g = json.load(gzip.open(f, "rt"))
        ev = g["event"]
        sfx = ev.split("-")[1]
        day = datetime.strptime(sfx[:7], "%y%b%d").date().isoformat()
        away, home = sfx[7:10], sfx[10:13]
        if (day, away, home) not in days or day not in b["books"]:
            count["game not in schedule or no book"] += 1
            continue
        if "winner" not in g:
            count["game without winner market"] += 1
            continue
        if day not in books:
            B = b["books"][day]
            books[day] = to_book(day, B, b["ids"], B["names"])
        book = books[day]
        source, feed = feed_floors(g["stats"], g["milestone"]["home"], g["milestone"]["away"])
        if not feed:
            count["game without lineup events"] += 1
            continue
        count["games"] += 1
        count[f"source {source}"] += 1
        times = defaultdict(list)
        for r in feed:
            times[(r["period"], r["clock"])].append(r)
        five, history, last = {}, [], None
        ends, q = quotes(g["winner"]["raw"])
        tends, tq = quotes(g["total"]["raw"]) if "total" in g else ([], [])
        walls = defaultdict(list)           # period -> (wall, home margin) from every stamped event
        for per in g["stats"]["pbp"]["periods"]:
            for e in per["events"]:
                if e.get("wall_clock") and e.get("home_points") is not None:
                    walls[per["period_number"]].append((e["wall_clock"], e["home_points"] - e["away_points"]))
        for v in walls.values():
            v.sort()
        allw = sorted(x for v in walls.values() for x in v)
        for key, rs in sorted(times.items(), key=lambda kv: (game_seconds(*kv[0]), max(r["wall"] or 0 for r in kv[1]))):
            for r in rs:
                ids = [resolve(book, n, home if r["side"] == "home" else away) for n in r["names"]]
                count["name slots"] += len(r["names"])
                for n, i in zip(r["names"], ids):
                    if i is None:
                        missed[n] += 1
                five[r["side"]] = tuple(sorted(ids)) if len(ids) == 5 and all(ids) and len(set(ids)) == 5 else None
            if len(five) < 2:
                continue
            count["floor states"] += 1
            if not (five["home"] and five["away"]):
                count["floor states with an unmapped side"] += 1
                last = None
                continue
            now = game_seconds(*key)
            state = (five["home"], five["away"])
            if state == last:
                continue
            last = state
            history.append((now, list(state[0]), list(state[1])))
            out = gap(book, history, now)
            if "unknown" in out:
                count["change without a gap (under a minute of earlier floor)"] += 1
                continue
            wall = max((r["wall"] or 0) for r in rs)
            if not wall:
                count["change without wall clock"] += 1
                continue
            count["changes"] += 1
            w = window(ends, q, wall + LAG)
            if not w:
                count["change without a usable quote pair"] += 1
                continue
            t0, t1, a0, a1 = w
            margin = rs[-1]["home_points"] - rs[-1]["away_points"]
            row = dict(event=ev, half=half[ev], period=key[0], clock=key[1], secs=now, wall=wall, margin=margin,
                       gap=round(out["gap"], 4), total_gap=round(out["total_gap"], 4), t0=t0, t1=t1,
                       bid0=a0[0], ask0=a0[1], bid1=a1[0], ask1=a1[1])
            k = bisect_right(ends, wall) - 1                   # last quote before the change (descriptive only)
            row["pre_mid"] = mid(q[k]) if k >= 0 and q[k] else ""
            tw = window(tends, tq, wall + LAG)
            row["tmid0"], row["tmid1"] = (mid(tw[2]), mid(tw[3])) if tw else ("", "")
            # placebo: same game, same period, margin within 4, not overlapping this window
            cand = []
            pw = walls.get(key[0], [])
            if pw:
                for t in ends:
                    if not (pw[0][0] <= t - LAG <= pw[-1][0]):
                        continue
                    m = allw[bisect_right(allw, (t - LAG, 10 ** 6)) - 1][1]
                    if abs(m - margin) > 4:
                        continue
                    p = window(ends, q, t)
                    if p and (p[1] <= t0 or p[0] >= t1):
                        cand.append(p)
            if cand:
                p = random.Random(f"{SEED}:{ev}:{key}").choice(cand)
                row["pmid0"], row["pmid1"] = mid(p[2]), mid(p[3])
            else:
                row["pmid0"], row["pmid1"] = "", ""
            rows.append(row)
    TABLE.parent.mkdir(exist_ok=True)
    with gzip.open(TABLE, "wt", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    info = dict(counts=dict(count), rows=len(rows), missed_slots=sum(missed.values()), missed_names=dict(missed.most_common()),
                median_wait_to_quote_s=sorted(r["t0"] - r["wall"] for r in rows)[len(rows) // 2])
    json.dump(info, open(safe_out(HERE / "build.json"), "w"), indent=1)
    print(json.dumps(info, indent=1)[:3000])


def table(half):
    with gzip.open(TABLE, "rt", newline="") as f:
        out = defaultdict(list)
        for r in csv.DictReader(f):
            if r["half"] == half:
                out[r["event"]].append({k: (v if k in ("event", "half", "clock") else None if v == "" else float(v))
                                        for k, v in r.items()})
    return out


def windows(rows, thr):
    """Non-overlapping windows in time order among changes with |gap| >= thr."""
    out, free = [], 0
    for r in sorted(rows, key=lambda r: (r["secs"], r["wall"])):
        if r["gap"] != 0 and abs(r["gap"]) >= thr and r["t0"] >= free:
            out.append(r)
            free = r["t1"]
    return out


def sign(x):
    return 1.0 if x > 0 else -1.0


def move(r):
    return sign(r["gap"]) * ((r["bid1"] + r["ask1"]) / 2 - (r["bid0"] + r["ask0"]) / 2)


def fit():
    data = table("fit")
    res = {}
    for thr in THRESHOLDS:
        per = {e: [move(r) for r in windows(v, thr)] for e, v in data.items()}
        per = {e: sum(v) / len(v) for e, v in per.items() if v}
        vals = list(per.values())
        m = sum(vals) / len(vals)
        sd = (sum((x - m) ** 2 for x in vals) / (len(vals) - 1)) ** 0.5
        res[thr] = dict(games=len(vals), windows=sum(len(windows(v, thr)) for v in data.values()), mean_c=100 * m, sd_c=100 * sd)
    ok = [t for t in THRESHOLDS if res[t]["games"] >= MIN_GAMES]
    thr = max(ok, key=lambda t: res[t]["mean_c"])
    judge = table("judge")                                      # counts only: no judge move is computed here
    n = sum(1 for v in judge.values() if windows(v, thr))
    out = dict(min_gap=thr, fit=res, judge_games=n, judge_windows=sum(len(windows(v, thr)) for v in judge.values()),
               detectable_c=mde_paired(res[thr]["sd_c"], n))
    json.dump(out, open(safe_out(FIT), "w"), indent=1)
    print(json.dumps(out, indent=1))


def interval(per):
    mean, lo, hi = cluster_bootstrap(per, b=4000, seed=SEED, alpha=0.10)
    top = sorted((sum(v) / len(v) for v in per.values()), reverse=True)[3:]
    return dict(games=len(per), mean_c=round(100 * mean, 3), lo_c=round(100 * lo, 3), hi_c=round(100 * hi, 3),
                without_best_3_c=round(100 * sum(top) / len(top), 3) if top else None)


def score(data, thr):
    keys = ("primary", "placebo", "real_minus_placebo", "taker_net", "total_rung", "last_6_min", "already_moved_before_quote")
    per, n = {k: {} for k in keys}, Counter()
    for e, rows in data.items():
        w = windows(rows, thr)
        if not w:
            continue
        v = defaultdict(list)
        for r in w:
            x = move(r)
            v["primary"].append(x)
            if r["secs"] >= 2520:
                v["last_6_min"].append(x)
            if r["pmid0"] is not None:
                p = sign(r["gap"]) * (r["pmid1"] - r["pmid0"])
                v["placebo"].append(p)
                v["real_minus_placebo"].append(x - p)
            buy, sell = (r["ask0"], r["bid1"]) if r["gap"] > 0 else (1 - r["bid0"], 1 - r["ask1"])
            fees = fee_rate("KXNBAGAME", buy, phase="live") + fee_rate("KXNBAGAME", sell, phase="live")
            v["taker_net"].append(sell - buy - fees)
            if r["tmid0"] is not None and r["total_gap"] != 0:
                v["total_rung"].append(sign(r["total_gap"]) * (r["tmid1"] - r["tmid0"]))
            if r["pre_mid"] is not None:
                v["already_moved_before_quote"].append(sign(r["gap"]) * ((r["bid0"] + r["ask0"]) / 2 - r["pre_mid"]))
        for k, x in v.items():
            per[k][e] = [sum(x) / len(x)]           # one number per game
            n[k] += len(x)
    return {k: dict(interval(per[k]), windows=n[k]) for k in keys if per[k]}


def judge():
    frozen = json.load(open(FIT))
    out = dict(min_gap=frozen["min_gap"], detectable_c=frozen["detectable_c"], judge=score(table("judge"), frozen["min_gap"]))
    pri, pair = out["judge"]["primary"], out["judge"]["real_minus_placebo"]
    if pri["lo_c"] > 0 and pair["lo_c"] > 0:
        out["verdict"] = "pass: arm candidate" if pri["mean_c"] >= 2 else "pass under one round cost: feature for W176.2, no arm"
    else:
        out["verdict"] = "hypothesis closed (W176.3 T4-LINEUP, parked for R&D); leaf = no bet"
    json.dump(out, open(safe_out(HERE / "judge.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"build": build, "fit": fit, "judge": judge}[sys.argv[1]]()
