"""W161.2 item 4, step 1: COVERAGE of the acceptance population, per sport and family. Report only.

Population: admissible games (tip before FLOOR = 2026-11-06T01:03Z, GG-2075) whose PRICE_ARCHIVE has, at decision = tip - 1 h
(``quotes.quotes_at``, max_age 5400 s), a moneyline (>= 1 ticker), a main spread and a main total (two-sided) AND at least one held-out
leg: a second spread / total line, or a team total. No outcome is read here.
Run: PYTHONPATH=src python3 12_EXPLORATORY/board_anchor/coverage.py <PRICE_ARCHIVE dir> [--out json]
"""
import argparse, glob, json, os, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot import io_jsonl
from prediction_market_bot.board_draws import anchor as A, legs as L, quotes as Q

FLOOR = "2026-11-06T01:03:00Z"
ET = ZoneInfo("America/New_York")
ALIAS = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def nba_games(repo):
    d = json.load(open(os.path.join(repo, "data/reference/nba_schedule_2026_27.json")))
    out = []
    for date, home, away, tip in d["games"]:
        h, a = ALIAS.get(home, home), ALIAS.get(away, away)
        dt = datetime.strptime(date, "%Y-%m-%d")
        out.append(dict(sport="nba", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{a}{h}", tip=tip.replace("Z", ":00Z")))
    return out


def nfl_games(repo):
    d = json.load(open(os.path.join(repo, "data/schedules/nfl_2026.json")))
    out = []
    for g in d["games"]:
        dt = datetime.strptime(g["gameday"], "%Y-%m-%d")
        hh, mm = map(int, g["gametime"].split(":"))
        tip = datetime(dt.year, dt.month, dt.day, hh, mm, tzinfo=ET).astimezone(timezone.utc)
        out.append(dict(sport="nfl", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{g['away']}{g['home']}", tip=tip.strftime("%Y-%m-%dT%H:%M:%SZ")))
    return out


def event_tickers(root, lo, hi):
    ev = defaultdict(set)
    for f in io_jsonl.glob_files(os.path.join(root, "prices_*.jsonl")):
        if not (lo <= f[-16:-6] <= hi):
            continue
        for line in io_jsonl.open_jsonl(f):
            m = re.match(r'\{"run_ts": "[^"]+", "series_ticker": "(KX(?:NBA|NFL|NHL)[A-Z]*)", "ticker": "([^"]+)"', line)
            if m:
                ev[m.group(2).split("-")[1]].add(m.group(2))
    return ev


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--repo", default=os.path.join(os.path.dirname(__file__), "..", ".."))
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    games = sorted((g for g in nba_games(a.repo) + nfl_games(a.repo) if g["tip"] < FLOOR), key=lambda g: g["tip"])   # W165.3: by day, so the day cache below can be dropped
    last_day = None
    ev = event_tickers(a.root, "2026-09-01", "2026-11-07")
    res = defaultdict(lambda: Counter())
    admitted = []
    for g in games:
        s = g["sport"]
        tick = ev.get(g["suffix"], set())
        res[s]["scheduled_pre_floor_with_any_archive_ticker" if tick else "scheduled_pre_floor_no_archive"] += 1
        if not tick:
            continue
        dec = (datetime.fromisoformat(g["tip"].replace("Z", "+00:00")) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        if dec[:10] != last_day:       # W165.3 (GG-2161): quotes._DAY_CACHE holds each parsed ~100 MB archive day; unsorted + never cleared it held every day
            Q.clear_cache()            # of the run and the box's 400 MB scope killed it silently (board_anchor_accept_nba / _nfl exit 255, no output)
            last_day = dec[:10]
        qs = Q.quotes_at(sorted(tick), dec, max_age_s=Q.DEFAULT_MAX_AGE_S, root=a.root)
        m = A.select_main(qs)
        kinds = Counter()
        for q in qs:
            l = L.parse_ticker(q.ticker)
            if l.period is None and l.kind:
                kinds[l.kind] += 1
        has3 = bool(m["ml"]) and bool(m["spread"]) and bool(m["total"])
        held = {"alt_spread": kinds["spread"] - len(m["spread"]), "alt_total": kinds["total"] - len(m["total"]), "team_total": kinds["team_total"]}
        res[s]["quotes_at_tip-1h_all_three_main"] += has3
        if has3:
            for k, v in held.items():
                res[s][f"  with_held_out_{k}"] += v > 0
            if any(v > 0 for v in held.values()):
                res[s]["ADMISSIBLE (3 main + >=1 held-out leg)"] += 1
                admitted.append(dict(g, decision=dec, tickers=sorted(tick), n_alt_spread=held["alt_spread"], n_alt_total=held["alt_total"], n_team_total=held["team_total"]))
    for s, c in res.items():
        print(s, dict(c))
    if a.out:
        json.dump(dict(floor=FLOOR, counts={s: dict(c) for s, c in res.items()}, games=admitted), open(safe_out(a.out), "w"), indent=1)



if __name__ == "__main__":
    main()
