"""W170.3 — how far does the price move before vs after we hold availability news? EXPLORATORY, read-only, no orders.

Inputs (all free): Muse snapshots (committed), NHL games / box / rosters parquet, hoopR NBA player_box_2027.parquet, nflverse snap_counts_2026.csv,
the local price archive (rung choice only) and Kalshi's public 1-minute candlesticks (every price used in the read; cached in the git-ignored work/ beside this file).

    PYTHONPATH=src python3 12_EXPLORATORY/info_arrival/run_w170_3.py --archive <PRICE_ARCHIVE> --nhl <dir> --nba <parquet> --nfl <csv>
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import random
import statistics
import sys
import time
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.io_jsonl import open_jsonl
from prediction_market_bot.quant import money
from prediction_market_bot.timeparse import parse_ts

LIVE = Path("qualitative_data/archive_vendor/snapshots/live")
API = "https://api.elections.kalshi.com/trade-api/v2"
MAX_SPREAD = 0.10          # a quote wider than this is not a price
CONTRACTS = 100            # fee computed on a 100-lot, per contract, so the centicent round-up does not dominate
ENTRY_LAG_S = 120
OFFSETS_MIN = (-360, -180, -60, -30, -10, 0, 2, 5, 10, 30, 60)   # relative to the publish time of the source
BOOT = 4000

NHL_ABBR = {"Anaheim Ducks": "ANA", "Boston Bruins": "BOS", "Buffalo Sabres": "BUF", "Calgary Flames": "CGY", "Carolina Hurricanes": "CAR",
            "Chicago Blackhawks": "CHI", "Colorado Avalanche": "COL", "Columbus Blue Jackets": "CBJ", "Dallas Stars": "DAL", "Detroit Red Wings": "DET",
            "Edmonton Oilers": "EDM", "Florida Panthers": "FLA", "Los Angeles Kings": "LAK", "Minnesota Wild": "MIN", "Montreal Canadiens": "MTL",
            "Montréal Canadiens": "MTL", "Nashville Predators": "NSH", "New Jersey Devils": "NJD", "New York Islanders": "NYI", "New York Rangers": "NYR",
            "Ottawa Senators": "OTT", "Philadelphia Flyers": "PHI", "Pittsburgh Penguins": "PIT", "San Jose Sharks": "SJS", "Seattle Kraken": "SEA",
            "St. Louis Blues": "STL", "St Louis Blues": "STL", "Tampa Bay Lightning": "TBL", "Toronto Maple Leafs": "TOR", "Utah Mammoth": "UTA", "Utah Hockey Club": "UTA",
            "Vancouver Canucks": "VAN", "Vegas Golden Knights": "VGK", "Washington Capitals": "WSH", "Winnipeg Jets": "WPG"}
# Kalshi ticker codes that differ from the data source's abbreviation (tried after the source code itself).
ALIAS = {"TBL": "TB", "LAK": "LA", "SJS": "SJ", "NJD": "NJ", "WSH": "WAS", "LA": "LAR", "JAX": "JAC", "GS": "GSW", "NO": "NOP", "NY": "NYK",
         "SA": "SAS", "UTAH": "UTA", "WAS": "WSH", "PHO": "PHX"}
PREFIX = {"nhl": "KXNHL", "nba": "KXNBA", "nfl": "KXNFL"}
# the affected player's own prop: first series that lists them. Kalshi lists no NHL goalie prop.
PROP_SERIES = {"nba": ("KXNBAPTS",), "nfl": ("KXNFLPASSYDS", "KXNFLRSHYDS", "KXNFLRECYDS"), "nhl": ()}


def norm(name: str) -> str:
    s = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode().lower()
    s = "".join(c for c in s if c.isalnum() or c == " ")
    return " ".join(w for w in s.split() if w not in ("jr", "sr", "ii", "iii", "iv"))


def rows(sport: str, stem: str):
    out = []
    for f in sorted(glob.glob(str(LIVE / sport / ("%s-*.jsonl" % stem)))):
        for line in open(f):
            r = json.loads(line)
            if r.get("game_id") and r.get("snapshot_at_utc"):
                out.append(r)
    return sorted(out, key=lambda r: parse_ts(r["snapshot_at_utc"]))


def ts(x) -> float:
    return parse_ts(x).timestamp() if x else None


# ── events ────────────────────────────────────────────────────────────────────────────────────────
def nhl_events(src: Path, drop: Counter):
    games = pd.read_parquet(src / "games_2026.parquet")
    box = pd.read_parquet(src / "box_players_2026.parquet")
    ros = pd.read_parquet(src / "rosters_2026.parquet")
    names = {(r.game_id, r.player_id): "%s %s" % (r.first, r.last) for r in ros.itertuples()}
    date = dict(zip(games.game_id, games.game_date_et))
    tid = {}
    for g in games.itertuples():
        tid[g.home_team_id], tid[g.away_team_id] = g.home, g.away
    starts = defaultdict(list)
    for r in box[box.starter == True].itertuples():  # noqa: E712
        starts[tid[r.team_id]].append((date[r.game_id], norm(names.get((r.game_id, r.player_id), ""))))
    start_of = {(g.game_date_et, g.home, g.away): ts(g.start_time_utc) for g in games.itertuples()}
    out, seen = [], set()
    for r in rows("nhl", "goalies"):
        home, away = NHL_ABBR.get(r.get("home_team")), NHL_ABBR.get(r.get("away_team"))
        day = r["game_id"][-10:]
        if day[:2] != "20":  # early captures carry no date in the id: take the Eastern date of the capture
            day = dt.datetime.fromtimestamp(ts(r["snapshot_at_utc"]) - 5 * 3600, dt.timezone.utc).strftime("%Y-%m-%d")
        start = start_of.get((day, home, away))
        if start is None:
            drop["nhl:no_schedule_match"] += 1
            continue
        for side, team, opp in (("home", home, away), ("away", away, home)):
            key = (day, team)
            if key in seen or not r.get(side + "_confirmed") or not r.get(side + "_goalie"):
                continue
            seen.add(key)
            c = Counter(n for d, n in starts[team] if d < day).most_common(2)
            if not c or (len(c) == 2 and c[0][1] == c[1][1]):
                drop["nhl:season_starter_tied_or_unknown"] += 1
                continue
            if norm(r[side + "_goalie"]) == c[0][0]:
                drop["nhl:season_starter_confirmed(no news)"] += 1
                continue
            src_t = (r.get("confirmed_at_utc") or {}).get(side) if isinstance(r.get("confirmed_at_utc"), dict) else None
            out.append({"sport": "nhl", "news": "goalie_not_season_starter", "day": day, "team": team, "opp": opp, "away": away, "home": home,
                        "who": r[side + "_goalie"], "snap": ts(r["snapshot_at_utc"]), "src": ts(src_t or r.get(side + "_confirmed_at_utc")),
                        "start": start, "total_dir": 1})
    return out


def nba_events(path: Path, drop: Counter):
    box = pd.read_parquet(path)
    box["day"] = box.game_date.astype(str).str[:10]
    games = defaultdict(set)
    started, team_of_name = defaultdict(set), {}
    for r in box.itertuples():
        games[r.team_abbreviation].add(r.day)
        if r.starter:
            started[(r.team_abbreviation, r.day)].add(norm(r.athlete_display_name))
    out, seen = [], set()
    for r in rows("nba", "lineups"):
        away, home = r["game_id"].rsplit("-", 3)[0].split("@")
        start = ts(r.get("tipoff_utc"))
        if start is None:
            drop["nba:no_tipoff"] += 1
            continue
        day = dt.datetime.fromtimestamp(start - 6 * 3600, dt.timezone.utc).strftime("%Y-%m-%d")
        for side, team, opp in (("home", home, away), ("away", away, home)):
            code = {"GSW": "GS", "NOP": "NO", "NYK": "NY", "SAS": "SA", "UTA": "UTAH", "WAS": "WSH", "PHX": "PHX"}.get(team, team)
            prior = sorted(d for d in games.get(code, ()) if d < day)[-5:]
            for line in (r.get("out_list") or {}).get(side, []) or []:
                who = norm(line.split(",")[0])
                if (day, team, who) in seen:
                    continue
                seen.add((day, team, who))
                if not prior or who not in started[(code, prior[-1])] or sum(who in started[(code, d)] for d in prior) < 3:
                    drop["nba:out_but_not_a_current_starter(no news)"] += 1
                    continue
                out.append({"sport": "nba", "news": "starter_out", "day": day, "team": team, "opp": opp, "away": away, "home": home,
                            "who": line.split(",")[0], "snap": ts(r["snapshot_at_utc"]), "src": None, "start": start, "total_dir": -1})
    return out


def nfl_events(path: Path, drop: Counter):
    snaps = pd.read_csv(path)
    sched = json.load(open("data/schedules/nfl_2026.json"))["games"]
    full = {"Arizona Cardinals": "ARI", "Atlanta Falcons": "ATL", "Baltimore Ravens": "BAL", "Buffalo Bills": "BUF", "Carolina Panthers": "CAR",
            "Chicago Bears": "CHI", "Cincinnati Bengals": "CIN", "Cleveland Browns": "CLE", "Dallas Cowboys": "DAL", "Denver Broncos": "DEN",
            "Detroit Lions": "DET", "Green Bay Packers": "GB", "Houston Texans": "HOU", "Indianapolis Colts": "IND", "Jacksonville Jaguars": "JAX",
            "Kansas City Chiefs": "KC", "Las Vegas Raiders": "LV", "Los Angeles Chargers": "LAC", "Los Angeles Rams": "LA", "Miami Dolphins": "MIA",
            "Minnesota Vikings": "MIN", "New England Patriots": "NE", "New Orleans Saints": "NO", "New York Giants": "NYG", "New York Jets": "NYJ",
            "Philadelphia Eagles": "PHI", "Pittsburgh Steelers": "PIT", "San Francisco 49ers": "SF", "Seattle Seahawks": "SEA",
            "Tampa Bay Buccaneers": "TB", "Tennessee Titans": "TEN", "Washington Commanders": "WAS"}
    out, seen = [], set()
    for r in rows("nfl", "inactives"):
        home, away = full.get(r.get("home_team")), full.get(r.get("away_team"))
        day = r["game_id"].split(" ")[1]
        g = next((g for g in sched if g["gameday"] == day and g["home"] == home and g["away"] == away), None)
        if g is None:
            drop["nfl:no_schedule_match"] += 1
            continue
        start = ts("%sT%s:00-05:00" % (day, g["gametime"]))
        for side, team, opp in (("home", home, away), ("away", away, home)):
            t = snaps[(snaps.team == team) & (snaps.week < g["week"])]
            weeks = sorted(t.week.unique())[-3:]
            for who in r.get(side + "_inactives") or []:
                if (day, team, who) in seen:
                    continue
                seen.add((day, team, who))
                p = t[(t.week.isin(weeks)) & (t.player.map(norm) == norm(who))]
                off, dfn = (p.offense_pct.mean(), p.defense_pct.mean()) if len(p) else (0.0, 0.0)
                if not len(p) or p.week.max() != weeks[-1] or max(off, dfn) < 0.5:
                    drop["nfl:inactive_not_a_current_starter(no news)"] += 1
                    continue
                out.append({"sport": "nfl", "news": "starter_inactive", "day": day, "team": team, "opp": opp, "away": away, "home": home, "who": who,
                            "snap": ts(r["snapshot_at_utc"]), "src": ts(r.get("announced_at_utc")), "start": start, "total_dir": -1 if off >= dfn else 1})
    return out


def one_per_team_game(evs):
    best = {}
    for e in sorted(evs, key=lambda e: e["snap"]):
        k = (e["sport"], e["day"], e["team"])
        if k in best:
            best[k]["n_players"] += 1
        else:
            best[k] = dict(e, n_players=1)
    return list(best.values())


# ── markets ───────────────────────────────────────────────────────────────────────────────────────
def codes(c):
    return [c] + ([ALIAS[c]] if c in ALIAS else [])


def event_suffixes(e):
    start = dt.datetime.fromtimestamp(e["start"], dt.timezone.utc) - dt.timedelta(hours=8)
    d = start.strftime("%y%b%d").upper()
    return {d + a + h: (a, h) for a in codes(e["away"]) for h in codes(e["home"])}


def load_archive(archive: Path, events):
    """(event_ticker -> ticker -> [(ts, bid, ask)]) for the game families of the affected games, the event day and the day before."""
    want, days = set(), set()
    for e in events:
        for suf in event_suffixes(e):
            want.update("%s%s-%s" % (PREFIX[e["sport"]], fam, suf) for fam in ("GAME", "SPREAD", "TOTAL"))
            want.update("%s-%s" % (series, suf) for series in PROP_SERIES[e["sport"]])
        d = dt.datetime.fromtimestamp(e["snap"], dt.timezone.utc).date()
        days.update(str(d - dt.timedelta(days=i)) for i in (0, 1))
    out = defaultdict(lambda: defaultdict(list))
    for day in sorted(days):
        path = archive / ("prices_%s.jsonl" % day)
        if not (path.exists() or path.with_suffix(".jsonl.gz").exists()):
            continue
        with open_jsonl(path) as fh:
            for line in fh:
                if not any(k in line for k in ("GAME", "SPREAD", "TOTAL", "PTS", "YDS")):
                    continue
                r = json.loads(line)
                if r.get("event_ticker") in want:
                    out[r["event_ticker"]][r["ticker"]].append((ts(r["run_ts"]), float(r["yes_bid"]), float(r["yes_ask"])))
    return out


def pick_markets(e, book, drop: Counter):
    """[(family, ticker, sign)] — sign +1 when the news raises YES. One moneyline, one spread rung, one total rung per event."""
    out = []
    for suf, (a, h) in event_suffixes(e).items():
        series = PREFIX[e["sport"]]
        ev = {f: "%s%s-%s" % (series, f, suf) for f in ("GAME", "SPREAD", "TOTAL")}
        if not any(k in book for k in ev.values()):
            continue
        team = h if e["team"] == e["home"] else a
        ml = "%s-%s" % (ev["GAME"], team)
        if ml in book.get(ev["GAME"], {}):
            out.append(("moneyline", ml, -1))
        for fam, key in (("spread", "SPREAD"), ("total", "TOTAL")):
            best = None
            for t, q in book.get(ev[key], {}).items():
                prior = [x for x in q if x[0] <= e["snap"] - 3600 and x[2] - x[1] <= MAX_SPREAD]
                if not prior:
                    continue
                dist = abs((prior[-1][1] + prior[-1][2]) / 2 - 0.5)
                if best is None or dist < best[0]:
                    best = (dist, t)
            if best is None:
                drop["%s:no_%s_rung_priced_before_snapshot" % (e["sport"], fam)] += 1
                continue
            sign = e["total_dir"] if fam == "total" else (-1 if best[1].rsplit("-", 1)[1].startswith(team) else 1)
            out.append((fam, best[1], sign))
        break
    if not out:
        drop["%s:no_kalshi_event_match" % e["sport"]] += 1
    return out


def pick_prop(e, book, drop: Counter):
    """[("player_prop", ticker, -1)] — the news player's own main rung as of snapshot-1h; the news (not playing) lowers YES."""
    words = norm(e["who"]).split()
    want = words[0][0].upper() + "".join(words[1:]).upper()
    for series in PROP_SERIES[e["sport"]]:
        for suf, (a, h) in event_suffixes(e).items():
            team = h if e["team"] == e["home"] else a
            best = None
            for t, q in book.get("%s-%s" % (series, suf), {}).items():
                code = t.split("-")[2]
                if not code.startswith(team) or code[len(team):].rstrip("0123456789") != want:
                    continue
                prior = [x for x in q if x[0] <= e["snap"] - 3600 and x[2] - x[1] <= MAX_SPREAD]
                if prior:
                    dist = abs((prior[-1][1] + prior[-1][2]) / 2 - 0.5)
                    if best is None or dist < best[0]:
                        best = (dist, t)
            if best:
                return [("player_prop", best[1], -1)]
    if PROP_SERIES[e["sport"]]:
        drop["%s:player_prop:none_priced_before_snapshot" % e["sport"]] += 1
    return []


def candles(cache: Path, ticker: str, start: float, end: float):
    f = cache / ("%s_%d_%d.json" % (ticker, start, end))
    if not f.exists():
        url = "%s/series/%s/markets/%s/candlesticks?start_ts=%d&end_ts=%d&period_interval=1" % (API, ticker.split("-")[0], ticker, start, end)
        for attempt in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=30) as resp:
                    safe_out(f).write_bytes(resp.read())
                break
            except Exception as exc:  # noqa: BLE001
                if getattr(exc, "code", None) == 404:
                    safe_out(f).write_text('{"candlesticks": [], "http": 404}')
                    break
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        time.sleep(0.25)
    out = []
    for c in json.loads(f.read_text()).get("candlesticks") or []:
        b, a = (c.get("yes_bid") or {}).get("close_dollars"), (c.get("yes_ask") or {}).get("close_dollars")
        if b is not None and a is not None:
            out.append((c["end_period_ts"], float(b), float(a)))
    return sorted(out)


def quote(q, t):
    """Latest (bid, ask) at or before t, or None when there is none or it is wider than MAX_SPREAD."""
    last = None
    for x in q:
        if x[0] > t:
            break
        last = x
    if last is None or last[1] <= 0 or last[2] >= 1 or last[2] - last[1] > MAX_SPREAD:
        return None
    return last[1], last[2]


def mid(q, t):
    x = quote(q, t)
    return None if x is None else (x[0] + x[1]) / 2


def measure(e, fam, ticker, sign, q, drop: Counter):
    start = e["start"] - 60
    m0, m1 = mid(q, e["snap"] - 6 * 3600), mid(q, start)
    if m0 is None or m1 is None:
        drop["%s:%s:no_tight_quote_at_snap-6h_or_start" % (e["sport"], fam)] += 1
        return None
    row = {"sport": e["sport"], "news": e["news"], "family": fam, "ticker": ticker, "game": "%s|%s|%s|%s" % (e["sport"], e["day"], e["away"], e["home"]),
           "who": e["who"], "sign": sign, "start": e["start"], "snap": e["snap"], "src": e["src"], "late": e["snap"] + ENTRY_LAG_S >= start, "lead_min": (e["start"] - e["snap"]) / 60, "total": sign * (m1 - m0) * 100}
    ms = mid(q, min(e["snap"], start))
    if ms is not None:
        row["before"], row["after"] = sign * (ms - m0) * 100, sign * (m1 - ms) * 100
    m30 = mid(q, min(e["snap"] + 1800, start))
    if ms is not None and m30 is not None:
        row["plus30"] = sign * (m30 - ms) * 100
    if not row["late"]:
        x, z = quote(q, e["snap"] + ENTRY_LAG_S), quote(q, start)
        if x is not None and z is not None:
            buy = x[1] if sign > 0 else 1 - x[0]
            exit_mid = (z[0] + z[1]) / 2 if sign > 0 else 1 - (z[0] + z[1]) / 2
            exit_bid = z[0] if sign > 0 else 1 - z[1]
            fee_in = money.fee(ticker.split("-")[0], buy, CONTRACTS, "taker") / CONTRACTS
            fee_out = money.fee(ticker.split("-")[0], min(max(exit_bid, 0.01), 0.99), CONTRACTS, "taker") / CONTRACTS
            row["net_mark"] = (exit_mid - buy - fee_in) * 100
            row["net_round_trip"] = (exit_bid - buy - fee_in - fee_out) * 100
    if e["src"]:
        row["snap_minus_src_min"] = (e["snap"] - e["src"]) / 60
        base = mid(q, e["src"] - 6 * 3600)
        if base is not None:
            row["path"] = {}
            for off in OFFSETS_MIN:
                t = e["src"] + off * 60
                v = mid(q, t) if t <= start else None
                if v is not None:
                    row["path"][off] = sign * (v - base) * 100
            row["path"]["start"] = sign * (m1 - base) * 100
    if row["total"] >= 2:                      # half-way time of a move that went the news way
        for t, b, a in q:
            if e["snap"] - 6 * 3600 < t <= start and a - b <= MAX_SPREAD and sign * ((a + b) / 2 - m0) * 100 >= row["total"] / 2:
                row["half_min_before_snap"] = (e["snap"] - t) / 60
                break
    return row


# ── statistics ────────────────────────────────────────────────────────────────────────────────────
def boot(data, fn, rng):
    """Point estimate, 95% interval and two-sided p (share of resamples across zero), resampling games."""
    by = defaultdict(list)
    for r in data:
        by[r["game"]].append(r)
    g = list(by)
    point = fn(data)
    if len(g) < 5:
        return point, None, None, None
    draws = []
    for _ in range(BOOT):
        v = fn([r for k in (rng.choice(g) for _ in g) for r in by[k]])
        if v is not None:
            draws.append(v)
    draws.sort()
    p = 2 * min(sum(d <= 0 for d in draws), sum(d >= 0 for d in draws)) / len(draws)
    return point, draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))], max(min(p, 1.0), 1 / len(draws))


def mean_of(k):
    return lambda d: sum(r[k] for r in d) / len(d) if d else None


def share(d):
    tot = sum(r["total"] for r in d)
    return None if tot <= 0 else sum(r["before"] for r in d) / tot


def bh(ps, q=0.05):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    k = max([rank for rank, i in enumerate(order, 1) if ps[i] <= q * rank / len(ps)], default=0)
    return set(order[:k])


def fmt(x):
    if x[0] is None:
        return "n/a"
    return "%+.2f" % x[0] + ("" if x[1] is None else " [%+.2f, %+.2f] p=%.3f" % (x[1], x[2], x[3]))


def report(rows_, rng):
    cells = defaultdict(list)
    for r in rows_:
        cells[(r["sport"], r["news"], r["family"])].append(r)
    tests = []
    for key in sorted(cells):
        d = cells[key]
        b = [r for r in d if "before" in r and not r["late"]]
        t = [r for r in d if "net_mark" in r]
        print("\n## %s / %s / %s — %d events, %d games, %d arrived after start" %
              (key + (len(d), len({r["game"] for r in d}), sum(r["late"] for r in d))))
        if b:
            print("  cents, signed toward the news (n=%d, games=%d)" % (len(b), len({r["game"] for r in b})))
            print("    total  snap-6h→start : %s" % fmt(boot(b, mean_of("total"), rng)))
            print("    before snap          : %s" % fmt(boot(b, mean_of("before"), rng)))
            print("    after  snap          : %s" % fmt(boot(b, mean_of("after"), rng)))
            p30 = [r for r in b if "plus30" in r]
            print("    snap→snap+30m        : %s" % fmt(boot(p30, mean_of("plus30"), rng)))
            print("    share before (ratio) : %s" % fmt(boot(b, share, rng)))
            print("    |total move| mean %.2f, |after| mean %.2f; lead to start median %.0f min" %
                  (statistics.mean(abs(r["total"]) for r in b), statistics.mean(abs(r["after"]) for r in b), statistics.median(r["lead_min"] for r in b)))
        if t:
            nm, rt = boot(t, mean_of("net_mark"), rng), boot(t, mean_of("net_round_trip"), rng)
            print("    net, mid mark  (n=%d) : %s" % (len(t), fmt(nm)))
            print("    net, round trip      : %s" % fmt(rt))
            if nm[3] is not None:
                tests.append((key, nm))
        one = [r for r in b if not r["two_sided"]]
        if one:
            print("    one-sided games only (n=%d): total %s | after %s" %
                  (len(one), fmt(boot(one, mean_of("total"), rng)), fmt(boot(one, mean_of("after"), rng))))
        h = [r["half_min_before_snap"] for r in d if "half_min_before_snap" in r and not r["late"]]
        if h:
            qs = statistics.quantiles(h, n=4) if len(h) > 1 else [h[0]] * 3
            print("    half of the move done this many minutes before snap (moves ≥2c, n=%d): median %.0f, IQR %.0f..%.0f; already done at snap in %d/%d" %
                  (len(h), qs[1], qs[0], qs[2], sum(x > 0 for x in h), len(h)))
        s = [r["snap_minus_src_min"] for r in d if "snap_minus_src_min" in r]
        if s:
            print("    snapshot lag behind the source's publish time: median %.0f min (n=%d)" % (statistics.median(s), len(s)))
        p = [r for r in d if "path" in r]
        if p:
            line = []
            for off in OFFSETS_MIN + ("start",):
                v = [r["path"][off] for r in p if off in r["path"]]
                if len(v) >= 5:
                    line.append("%s:%+.2f(n=%d)" % (off, sum(v) / len(v), len(v)))
            print("    mean path vs source publish time (min:cents from src-6h): " + "  ".join(line))
    passed = bh([x[1][3] for x in tests]) if tests else set()
    print("\n## BH (q=0.05) over %d takeable-net tests (mid mark)" % len(tests))
    for i, (key, x) in enumerate(tests):
        print("  %s %s  %s" % ("PASS" if i in passed and x[0] > 0 else ("PASS-NEGATIVE" if i in passed else "fail"), "/".join(key), fmt(x)))


def main():
    ap = argparse.ArgumentParser()
    for a in ("archive", "nhl", "nba", "nfl"):
        ap.add_argument("--" + a, type=Path, required=True)
    args = ap.parse_args()
    work = safe_out("info_arrival/work")
    cache = work / "candles"
    cache.mkdir(parents=True, exist_ok=True)
    drop: Counter = Counter()
    raw = nhl_events(args.nhl, drop) + nba_events(args.nba, drop) + nfl_events(args.nfl, drop)
    events = one_per_team_game(raw)
    print("events: player-level %s; team-game %s" % (dict(Counter(e["sport"] for e in raw)), dict(Counter(e["sport"] for e in events))))
    book = load_archive(args.archive, events)
    out = []
    teams = {(e["sport"], e["day"], e["team"]) for e in events}
    players = list({(e["sport"], e["day"], e["team"], norm(e["who"])): e for e in raw}.values())
    jobs = [(e, pick_markets(e, book, drop)) for e in events] + [(e, pick_prop(e, book, drop)) for e in players]
    for e, picks in jobs:
        for fam, ticker, sign in picks:
            anchor = e["src"] or e["snap"]
            a, b = int(min(anchor, e["snap"]) - 12 * 3600), int(e["start"])
            if b - a > 4900 * 60:
                a = b - 4900 * 60
            r = measure(e, fam, ticker, sign, candles(cache, ticker, a, b), drop)
            if r:
                r["two_sided"] = (e["sport"], e["day"], e["opp"]) in teams
                out.append(r)
    safe_out(work / "rows.json").write_text(json.dumps(out))
    print("drops:", json.dumps(dict(sorted(drop.items())), indent=1))
    report(out, random.Random(1703))


if __name__ == "__main__":
    main()
