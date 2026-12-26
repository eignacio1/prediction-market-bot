"""W182.1 step 2 (SPEC "Universe"): for every 2025-26 game, the Kalshi prop listings, then for each listed player-stat the
strike nearest the player's mean over their earlier games this season, and its 1-minute candles from tip-5h to tip-30m.
Raw is saved per game under cache/raw in this folder, so a stopped pull resumes. Never reads this game's box row to choose anything.
Usage: pull.py --store <NBA_EVENTS/raw>"""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent / "nba_shot_matchup"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import run as R  # noqa: E402  (norm_name, tip_table)

API = "https://api.elections.kalshi.com/trade-api/v2/"
SERIES = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}
COL = {"points": "points", "rebounds": "rebounds_total", "assists": "assists", "threes": "three_pointers_made"}
SEASON, MIN_GAMES = 2026, 3
calls, last = 0, 0.0
gap = 0.21                 # seconds between call starts; --gap slows an extra copy so all copies stay under 5 a second


def get(path: str) -> dict:
    global calls, last
    wait = 5
    for _ in range(8):
        time.sleep(max(0.0, gap - (time.time() - last)))
        last, calls = time.time(), calls + 1
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": "pm-research"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                return {"error": e.code}
        except (OSError, ValueError):
            pass
        time.sleep(wait)
        wait = min(wait * 2, 60)
    raise SystemExit(f"gave up on {path}")   # resumable: nothing half-written


def listing(event: str) -> list:
    out, cursor = [], ""
    while True:
        res = get(f"historical/markets?event_ticker={event}&limit=200" + (f"&cursor={cursor}" if cursor else ""))
        if "error" in res and res["error"] != 404:
            raise SystemExit(f"listing {event}: {res['error']}")
        out += res.get("markets", [])
        cursor = res.get("cursor")
        if not cursor or not res.get("markets"):
            return out


def price(d, k="close"):
    v = (d or {}).get(k)
    return None if v is None else float(v)


def load(store: Path):
    def rd(t, season=True):
        files = [store / t / f"{t}_{SEASON}.parquet"] if season else sorted((store / t).glob("*.parquet"))
        return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)

    s = rd("schedule")
    s["game_id"] = s.game_id.astype(str)
    s = s[s.season_type.isin(R.TYPES)].drop_duplicates("game_id").copy()
    s["date"] = s.game_date.astype(str).str[:10]
    tips = R.tip_table(s, rd("espn_schedule", season=False))
    if "game_id" in tips.columns:
        tips = tips.drop_duplicates("game_id").set_index("game_id")
    box = rd("player_box")
    box["game_id"] = box.game_id.astype(str)
    box = box.merge(s[["game_id", "date"]], on="game_id")
    m = box.minutes.fillna("").astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
    box = box[(m[0] + m[1] / 60).fillna(0.0) > 0]
    box["key"] = [R.norm_name(f"{a} {c}") for a, c in zip(box.first_name, box.family_name)]
    return s.sort_values(["date", "game_id"]), tips, box


def main(store: Path, reverse: bool = False, start: str = "") -> None:
    out = HERE / "cache" / "raw"
    sch, tips, box = load(store)
    by_key = collections.defaultdict(list)
    for r in box[["key", "person_id", "team_tricode", "date"] + list(COL.values())].sort_values("date").to_dict("records"):
        by_key[r["key"]].append(r)
    # --reverse: a second copy working from the season's end; together still under 5 calls a second (latency-bound)
    order = list(enumerate(sch.itertuples()))
    for n, g in reversed(order) if reverse else order:
        path = out / f"g{g.game_id}.json.gz"
        if path.exists():
            continue
        if g.date >= "2026-11-01" or g.date < start:
            continue
        tail = pd.Timestamp(g.date).strftime("%y%b%d").upper() + g.away_team_abbreviation + g.home_team_abbreviation
        rec = {"game": g.game_id, "date": g.date, "season_type": g.season_type, "event": tail, "markets": [],
               "listed": 0, "skipped": collections.Counter()}
        found = {stat: listing(f"{series}-{tail}") for stat, series in SERIES.items()}
        if any(found.values()):
            tip = int(tips.loc[g.game_id].tip_earliest.timestamp())
            rec["tip"] = tip
            for stat, markets in found.items():
                players = collections.defaultdict(list)
                for m in markets:
                    if m.get("floor_strike") is not None:
                        players[str(m.get("yes_sub_title", "")).split(":")[0]].append(m)
                for name, ms in players.items():
                    rec["listed"] += 1
                    team = ms[0]["ticker"].split("-")[2][:3]
                    before = [r for r in by_key.get(R.norm_name(name), []) if r["date"] < g.date]
                    ids = {r["person_id"]: r["team_tricode"] for r in before}
                    if len(ids) > 1:
                        ids = {p: t for p, t in ids.items() if t == team}
                    if len(ids) != 1:
                        rec["skipped"]["name_not_matched" if not ids else "two_players_one_name"] += 1
                        continue
                    pid = next(iter(ids))
                    before = [r for r in before if r["person_id"] == pid]
                    if len(before) < MIN_GAMES:
                        rec["skipped"]["under_3_games"] += 1
                        continue
                    mean = sum(r[COL[stat]] for r in before) / len(before)
                    m = min(ms, key=lambda x: (abs(float(x["floor_strike"]) + 0.5 - mean), float(x["floor_strike"])))
                    res = get(f"historical/markets/{m['ticker']}/candlesticks?start_ts={tip - 18000}"
                              f"&end_ts={tip - 1800}&period_interval=1")
                    if "error" in res:
                        rec["skipped"][f"candles_{res['error']}"] += 1
                    candles = [[c["end_period_ts"], price(c.get("yes_bid")), price(c.get("yes_ask")),
                                price(c.get("price"), "low"), price(c.get("price"), "high"), float(c.get("volume") or 0)]
                               for c in res.get("candlesticks", [])]
                    rec["markets"].append(dict(
                        stat=stat, player=int(pid), name=name, team=team, ticker=m["ticker"],
                        strike=float(m["floor_strike"]), mean_before=round(mean, 3), games_before=len(before),
                        settle=m.get("settlement_value_dollars"), result=m.get("result"), candles=candles))
        tmp = safe_out(path.with_suffix(".tmp2" if reverse else ".tmp3" if start else ".tmp"))
        with gzip.open(tmp, "wt") as f:
            json.dump(rec, f, default=int)
        tmp.rename(path)
        if n % 20 == 0:
            print(n, "of", len(sch), g.date, "markets", len(rec["markets"]), "calls", calls, flush=True)
    print("done, calls this run", calls)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", type=Path, required=True)
    ap.add_argument("--reverse", action="store_true")
    ap.add_argument("--start", default="", help="a third copy, forward from this date")
    ap.add_argument("--gap", type=float, default=0.21)
    a = ap.parse_args()
    gap = a.gap
    main(a.store, a.reverse, a.start)
