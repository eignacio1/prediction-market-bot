"""W174.2 pull: scorer market lists, then hourly candles for up to 3 quoted players a game (SPEC.md). Resumable; raw stays in cache/.

usage: scorer_pull.py <NHL_EVENTS dir>     (stops at CALL_CAP calls in total, counted across restarts)
"""
import csv
import gzip
import io
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CALL_CAP, GAP, SEED, W1732_SEED, USED = 3600, 1.0, 1742, 1732, 4  # 4 calls read the market rules before the pull
MAX_PROBES, WANT, END = 12, 3, "2026-11-01"
SERIES = {"KXNHLGOAL": "2025-09-25", "KXNFLANYTD": "2025-08-01", "KXNFLTD": "2026-08-01"}  # series -> stop paging before
NHL_ALIAS = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}  # store code -> Kalshi code
NFL_ALIAS = {"LA": ("LA", "LAR"), "JAX": ("JAX", "JAC"), "WAS": ("WAS", "WSH"), "LV": ("LV", "LVR")}
NFL_GAMES = "https://github.com/nflverse/nfldata/raw/master/data/games.csv"
KEEP = ("ticker", "event_ticker", "floor_strike", "strike_type", "yes_sub_title", "result", "settlement_value_dollars",
        "volume_fp", "close_time")


class Client:
    def __init__(self):
        self.f = CACHE / "calls.txt"
        self.n = int(self.f.read_text()) if self.f.exists() else USED
        self.last, self.slow_until = 0.0, 0.0

    def get(self, path, params):
        url = B + path + "?" + urllib.parse.urlencode(params)
        for a in range(8):
            if self.n >= CALL_CAP:
                raise SystemExit("call cap reached")
            gap = GAP * (2 if time.time() < self.slow_until else 1)
            time.sleep(max(0.0, self.last + gap - time.time()))
            self.last = time.time()
            self.n += 1
            safe_out(self.f).write_text(str(self.n))
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    print("429", flush=True)
                    time.sleep(5)
                    self.slow_until = time.time() + 60
                    continue
                if e.code == 404:
                    return None
                if e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError):
                pass
            time.sleep(2 + 2 * a)
        raise RuntimeError(f"gave up on {url}")


def save(path, obj):
    p = safe_out(path)
    tmp = p.with_name(p.name + ".tmp")
    with gzip.open(tmp, "wt") as f:
        json.dump(obj, f)
    tmp.replace(p)


def load(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def list_series(cli, series):
    out = CACHE / f"list_{series}.json.gz"
    if out.exists():
        return load(out)
    rows, cursor = [], ""
    while True:
        j = cli.get("/historical/markets", {"series_ticker": series, "limit": 1000, **({"cursor": cursor} if cursor else {})})
        page = j["markets"]
        rows += [{k: m.get(k) for k in KEEP} for m in page]
        cursor = j.get("cursor")
        if not page or not cursor or min(m["close_time"] for m in page) < SERIES[series]:
            break
    save(out, rows)
    return rows


def scorer_markets(series, rows):
    """{event suffix: {series: [anytime scorer markets]}}: the 1+ rung, players only."""
    out = defaultdict(list)
    for m in rows:
        if series == "KXNFLANYTD":
            t = (m.get("yes_sub_title") or "").lower()
            if "no touchdown" in t or "defense" in t or "d/st" in t:
                continue
        elif m.get("floor_strike") != 0.5:
            continue
        out[m["event_ticker"].split("-", 1)[1]].append(m)
    return out


def yymondd(day):
    return datetime.strptime(str(day)[:10], "%Y-%m-%d").strftime("%y%b%d").upper()


def w1732_excluded(game, rungs):
    """Player keys of the goal rungs W173.2 drew for this game (tree_refit_nhl/pull.py pick, seed 1732)."""
    rng = random.Random(f"{W1732_SEED}:{game}")
    out = set()
    for k in (0.5, 1.5):
        c = sorted((m for m in rungs if m["floor_strike"] == k), key=lambda m: m["ticker"])
        if c:
            out.add(rng.choice(c)["ticker"].rsplit("-", 1)[0])
    return out


def nhl_games(store, listed, all_goal, counts):
    frames = [pd.read_parquet(Path(store) / f"games_{y}.parquet") for y in (2025, 2026)]
    games = pd.concat(frames)
    games = games[games.game_type.isin((2, 3))].sort_values(["start_time_utc", "game_id"])
    goal_all = defaultdict(list)
    for m in all_goal:
        goal_all[m["event_ticker"].split("-", 1)[1]].append(m)
    out = []
    for g in games.itertuples():
        if pd.isna(g.start_time_utc) or not str(g.start_time_utc):
            counts["nhl_no_start"] += 1
            continue
        start = pd.Timestamp(g.start_time_utc)
        if start >= pd.Timestamp(END, tz="UTC"):
            continue
        sfx = yymondd(g.game_date_et) + NHL_ALIAS.get(g.away, g.away) + NHL_ALIAS.get(g.home, g.home)
        season = int(str(g.game_id)[:4])
        counts["nhl_games_in_store"] += 1
        if sfx not in listed["KXNHLGOAL"]:
            continue
        excl = w1732_excluded(sfx, goal_all[sfx]) if season == 2025 else set()
        out.append({"sport": "NHL", "game": str(g.game_id), "season": season, "start": int(start.timestamp()), "event": sfx,
                    "series": "KXNHLGOAL", "month": str(g.game_date_et)[:7], "home": g.home, "away": g.away,
                    "markets": [m for m in listed["KXNHLGOAL"][sfx] if m["ticker"].rsplit("-", 1)[0] not in excl],
                    "excluded": sorted(excl)})
    return out


def nfl_games(listed, counts):
    f = CACHE / "nfl" / "games.csv"
    if not f.exists():
        req = urllib.request.Request(NFL_GAMES, headers={"User-Agent": "research-client"})
        safe_out(f).write_bytes(urllib.request.urlopen(req, timeout=120).read())
    out = []
    for g in csv.DictReader(io.StringIO(f.read_text())):
        if g["season"] not in ("2025", "2026"):
            continue
        series = "KXNFLANYTD" if g["season"] == "2025" else "KXNFLTD"
        if not g["gameday"] or not g["gametime"]:
            counts["nfl_no_start"] += 1
            continue
        start = datetime.strptime(g["gameday"] + " " + g["gametime"], "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York"))
        if start.timestamp() >= pd.Timestamp(END, tz="UTC").timestamp():
            continue
        counts["nfl_games_in_schedule"] += 1
        day = yymondd(g["gameday"])
        tries = [day + a + h for a in NFL_ALIAS.get(g["away_team"], (g["away_team"],))
                 for h in NFL_ALIAS.get(g["home_team"], (g["home_team"],))]
        sfx = next((t for t in tries if t in listed[series]), None)
        if not sfx:
            counts["nfl_no_event"] += 1
            continue
        out.append({"sport": "NFL", "game": g["game_id"], "season": int(g["season"]), "start": int(start.timestamp()),
                    "event": sfx, "series": series, "month": g["gameday"][:7], "home": g["home_team"], "away": g["away_team"],
                    "markets": listed[series][sfx], "excluded": []})
    return out


def seeded_order(games):
    """Within a sport: shuffled per month, round-robin over months. Sports alternate."""
    by_sport = []
    for sport in ("NHL", "NFL"):
        months = defaultdict(list)
        for g in sorted((g for g in games if g["sport"] == sport), key=lambda g: (g["start"], g["game"])):
            months[g["month"]].append(g)
        rng = random.Random(f"{SEED}:{sport}")
        for k in sorted(months):
            rng.shuffle(months[k])
        by_sport.append([months[k][i] for i in range(max(map(len, months.values()))) for k in sorted(months) if i < len(months[k])])
    return [s[i] for i in range(max(map(len, by_sport))) for s in by_sport if i < len(s)]


def quote(candles, start):
    """Last two-sided hourly candle ending 5 to 65 minutes before start."""
    for c in reversed(candles):
        ts, bid, ask = c
        if start - 3900 <= ts <= start - 300 and bid is not None and ask is not None and bid >= 0.01 and ask <= 0.99 and ask >= bid:
            return bid, ask, ts
    return None


def trim(j):
    out = []
    for c in (j or {}).get("candlesticks", []):
        b, a = (c.get("yes_bid") or {}).get("close"), (c.get("yes_ask") or {}).get("close")
        if b is None:
            b = (c.get("yes_bid") or {}).get("close_dollars")
        if a is None:
            a = (c.get("yes_ask") or {}).get("close_dollars")
        out.append([c["end_period_ts"], None if b is None else float(b), None if a is None else float(a)])
    return out


def is_player(m):
    t = (m.get("yes_sub_title") or "").lower()
    return not any(w in t for w in ("no touchdown", "defense", "d/st", "special teams"))


def draw(game):
    order = sorted(game["markets"], key=lambda m: m["ticker"])
    random.Random(f"{SEED}:{game['event']}").shuffle(order)
    return [m for m in order if is_player(m)][:MAX_PROBES]


def main():
    CACHE.mkdir(exist_ok=True)
    cli = Client()
    rows = {s: list_series(cli, s) for s in SERIES}
    listed = {s: scorer_markets(s, r) for s, r in rows.items()}
    print("listed", {s: len(v) for s, v in listed.items()}, "calls", cli.n, flush=True)
    counts = defaultdict(int)
    games = nhl_games(sys.argv[1], listed, rows["KXNHLGOAL"], counts) + nfl_games(listed, counts)
    order = seeded_order(games)
    counts.update(nhl_matched=sum(g["sport"] == "NHL" for g in order), nfl_matched=sum(g["sport"] == "NFL" for g in order))
    save(CACHE / "order.json.gz", {"counts": counts, "games": order})
    print(dict(counts), flush=True)
    done = 0
    for g in order:
        out = CACHE / "games" / f"{g['sport']}_{g['game']}.json.gz"
        if out.exists():
            done += 1
            continue
        probes, quoted = [], 0
        for m in draw(g):
            if quoted == WANT:
                break
            pf = CACHE / "candles" / f"{m['ticker']}.json.gz"
            if pf.exists():
                c = load(pf)
            else:
                j = cli.get(f"/historical/markets/{m['ticker']}/candlesticks",
                            {"start_ts": g["start"] - 30 * 3600, "end_ts": g["start"], "period_interval": 60})
                c = trim(j)
                save(pf, c)
            q = quote(c, g["start"])
            take = q is not None and 0.03 <= (q[0] + q[1]) / 2 <= 0.40 + 1e-9
            quoted += take
            probes.append({"ticker": m["ticker"], "take": take})
        save(out, {"game": g["game"], "sport": g["sport"], "probes": probes})
        done += 1
        if done % 25 == 0:
            print(done, "games; calls", cli.n, flush=True)
    print("done:", done, "games; calls", cli.n)


if __name__ == "__main__":
    main()
