"""W186.4 (SPEC "The sample"): MLB box scores, Kalshi listings and 1-minute candles. Strikes and players come from earlier games only.
Everything lands under this folder's ``_raw/`` (not in git), saved per game, so each step resumes.
    python3 pull.py box                          (MLB stats service, 1 call a second)
    python3 pull.py list                         (Kalshi listings; games from 2026-11-01 on are dropped before saving)
    python3 pull.py candles --nfl <w179_6_nflverse>"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "nba_shot_matchup"), str(HERE.parent)]
import run as R  # noqa: E402  (norm_name)
from _fence import safe_out  # noqa: E402

RAW = HERE / "_raw"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2/"
MLB_API = "https://statsapi.mlb.com/api/v1/"
SEED, BUDGET, MIN_GAMES, PER_KIND, PITCHERS = 20261229, 20000, 3, 4, 2
END = "2026-11-01"                              # nothing from this date on
MLB = {"KXMLBHIT": "hits", "KXMLBHR": "hr", "KXMLBTB": "tb", "KXMLBKS": "k", "KXMLBHRR": "hrr"}
NFL = {"KXNFLREC": "receptions", "KXNFLPASSYDS": "passing_yards"}
WINDOW = {**{s: "2026-03-01" for s in MLB}, **{s: "2026-09-01" for s in NFL}}
# Kalshi spelling -> the box score source's. One table per sport: ARI and WAS are right as they are in football.
MLB_CODES = {"ARI": "AZ", "CHW": "CWS", "WAS": "WSH", "OAK": "ATH", "KCR": "KC", "SDP": "SD", "SFG": "SF", "TBR": "TB"}
NFL_CODES = {"JAC": "JAX", "LAR": "LA"}
last = 0.0


def fetch(url: str, gap: float) -> dict:
    global last
    wait = 5
    for _ in range(9):
        time.sleep(max(0.0, gap - (time.time() - last)))
        last = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pm-research"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                return {"error": e.code}
        except (OSError, ValueError):
            pass
        time.sleep(wait)                        # GG-2208: wait and ask again, never drop
        wait = min(wait * 2, 90)
    raise SystemExit(f"gave up on {url}")


def spent(add: int = 0) -> int:
    f = safe_out(RAW / "kalshi_calls.txt")
    n = (int(f.read_text()) if f.exists() else 0) + add
    if add:
        f.write_text(str(n))
    return n


def kalshi(path: str) -> dict:
    spent(1)
    return fetch(KALSHI + path, 0.27)


def save(path: Path, obj) -> None:
    tmp = safe_out(path.with_suffix(".tmp"))
    with gzip.open(tmp, "wt") as fh:
        json.dump(obj, fh)
    tmp.replace(safe_out(path))


def load(path: Path):
    return json.loads(gzip.decompress(path.read_bytes()))


# ── MLB stats service ──────────────────────────────────────────────────────
def schedule() -> list:
    f = RAW / "mlb_schedule.json.gz"
    if not f.exists():
        res = fetch(MLB_API + f"schedule?sportId=1&startDate=2026-03-01&endDate=2026-10-31&gameType=R,F,D,L,W&hydrate=team", 1.0)
        out = {}
        for d in res["dates"]:
            for g in d["games"]:
                if g["status"]["abstractGameState"] == "Final" and g["status"]["detailedState"] not in ("Postponed", "Cancelled") \
                        and g["officialDate"] < END:
                    a, h = (g["teams"][k]["team"]["abbreviation"] for k in ("away", "home"))
                    out[g["gamePk"]] = {"sport": "MLB", "gid": str(g["gamePk"]), "date": g["officialDate"], "away": a, "home": h,
                                        "start": int(pd.Timestamp(g["gameDate"]).timestamp())}
        save(f, list(out.values()))
    return load(f)


def box() -> None:
    games = schedule()
    print("final games", len(games), flush=True)
    for i, g in enumerate(games):
        f = RAW / "mlb_box" / f"{g['gid']}.json.gz"
        if f.exists():
            continue
        res = fetch(MLB_API + f"game/{g['gid']}/boxscore", 1.0)
        if "error" in res:
            raise SystemExit(f"box {g['gid']}: {res['error']}")
        rows = []
        for side in ("away", "home"):
            for p in res["teams"][side]["players"].values():
                b, q = p.get("stats", {}).get("batting") or {}, p.get("stats", {}).get("pitching") or {}
                r = {"pid": p["person"]["id"], "name": p["person"]["fullName"], "team": g[side], "order": p.get("battingOrder")}
                if b.get("plateAppearances"):
                    r.update(pa=b["plateAppearances"], hits=b["hits"], hr=b["homeRuns"], tb=b["totalBases"],
                             hrr=b["hits"] + b["runs"] + b["rbi"])
                if q.get("gamesPlayed") or q.get("numberOfPitches"):
                    r.update(k=q.get("strikeOuts", 0), gs=q.get("gamesStarted", 0))
                if "pa" in r or "k" in r:
                    rows.append(r)
        save(f, rows)
        if i % 200 == 0:
            print("box", i, g["date"], flush=True)
    print("box done", flush=True)


# ── Kalshi listings ────────────────────────────────────────────────────────
def day_of(event_ticker: str) -> str:
    return pd.to_datetime(event_ticker.split("-")[1][:7], format="%y%b%d").strftime("%Y-%m-%d")


def listings() -> None:
    keep = ("ticker", "event_ticker", "yes_sub_title", "floor_strike", "settlement_value_dollars", "volume_fp")
    for series, first in WINDOW.items():
        f = RAW / f"listing_{series}.json.gz"
        if f.exists():
            continue
        out, cursor, pages = [], "", 0
        while True:
            res = kalshi(f"historical/markets?series_ticker={series}&limit=1000" + (f"&cursor={cursor}" if cursor else ""))
            if "error" in res:
                raise SystemExit(f"listing {series}: {res['error']}")
            pages += 1
            days = []
            for m in res["markets"]:
                d = day_of(m["event_ticker"])
                days.append(d)
                if first <= d < END:
                    out.append({k: m.get(k) for k in keep})
            cursor = res.get("cursor")
            if not cursor or not days or max(days) < first:
                break
        save(f, out)
        print(series, "markets kept", len(out), "pages", pages, "calls so far", spent(), flush=True)


# ── the plan: games, players, strikes (earlier games only) ─────────────────
def events(series: str) -> dict:
    out: dict = {}
    for m in load(RAW / f"listing_{series}.json.gz"):
        out.setdefault(m["event_ticker"].split("-")[1], []).append(m)
    return out


def match_mlb(tail: str, table: dict) -> dict | None:
    """``26OCT282000MILTB`` (date, ET start, away, home, maybe G2) to the schedule game with that date and pair, nearest in time."""
    d = day_of("x-" + tail)
    m = re.match(r"(\d{4})?([A-Z]+?)(G\d)?$", tail[7:])
    if not m:
        return None
    hhmm, teams, num = m.groups()
    for i in (2, 3):
        found = table.get((d, MLB_CODES.get(teams[:i], teams[:i]), MLB_CODES.get(teams[i:], teams[i:])))
        if not found:
            continue
        found = sorted(found, key=lambda g: g["start"])
        if num and len(found) >= int(num[1]):
            return found[int(num[1]) - 1]
        if hhmm:
            t = pd.Timestamp(f"{d} {hhmm[:2]}:{hhmm[2:]}", tz="America/New_York").timestamp()
            return min(found, key=lambda g: abs(g["start"] - t))
        return found[0] if len(found) == 1 else None
    return None


def strike(m: dict) -> float:
    return .5 if m.get("floor_strike") is None else float(m["floor_strike"])


def nearest(markets: list, mean: float) -> dict:
    """Strike whose floor + .5 is nearest the earlier-games mean; ties take the lower."""
    return min(markets, key=lambda m: (round(abs(strike(m) + .5 - mean), 6), strike(m), m["ticker"]))


def row(series, m, key, mean, n, pid) -> dict:
    v = m.get("settlement_value_dollars")
    return {"series": series, "ticker": m["ticker"], "who": key, "pid": pid, "strike": strike(m), "mean": mean, "n": n,
            "settle": None if v in (None, "") else float(v), "volume_fp": float(m.get("volume_fp") or 0)}


def by_player(markets: list, key=None) -> dict:
    out: dict = {}
    for m in markets:
        out.setdefault((key or R.norm_name)(m["yes_sub_title"].split(":")[0]), []).append(m)
    return out


def mlb_key(name: str) -> tuple:
    """(name, club tag). Initials lose their periods ("T.J." and "TJ" are one man); "Max Muncy (LAD)" keeps LAD to tell two apart."""
    m = re.match(r"(.*?)\s*(?:\(([A-Z]+)\))?$", name)
    return R.norm_name(m[1].replace(".", "")), MLB_CODES.get(m[2], m[2]) if m[2] else ""


def mlb_history() -> dict:
    """norm name -> {player id: that man's season rows (date, team, box row), oldest first}."""
    out: dict = {}
    for g in sorted(schedule(), key=lambda g: (g["start"], g["gid"])):
        for r in load(RAW / "mlb_box" / f"{g['gid']}.json.gz"):
            out.setdefault(mlb_key(r["name"])[0], {}).setdefault(r["pid"], []).append((g["date"], r["team"], r))
    return out


def mlb_plan(miss: dict) -> list:
    table: dict = {}
    for g in schedule():
        table.setdefault((g["date"], g["away"], g["home"]), []).append(g)
    ev = {s: events(s) for s in MLB}
    found: dict = {}
    for tail in sorted(set().union(*ev.values())):
        g = match_mlb(tail, table)
        if g is None:
            miss["unmatched_event"] = miss.get("unmatched_event", 0) + 1
            continue
        found.setdefault(g["gid"], (g, []))[1].append(tail)
    hist = mlb_history()
    rng = random.Random(SEED)
    order = sorted(found)
    rng.shuffle(order)
    out = []
    for gid in order:
        g, tails = found[gid]
        teams, rows = {g["away"], g["home"]}, []
        for series, col in MLB.items():
            players = by_player([m for t in tails for m in ev[series].get(t, [])], mlb_key)
            elig = []
            for key in sorted(players):
                name, club = key
                men = hist.get(name)
                if men is None:
                    miss["no_name_" + series] = miss.get("no_name_" + series, 0) + 1
                    continue
                on = []
                for pid in sorted(men):                        # earlier days only: nothing from this day
                    h = [x for x in men[pid] if x[0] < g["date"] and (x[2].get("gs") == 1 if col == "k" else x[2].get("pa", 0) > 0)]
                    if h and h[-1][1] in teams and club in ("", h[-1][1]):
                        on.append((pid, h))
                if len(on) != 1:                               # nobody on these clubs, or two men with one name
                    miss["two_men"] = miss.get("two_men", 0) + (len(on) > 1)
                    continue
                pid, h = on[0]
                if len(h) >= MIN_GAMES:
                    elig.append((key, int(pid), sum(x[2][col] for x in h) / len(h), len(h)))
            take = PITCHERS if col == "k" else PER_KIND
            for key, pid, mean, n in rng.sample(elig, min(take, len(elig))):
                rows.append(row(series, nearest(players[key], mean), key[0], mean, n, pid))
        out.append({"game": g, "rows": rows})
    return out


def nfl_stats(d: Path):
    g = pd.read_csv(d / "games.csv", low_memory=False)
    g = g[(g.season == 2026) & g.home_score.notna() & (g.gameday >= "2026-09-01") & (g.gameday < END)]
    table = {}
    for r in g.itertuples():
        table[(r.gameday, r.away_team, r.home_team)] = {
            "sport": "NFL", "gid": r.game_id, "date": r.gameday, "week": int(r.week), "home": r.home_team, "away": r.away_team,
            "start": int(pd.Timestamp(f"{r.gameday} {r.gametime}", tz="America/New_York").timestamp())}
    s = {}
    for y in (2025, 2026):
        x = pd.read_csv(d / f"stats_player_week_{y}.csv", low_memory=False)
        x["key"] = x.player_display_name.map(R.norm_name)
        s[y] = x
    return table, s


def nfl_plan(d: Path, miss: dict) -> list:
    table, s = nfl_stats(d)
    ev = {k: events(k) for k in NFL}
    out = []
    for tail in sorted(set().union(*ev.values())):
        day, x = day_of("x-" + tail), tail[7:]
        g = next((table[k] for i in (2, 3) if (k := (day, NFL_CODES.get(x[:i], x[:i]), NFL_CODES.get(x[i:], x[i:]))) in table), None)
        if g is None:
            miss["nfl_unmatched"] = miss.get("nfl_unmatched", 0) + 1
            continue
        teams, rows = {g["home"], g["away"]}, []
        early = g["week"] <= 3
        hist = s[2025] if early else s[2026][s[2026].week < g["week"]]
        for series, col in NFL.items():
            for key, ms in sorted(by_player(ev[series].get(tail, [])).items()):
                h = hist[hist.key == key].sort_values("week")
                if len(h) < MIN_GAMES:
                    miss["short_history_" + series] = miss.get("short_history_" + series, 0) + 1
                    continue
                if not early and h.team.iloc[-1] not in teams:       # weeks 1-3 allow an off-season move
                    continue
                mean = float(h[col].mean())
                rows.append(row(series, nearest(ms, mean), key, mean, len(h), h.player_id.iloc[-1]))
        out.append({"game": g, "rows": rows})
    return out


def num(d, k="close"):
    v = (d or {}).get(k)
    return None if v is None else float(v)


def candles(ticker: str, start: int) -> list:
    res = kalshi(f"historical/markets/{ticker}/candlesticks?start_ts={start - 18000}&end_ts={start - 1800}&period_interval=1")
    if "error" in res and res["error"] != 404:
        raise SystemExit(f"candles {ticker}: {res['error']}")
    return [[c["end_period_ts"], num(c.get("yes_bid")), num(c.get("yes_ask")), num(c.get("price"), "low"),
             num(c.get("price"), "high"), float(c.get("volume") or 0)] for c in res.get("candlesticks", [])]


def pull(plans: list) -> None:
    for i, p in enumerate(plans):
        g = p["game"]
        f = RAW / g["sport"] / f"{g['gid']}.json.gz"
        if f.exists() or not p["rows"]:
            continue
        if spent() + len(p["rows"]) > BUDGET:
            print("budget reached at", g["sport"], i, "calls", spent(), flush=True)
            return
        for r in p["rows"]:
            r["candles"] = candles(r["ticker"], g["start"])
        save(f, p)
        if i % 50 == 0:
            print(g["sport"], i, g["date"], "calls", spent(), flush=True)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("step", choices=("box", "list", "plan", "candles"))
    a.add_argument("--nfl", type=Path)
    a.add_argument("--only", choices=("NFL", "MLB"))
    o = a.parse_args()
    if o.step == "box":
        return box()
    if o.step == "list":
        return listings()
    miss: dict = {}
    plans = [] if o.only == "MLB" else [nfl_plan(o.nfl, miss)]        # football first
    plans += [] if o.only == "NFL" else [mlb_plan(miss)]
    for p in plans:
        sport = p[0]["game"]["sport"]
        print(sport, "games", len(p), "markets", sum(len(x["rows"]) for x in p))
    safe_out(HERE / f"PLAN_MISSES_{o.only or 'ALL'}.json").write_text(json.dumps(miss, indent=1) + "\n")
    print(miss, flush=True)
    if o.step == "candles":
        for p in plans:
            pull(p)
        print("done; calls", spent(), flush=True)


if __name__ == "__main__":
    main()
