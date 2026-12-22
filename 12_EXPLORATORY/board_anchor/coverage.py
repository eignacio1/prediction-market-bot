"""W161.2 item 4, step 1: COVERAGE of the acceptance population, per sport and family. Report only.

Population: admissible games (tip before FLOOR = 2026-11-06T01:03Z, GG-2075) whose PRICE_ARCHIVE has, at decision = tip - 1 h
(``quotes.quotes_at``, max_age 5400 s), a moneyline (>= 1 ticker), a main spread and a main total (two-sided) AND at least one held-out
leg: a second spread / total line, or a team total. No outcome is read here.
Run: PYTHONPATH=src python3 12_EXPLORATORY/board_anchor/coverage.py <PRICE_ARCHIVE dir> [--out json]

W166.5: ``--sport nhl`` enumerates the NHL population instead (box only: the tips come from the NHL event store's schedule, ``tip_for``, not the old
7 pm ET proxy). The population is every archived NHL event whose tip is before ``NHL_CAP`` (2026-12-14T00:00Z: H-POOLED-1's NHL_PUCK_LINE x MODEL_FADE
positions start there, so no game that can be one of them is read) and that the schedule can time; a game with no tip is a counted skip, never a guess.
The quote check (3 main lines + a held-out leg) runs inside ``acceptance.py`` for NHL (``admit_in_loop``), one archive day at a time, BEFORE any
settlement is read, so the archive is walked once, not twice, under the box's 900 s limit.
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
NHL_CAP = "2026-12-14T00:00:00Z"
NHL_SERIES = ("KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL", "KXNHLTEAMTOTAL")       # the four the archive cron writes for NHL game lines; period / player series have no archived quotes to score against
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


def event_tickers(root, lo, hi, series=None):
    ev = defaultdict(set)
    for f in io_jsonl.glob_files(os.path.join(root, "prices_*.jsonl")):
        if not (lo <= f[-16:-6] <= hi):
            continue
        for line in io_jsonl.open_jsonl(f):
            if series is not None and '"KXNHL' not in line:          # cheap substring first: most archive lines are other sports
                continue
            m = re.match(r'\{"run_ts": "[^"]+", "series_ticker": "(KX(?:NBA|NFL|NHL)[A-Z]*)", "ticker": "([^"]+)"', line)
            if m and (series is None or m.group(1) in series):
                ev[m.group(2).split("-")[1]].add(m.group(2))
    return ev


def nhl_games(events, tip_for, cap=NHL_CAP):
    """(games, skips): one dict per archived NHL event the schedule can time and that tips before ``NHL_CAP``. ``tip_for(Game) -> datetime | None``."""
    from prediction_market_bot.board_draws import producers as PR
    out, skips = [], Counter()
    for sfx in sorted(events):
        try:
            g = PR.parse_game("nhl", sfx)
        except PR.ProducerSkip as e:
            skips[e.reason] += 1
            continue
        tip = tip_for(g)
        if tip is None:
            skips["no_tip"] += 1
            continue
        t = PR.utc(tip).strftime("%Y-%m-%dT%H:%M:%SZ")
        if t >= cap:
            skips["at_or_after_cap"] += 1
            continue
        out.append(dict(sport="nhl", suffix=sfx, tip=t))
    return out, skips


def main_nhl(a, nhl_tip_for):
    """NHL enumeration (see the module docstring). Writes ``floor`` = the cap so ``acceptance.py``'s ``tip < floor`` assertion is the cap check."""
    if nhl_tip_for is None:
        from prediction_market_bot.board_draws.box_sources import NhlBoxSource
        nhl_tip_for = NhlBoxSource().tip_for
    cap = a.hi or NHL_CAP
    ev = event_tickers(a.root, "2026-09-25", cap[:10], series=NHL_SERIES)
    games, skips = nhl_games(ev, nhl_tip_for, cap)
    for g in games:
        g["decision"] = (datetime.fromisoformat(g["tip"].replace("Z", "+00:00")) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        g["tickers"] = sorted(ev[g["suffix"]])
    games.sort(key=lambda g: g["decision"])
    counts = {"nhl": {"archived_events": len(ev), "timed_before_cap": len(games), **{f"skipped_{k}": v for k, v in skips.items()}}}
    print("nhl", counts["nhl"])
    if a.out:
        json.dump(dict(floor=cap, admit_in_loop=True, counts=counts, games=games), open(safe_out(a.out), "w"), indent=1)


def main(argv=None, nhl_tip_for=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--repo", default=os.path.join(os.path.dirname(__file__), "..", ".."))
    ap.add_argument("--out")
    ap.add_argument("--sport", choices=["nhl"], help="nhl: the NHL population (box only); omitted: NBA + NFL as in W161.2")
    ap.add_argument("--hi", help="W167.4: admit games tipping before this ISO time (default: the pre-floor population). The caller seals frozen-test families with acceptance.py --spread-cap")
    a = ap.parse_args(argv)
    if a.sport == "nhl":
        return main_nhl(a, nhl_tip_for)
    hi = a.hi or FLOOR
    games = sorted((g for g in nba_games(a.repo) + nfl_games(a.repo) if g["tip"] < hi), key=lambda g: g["tip"])   # W165.3: by day, so the day cache below can be dropped
    last_day = None
    ev = event_tickers(a.root, "2026-09-01", hi[:10] if a.hi else "2026-11-07")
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
        json.dump(dict(floor=hi, counts={s: dict(c) for s, c in res.items()}, games=admitted), open(safe_out(a.out), "w"), indent=1)



if __name__ == "__main__":
    main()
