"""W185.3 step 2 (SPEC "Which strike", "Sample"): football, hockey and NBA total markets of 2025-26, one strike chosen from earlier
games only, and its 1-minute candles from start-5h to start-30m. Raw is saved per game, so a stopped pull resumes. Never reads the
game's own box row to choose anything.
    python3.11 pull.py --raw <dir inside 12_EXPLORATORY holding listing_<SERIES>.json.gz> --stores <main checkout>/exp_output --nba <NBA_EVENTS/raw>
The 2026-12-28 pull was saved to <main checkout>/exp_output/RESTING_EVERYWHERE_185/raw (before the write fence was applied here)."""
from __future__ import annotations

import argparse
import gzip
import json
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "nba_shot_matchup"), str(HERE.parent)]
import run as R  # noqa: E402  (norm_name, tip_table, TYPES)
from _fence import safe_out  # noqa: E402

API = "https://api.elections.kalshi.com/trade-api/v2/"
SEED, BUDGET, MIN_GAMES, NHL_PLAYERS, GAP = 20261228, 25000, 3, 6, 0.27
NFL = {"KXNFLRECYDS": "receiving_yards", "KXNFLRSHYDS": "rushing_yards", "KXNFLPASSYDS": "passing_yards",
       "KXNFLREC": "receptions", "KXNFLANYTD": "td"}
NHL = {"KXNHLPTS": "points", "KXNHLGOAL": "goals", "KXNHLAST": "assists"}
NBA = ("KXNBATOTAL", "KXNBATEAMTOTAL")
ALIAS = {"JAC": "JAX", "LAR": "LA", "NJ": "NJD", "TB": "TBL", "LA": "LAK", "SJ": "SJS"}
# Kalshi's spelling -> the box score's, found by listing the names that matched nobody (2026-12-28), before any candle was read.
NAMES = {"kenneth gainwell": "kenny gainwell", "hollywood brown": "marquise brown", "joshua palmer": "josh palmer",
         "thomas novak": "tommy novak", "nicholas robertson": "nick robertson", "yegor chinakhov": "egor chinakhov",
         "freddy gaudreau": "frederick gaudreau", "vincent hinostroza": "vinnie hinostroza"}
calls, last = 0, 0.0


def get(path: str) -> dict:
    global calls, last
    wait = 5
    for _ in range(9):
        time.sleep(max(0.0, GAP - (time.time() - last)))
        last, calls = time.time(), calls + 1
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": "pm-research"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                return {"error": e.code}
        except (OSError, ValueError):
            pass
        time.sleep(wait)                      # GG-2208: wait and ask again, never drop
        wait = min(wait * 2, 90)
    raise SystemExit(f"gave up on {path}")    # resumable: nothing half-written


def num(d, k="close"):
    v = (d or {}).get(k)
    return None if v is None else float(v)


def candles(ticker: str, start: int) -> list:
    res = get(f"historical/markets/{ticker}/candlesticks?start_ts={start - 18000}&end_ts={start - 1800}&period_interval=1")
    if "error" in res and res["error"] != 404:
        raise SystemExit(f"candles {ticker}: {res['error']}")
    return [[c["end_period_ts"], num(c.get("yes_bid")), num(c.get("yes_ask")), num(c.get("price"), "low"),
             num(c.get("price"), "high"), float(c.get("volume") or 0)] for c in res.get("candlesticks", [])]


def events(raw: Path, series: str) -> dict:
    out: dict = {}
    for m in json.loads(gzip.open(raw / f"listing_{series}.json.gz", "rt").read()):
        tail = m["event_ticker"].split("-")[1]
        if pd.to_datetime(tail[:7], format="%y%b%d") < pd.Timestamp("2026-08-01"):     # 2025-26 only
            out.setdefault(tail, []).append(m)
    return out


def match(tail: str, table: dict) -> dict | None:
    """Event suffix 25OCT06KCJAC to the game keyed (date, away, home), allowing Kalshi's team codes."""
    day, x = pd.to_datetime(tail[:7], format="%y%b%d").strftime("%Y-%m-%d"), tail[7:]
    for i in (2, 3, 4):
        a, h = x[:i], x[i:]
        for aa in (a, ALIAS.get(a, a)):
            for hh in (h, ALIAS.get(h, h)):
                if (day, aa, hh) in table:
                    return table[(day, aa, hh)]
    return None


def nfl_games(stores: Path):
    d = stores / "NFL" / "w179_6_nflverse"
    g = pd.read_csv(d / "games.csv", low_memory=False)
    g = g[(g.season == 2025) & g.home_score.notna()]
    table = {}
    for r in g.itertuples():
        start = int(pd.Timestamp(f"{r.gameday} {r.gametime}", tz="America/New_York").timestamp())
        table[(r.gameday, r.away_team, r.home_team)] = {"sport": "NFL", "gid": r.game_id, "date": r.gameday, "start": start,
                                                        "home": r.home_team, "away": r.away_team}
    s = pd.read_csv(d / "stats_player_week_2025.csv", low_memory=False)
    s["td"] = sum(s[c].fillna(0) for c in ("rushing_tds", "receiving_tds", "special_teams_tds", "def_tds", "fumble_recovery_tds"))
    s = s.merge(g[["game_id", "gameday"]], on="game_id")
    s["key"] = s.player_display_name.map(R.norm_name)
    return table, s.rename(columns={"gameday": "date"})


def nhl_games(stores: Path):
    d = stores / "NHL_EVENTS"
    g = pd.read_parquet(d / "games_2025.parquet")
    table = {}
    for r in g.itertuples():
        table[(r.game_date_et, r.away, r.home)] = {"sport": "NHL", "gid": str(r.game_id), "date": r.game_date_et,
                                                   "start": int(pd.Timestamp(r.start_time_utc).timestamp()),
                                                   "home": r.home, "away": r.away, "hid": r.home_team_id, "aid": r.away_team_id}
    ro = pd.read_parquet(d / "rosters_2025.parquet").drop_duplicates("player_id", keep="last")
    names = {r.player_id: R.norm_name(f"{r.first} {r.last}") for r in ro.itertuples()}
    b = pd.read_parquet(d / "box_players_2025.parquet")
    b = b[b.toi_s > 0].merge(g[["game_id", "game_date_et"]], on="game_id")
    b["points"] = b.goals + b.assists
    b["key"] = b.player_id.map(names)
    return table, b.rename(columns={"game_date_et": "date"})


def nba_games(nba: Path):
    def rd(t, pat):
        return pd.concat([pd.read_parquet(f) for f in sorted((nba / t).glob(pat))], ignore_index=True)

    s = rd("schedule", "schedule_2026.parquet")
    s["game_id"] = s.game_id.astype(str)
    s = s[s.season_type.isin(R.TYPES)].drop_duplicates("game_id").copy()
    s["date"] = s.game_date.astype(str).str[:10]
    tips = R.tip_table(s, rd("espn_schedule", "*.parquet"))
    if "game_id" in tips.columns:
        tips = tips.drop_duplicates("game_id").set_index("game_id")
    table = {}
    for r in s.itertuples():
        if r.game_id not in tips.index:
            continue
        table[(r.date, r.away_team_abbreviation, r.home_team_abbreviation)] = {
            "sport": "NBA", "gid": r.game_id, "date": r.date, "start": int(tips.loc[r.game_id].tip_earliest.timestamp()),
            "home": r.home_team_abbreviation, "away": r.away_team_abbreviation}
    return table, s


def earlier_mean(h: pd.DataFrame, col: str):
    return (float(h[col].mean()), len(h)) if len(h) >= MIN_GAMES else (None, len(h))


def strike(m: dict) -> float:
    """floor_strike; the "anytime" markets of hockey goals and football touchdowns carry none and pay on 1 or more."""
    return .5 if m.get("floor_strike") is None else float(m["floor_strike"])


def nearest(markets: list, mean: float) -> dict:
    """Strike nearest the earlier-games mean; ties take the lower strike. strike + .5 is the N of "N+"."""
    return min(markets, key=lambda m: (abs(strike(m) + .5 - mean), strike(m), m["ticker"]))


def row(series: str, m: dict, who: str, mean, n) -> dict:
    v = m.get("settlement_value_dollars")
    return {"series": series, "ticker": m["ticker"], "who": who, "strike": strike(m), "mean": mean, "n": n,
            "settle": None if v in (None, "") else float(v), "volume_fp": float(m.get("volume_fp") or 0)}


def by_player(markets: list) -> dict:
    out: dict = {}
    for m in markets:
        key = R.norm_name(m["yes_sub_title"].split(":")[0])
        out.setdefault(NAMES.get(key, key), []).append(m)
    return out


def pick_players(series, col, markets, hist, game, team_ok, miss) -> list:
    out = []
    for key, ms in sorted(by_player(markets).items()):
        h = hist[(hist.key == key) & (hist.date < game["date"])]
        if h.empty:
            miss[series] = miss.get(series, 0) + 1
            continue
        if not team_ok(h.sort_values("date")):
            continue
        mean, n = earlier_mean(h, col)
        if mean is None:
            continue
        out.append(row(series, nearest(ms, .5 if col == "td" else mean), key, mean, n))     # touchdowns: the 1+ market
    return out


def plan_nfl(raw, stores, miss) -> list:
    table, s = nfl_games(stores)
    ev = {k: events(raw, k) for k in NFL}
    out = []
    for tail in sorted(set().union(*ev.values())):
        g = match(tail, table)
        if g is None:
            miss["nfl_unmatched"] = miss.get("nfl_unmatched", 0) + 1
            continue
        teams = {g["home"], g["away"]}
        rows = []
        for series, col in NFL.items():
            rows += pick_players(series, col, ev[series].get(tail, []), s, g, lambda h: h.team.iloc[-1] in teams, miss)
        out.append({"tail": tail, "game": g, "rows": rows})
    return out


def plan_nba(raw, nba, miss) -> list:
    table, s = nba_games(nba)
    ev = {k: events(raw, k) for k in NBA}
    out = []
    for tail in sorted(set().union(*ev.values())):
        g = match(tail, table)
        if g is None:
            miss["nba_unmatched"] = miss.get("nba_unmatched", 0) + 1
            continue
        before = s[s.date < g["date"]]
        hist, totals = {}, {}
        for t in (g["home"], g["away"]):
            h, a = before[before.home_team_abbreviation == t], before[before.away_team_abbreviation == t]
            hist[t] = pd.concat([h.home_pts, a.away_pts]).astype(float)
            totals[t] = pd.concat([h.home_pts + h.away_pts, a.home_pts + a.away_pts]).astype(float)
        rows = []
        ms = ev["KXNBATOTAL"].get(tail, [])
        if ms and all(len(v) >= MIN_GAMES for v in totals.values()):
            mean = float(sum(v.mean() for v in totals.values()) / 2)
            rows.append(row("KXNBATOTAL", nearest(ms, mean), "game", mean, min(len(v) for v in totals.values())))
        for t in (g["away"], g["home"]):
            ms = [m for m in ev["KXNBATEAMTOTAL"].get(tail, []) if m["ticker"].split("-")[-1].rstrip("0123456789") == t]
            if ms and len(hist[t]) >= MIN_GAMES:
                mean = float(hist[t].mean())
                rows.append(row("KXNBATEAMTOTAL", nearest(ms, mean), t, mean, len(hist[t])))
        out.append({"tail": tail, "game": g, "rows": rows})
    return out


def plan_nhl(raw, stores, miss) -> list:
    """Games in a seeded shuffled order; 6 eligible players a series drawn by the same generator. The pull stops at the budget."""
    table, b = nhl_games(stores)
    ev = {k: events(raw, k) for k in NHL}
    found = {}
    for tail in sorted(set().union(*ev.values())):
        g = match(tail, table)
        if g is None:
            miss["nhl_unmatched"] = miss.get("nhl_unmatched", 0) + 1
            continue
        found[g["gid"]] = (tail, g)
    rng = random.Random(SEED)
    order = sorted(found)
    rng.shuffle(order)
    hists = {k: v for k, v in b.groupby("key")}
    out = []
    for gid in order:
        tail, g = found[gid]
        teams, rows = {g["hid"], g["aid"]}, []
        for series, col in NHL.items():
            players = by_player(ev[series].get(tail, []))
            elig = []
            for key in sorted(players):
                h = hists.get(key)
                if h is None:
                    miss[series] = miss.get(series, 0) + 1
                    continue
                h = h[h.date < g["date"]]
                if len(h) >= MIN_GAMES and h.sort_values("date").team_id.iloc[-1] in teams:
                    elig.append((key, h))
            for key, h in rng.sample(elig, min(NHL_PLAYERS, len(elig))):
                rows.append(row(series, nearest(players[key], float(h[col].mean())), key, float(h[col].mean()), len(h)))
        out.append({"tail": tail, "game": g, "rows": rows})
    return out


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--raw", required=True, type=Path)
    a.add_argument("--stores", required=True, type=Path)
    a.add_argument("--nba", required=True, type=Path)
    a.add_argument("--plan-only", action="store_true")
    o = a.parse_args()
    miss: dict = {}
    plans = plan_nfl(o.raw, o.stores, miss) + plan_nba(o.raw, o.nba, miss) + plan_nhl(o.raw, o.stores, miss)
    count: dict = {}
    for p in plans:
        sport = p["game"]["sport"]
        c = count.setdefault(sport, [0, 0])
        c[0] += 1
        c[1] += len(p["rows"])
    print("plan games, markets", count, "not matched", miss, flush=True)
    if o.plan_only:
        return
    spent = 0                                  # markets already on disk count against the budget, so a resume draws the same games
    for i, p in enumerate(plans):
        sport = p["game"]["sport"]
        if sport == "NHL" and spent + len(p["rows"]) > BUDGET:
            break
        spent += len(p["rows"])
        f = safe_out(o.raw / sport / f"{p['tail']}.json.gz")
        if f.exists():
            continue
        for r in p["rows"]:
            r["candles"] = candles(r["ticker"], p["game"]["start"])
        tmp = safe_out(f.with_suffix(".tmp"))
        with gzip.open(tmp, "wt") as fh:
            json.dump({"game": p["game"], "rows": p["rows"]}, fh)
        tmp.replace(f)
        if i % 100 == 0:
            print(f"{i} {sport} {p['tail']} spent {spent} calls {calls}", flush=True)
    print(f"done: markets {spent}, calls this run {calls}", flush=True)


if __name__ == "__main__":
    main()
