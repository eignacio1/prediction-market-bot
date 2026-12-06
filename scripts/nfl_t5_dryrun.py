#!/usr/bin/env python3
"""W148.5 -- offline DRY RUN of the NFL T5 (last-quarter) in-play path on a real past slate. No network, no key, no box, no order.

API-Sports ``/games?live=all`` cannot be replayed, so this builds a synthetic API-Sports-shaped scoreboard from nflverse play-by-play
and drives the REAL ``run_nfl_inplay_shadow.run_pass_apisports`` over it, one cron tick (2 min) at a time, with a simulated clock.

  build   nflverse play_by_play parquet + games.csv + a UTC window -> timeline JSON (one API-Sports payload per tick). Needs pandas.
  replay  timeline JSON -> real passes into a scratch shadow dir; prints rows per T5 cell, calls per UTC day vs the budget caps, passes
          by recency, and this process's peak RSS. Needs neither pandas nor pyarrow, so the RSS is the pass's, not the loader's.

What is SYNTHETIC (and so what this does NOT verify):
  * wall clock: play-by-play has game clock only. Wall time = kickoff + game seconds elapsed * STRETCH + 13 min at halftime. STRETCH is a
    parameter (two values are run). Real NFL games vary; a late-running game polls longer than this models.
  * the API-Sports timer: its unit is UNVERIFIED (EXP-NFLINPLAY-002). The synthetic timer is whole minutes REMAINING in the quarter
    (ceil), and the replay declares PM_NFL_INPLAY_TIMER=remaining, so the clock decode is circular here: it proves the plumbing, not the unit.
  * Kalshi markets: past markets are closed. Each game gets the open-market shape read from Kalshi's public API on 2026-12-06's slate
    (2 ML, 25 spread, 19 total, 24 two-sided team total), all quoted 0.40 / 0.44. Real Q4 books are thinner (far strikes go one-sided), so
    rows per game here are an UPPER bound.
  * the API-Sports lag and response during play, and the box's memory (this RSS is the Mac's Python, not the box's venv).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import resource
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

UTC = timezone.utc
HALFTIME_S = 13 * 60
TICK_S = 120
# open-market shape per game (Kalshi public API, 2026-12-06 slate, pre-game, two-sided): ML 2, spread 25, total 19, team total 24
SHAPE = {"KXNFLGAME": 2, "KXNFLSPREAD": 25, "KXNFLTOTAL": 19, "KXNFLTEAMTOTAL": 24}


# ---------------------------------------------------------------------------------------------------------------- build
def wall_of(elapsed_s: float, stretch: float) -> float:
    """Wall seconds after kickoff at which ``elapsed_s`` game seconds (0..3600+) have been played."""
    return elapsed_s * stretch + (HALFTIME_S if elapsed_s > 1800 else 0.0)


def state_at(plays: list[dict], wall_s: float, stretch: float) -> dict:
    """Game state ``wall_s`` seconds after kickoff from plays [{elapsed, qtr, qsr, hs, as}] sorted by elapsed. A play is visible once its
    wall time has passed. Returns {status, qsr, hs, as_}; status NS before the first play, HT across halftime, FT after the last play."""
    seen = None
    for p in plays:
        if wall_of(p["elapsed"], stretch) <= wall_s:
            seen = p
        else:
            break
    if seen is None:
        return {"status": "NS", "qsr": None, "hs": 0, "as_": 0}
    last = plays[-1]
    if seen is last:
        return {"status": "FT", "qsr": None, "hs": seen["hs"], "as_": seen["as"]}
    if seen["elapsed"] >= 1800 and wall_s < wall_of(1800, stretch) + HALFTIME_S and seen["qtr"] <= 2:
        return {"status": "HT", "qsr": None, "hs": seen["hs"], "as_": seen["as"]}
    q = int(seen["qtr"])
    return {"status": f"Q{q}" if q <= 4 else "OT", "qsr": seen["qsr"], "hs": seen["hs"], "as_": seen["as"]}


def api_game(gid: int, home_name: str, away_name: str, kickoff: datetime, st: dict) -> dict:
    timer = None if st["qsr"] is None else str(int(math.ceil(st["qsr"] / 60.0)))     # SYNTHETIC: whole minutes remaining
    z = {f"quarter_{i}": None for i in (1, 2, 3, 4)}
    return {"game": {"id": gid, "stage": "Regular Season", "week": "Week", "date": {"timezone": "UTC", "timestamp": int(kickoff.timestamp())},
                     "venue": {"name": None, "city": None}, "status": {"short": st["status"], "long": st["status"], "timer": timer}},
            "league": {"id": 1, "name": "NFL", "season": "2026"},
            "teams": {"home": {"id": 1, "name": home_name}, "away": {"id": 2, "name": away_name}},
            "scores": {"home": {**z, "overtime": None, "total": st["hs"]}, "away": {**z, "overtime": None, "total": st["as_"]}}}


def build_timeline(games: list[dict], start: datetime, end: datetime, stretch: float, tick_s: int = TICK_S) -> list[dict]:
    """games: [{api_id, home_name, away_name, kickoff (datetime UTC), plays}]. One entry per tick: {ts, payload} with the games that are
    in progress (what ``live=all`` returns: a game before kickoff or after its final play is absent)."""
    out, t = [], start
    while t <= end:
        resp = []
        for g in games:
            w = (t - g["kickoff"]).total_seconds()
            if w < 0:
                continue
            st = state_at(g["plays"], w, stretch)
            if st["status"] in ("NS", "FT"):
                continue
            resp.append(api_game(g["api_id"], g["home_name"], g["away_name"], g["kickoff"], st))
        out.append({"ts": t.isoformat(), "payload": {"errors": [], "results": len(resp), "response": resp}})
        t += timedelta(seconds=tick_s)
    return out


def load_games(pbp_path: str, games_csv: str, days: list[str]) -> list[dict]:
    import pandas as pd
    from zoneinfo import ZoneInfo
    from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap
    code_to_name = {v: k for k, v in ap.TEAM_CODE.items()}
    sched = pd.read_csv(games_csv)  # ledger-read-ok: nflverse schedule CSV, not a ledger
    sched = sched[(sched.season == 2026) & (sched.gameday.isin(days))]
    pbp = pd.read_parquet(pbp_path,  # ledger-read-ok: nflverse play-by-play parquet, not a ledger
                           columns=["game_id", "play_id", "qtr", "quarter_seconds_remaining", "game_seconds_remaining",
                                             "total_home_score", "total_away_score"])
    out = []
    for i, r in enumerate(sched.itertuples()):
        p = pbp[pbp.game_id == r.game_id].dropna(subset=["qtr", "game_seconds_remaining"]).sort_values("play_id")
        if p.empty:
            continue
        ko = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(UTC)
        plays = [{"elapsed": float(3600.0 - x.game_seconds_remaining), "qtr": int(x.qtr), "qsr": float(x.quarter_seconds_remaining),
                  "hs": int(x.total_home_score), "as": int(x.total_away_score)} for x in p.itertuples()]
        plays.sort(key=lambda z: z["elapsed"])
        out.append({"api_id": 90000 + i, "home_name": code_to_name[r.home_team], "away_name": code_to_name[r.away_team], "kickoff": ko, "plays": plays})
    return out


# ---------------------------------------------------------------------------------------------------------------- replay
def fake_markets(event_ticker: str) -> list[dict]:
    series, _, tail = event_ticker.partition("-")
    code_pair = tail[7:]                        # 26DEC06 + AWAY + HOME  -> AWAYHOME (2-3 letter codes)
    n = SHAPE.get(series, 0)
    ms = []
    for k in range(n):
        if series == "KXNFLGAME":
            suf, strike = ("%s" % _split_codes(code_pair)[1 - k]), None           # home, then away
        elif series == "KXNFLSPREAD":
            side = _split_codes(code_pair)[k % 2]
            strike = 0.5 + 3 * (k // 2) - 18.0
            suf = f"{side}{int(abs(strike) + 0.5)}"
        elif series == "KXNFLTOTAL":
            strike = 27.5 + 2 * k
            suf = str(int(strike + 0.5))
        else:
            side = _split_codes(code_pair)[k % 2]
            strike = 6.5 + 2 * (k // 2) + 3 * (k % 2)
            suf = f"{side}{int(strike + 0.5)}"
        m = {"ticker": f"{event_ticker}-{suf}", "event_ticker": event_ticker, "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.44"}
        if strike is not None:
            m["floor_strike"] = strike
        ms.append(m)
    return ms


_CODES = ("ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LV LAC LA MIA MIN NE NO NYG NYJ PHI PIT SF SEA TB TEN WAS").split()


def _split_codes(s: str) -> tuple[str, str]:
    for c in _CODES:
        if s.startswith(c) and s[len(c):] in _CODES:
            return c, s[len(c):]
    raise ValueError(f"cannot split team codes from {s!r}")


def replay(timeline: list[dict], csv_text: str, root: Path, timer_semantics: str = "remaining", arith: bool = False) -> dict:
    import run_nfl_inplay_shadow as r
    from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap

    class SimIo(r.ApiSportsIo):
        def __init__(self):
            self.t = None
            self.payload = None
            self.calls_by_day: dict[str, int] = {}
            self.budget = None

        def now(self):
            return self.t

        def live(self):
            if self.budget is None:
                self.budget = ap.NflBudget(root / "budget.json", now=lambda: self.t)
            self.budget.spend("live=all", routine=True)       # the same soft cap / hard cap the real client enforces
            day = self.t.date().isoformat()
            self.calls_by_day[day] = self.calls_by_day.get(day, 0) + 1
            return self.payload

        def schedule_text(self):
            return csv_text

        def markets(self, et):
            return fake_markets(et)

    io = SimIo()
    env = {r.ENV_FLAG: "1", ap.TIMER_ENV: timer_semantics, **({r.ARITH_ENV: "apisports"} if arith else {})}
    passes, recency, rows_by_pass, max_rows_pass = 0, {}, 0, 0
    for step in timeline:
        io.t = datetime.fromisoformat(step["ts"])
        io.payload = step["payload"]
        s = r.run_pass_apisports(root, io, env=env)
        passes += 1
        if not s.get("not_due"):
            recency[s.get("recency", "?")] = recency.get(s.get("recency", "?"), 0) + 1
            max_rows_pass = max(max_rows_pass, s.get("rows", 0))
    per_cell = {}
    for p in sorted(root.glob("*_T5.jsonl")):
        per_cell[p.stem] = sum(1 for _ in p.open())
    arith_cell = {p.stem: sum(1 for _ in p.open()) for p in sorted(root.glob("*_T4NFL-ARITH.jsonl"))}
    by_q: dict = {}
    for p in sorted(root.glob("*_T4NFL-ARITH.jsonl")):
        for line in p.open():
            q_ = json.loads(line)["quarter"]
            by_q[q_] = by_q.get(q_, 0) + 1
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_mb = rss / (1024 * 1024) if sys.platform == "darwin" else rss / 1024
    return {"ticks": passes, "calls_by_utc_day": io.calls_by_day, "calls_total": sum(io.calls_by_day.values()),
            "t5_rows_by_cell": per_cell, "t5_rows_total": sum(per_cell.values()), "polled_recency": recency,
            "arith_rows_by_cell": arith_cell, "arith_rows_total": sum(arith_cell.values()), "arith_rows_by_quarter": by_q,
            "max_rows_in_one_pass": max_rows_pass, "peak_rss_mb": round(rss_mb, 1), "platform": sys.platform,
            "soft_cap": ap.SOFT_CAP, "hard_cap": ap.HARD_CAP}


# ---------------------------------------------------------------------------------------------------------------- budget arithmetic
def kickoffs_for(games_csv_text: str, gameday: str) -> list[datetime]:
    """UTC kickoffs of the NFL games on one ET gameday from nflverse games.csv text (stdlib only)."""
    import csv
    import io
    from zoneinfo import ZoneInfo
    out = []
    for row in csv.DictReader(io.StringIO(games_csv_text)):
        if row.get("gameday") == gameday and row.get("gametime"):
            out.append(datetime.strptime(f"{gameday} {row['gametime']}", "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(UTC))
    return sorted(out)


def simulate_union(kickoffs: list[datetime], start: datetime, end: datetime, arith_gap_s: float | None, tick_s: int = TICK_S,
                   arith: bool = False) -> dict:
    """Calls per UTC day when the T5 cadence (``poll_due``: 6 min late-game, 30 min otherwise) runs alone (arith_gap_s None) or together
    with a full-game cadence of one call per ``arith_gap_s`` while ANY game is inside [kickoff, kickoff + 4.25 h]. One call serves both
    (``live=all`` returns every game), so a tick that both want costs one. No cap is applied here: the point is to see what each cadence
    WOULD need against the 80 soft / 90 hard caps. ``arith=True`` (W149.4) is the real switch: ``poll_due(arith=True)``, one call per
    6 minutes across [kickoff, kickoff + 4.25 h], T5 riding the same call."""
    from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap
    slate = [{"kickoff_utc": k.isoformat()} for k in kickoffs]
    now, last, by_day = start, None, {}
    while now <= end:
        games = [{"status": "Q4"} for k in kickoffs if last is not None and 2 + 20 / 60 <= (now - k).total_seconds() / 3600.0 <= 3.25]
        due, _why, _ = ap.poll_due(now, slate, last, games, arith=arith)
        if not due and arith_gap_s is not None:
            in_win = any(0.0 <= (now - k).total_seconds() / 3600.0 <= ap.WINDOW_END_H for k in kickoffs)
            due = in_win and (last is None or (now - last).total_seconds() >= arith_gap_s - ap.GAP_SLACK_S)
        if due:
            d = now.date().isoformat()
            by_day[d] = by_day.get(d, 0) + 1
            last = now
        now += timedelta(seconds=tick_s)
    return by_day


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    sub = a.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--pbp", required=True)
    b.add_argument("--games", required=True)
    b.add_argument("--days", nargs="+", required=True, help="gamedays (ET) e.g. 2026-11-29")
    b.add_argument("--start", required=True)
    b.add_argument("--end", required=True)
    b.add_argument("--stretch", type=float, default=2.95)
    b.add_argument("--out", required=True)
    g_ = sub.add_parser("budget")
    g_.add_argument("--games", required=True)
    g_.add_argument("--gameday", required=True, help="ET gameday of the slate, e.g. 2026-12-06")
    g_.add_argument("--gaps-min", nargs="+", type=float, default=[2, 3, 5, 6, 10, 15, 20])
    r_ = sub.add_parser("replay")
    r_.add_argument("--timeline", required=True)
    r_.add_argument("--games", required=True)
    r_.add_argument("--timer", default="remaining")
    r_.add_argument("--arith", action="store_true", help="W149.4: set PM_NFL_INPLAY_ARITH_SOURCE=apisports for the replay")
    r_.add_argument("--root", default=None, help="scratch shadow dir (default: a fresh temp dir)")
    args = a.parse_args(argv)
    if args.cmd == "build":
        games = load_games(args.pbp, args.games, args.days)
        tl = build_timeline(games, datetime.fromisoformat(args.start), datetime.fromisoformat(args.end), args.stretch)
        Path(args.out).write_text(json.dumps(tl))
        print(json.dumps({"games": len(games), "ticks": len(tl), "ticks_with_live_games": sum(1 for x in tl if x["payload"]["results"])}))
        return 0
    if args.cmd == "budget":
        text = Path(args.games).read_text()  # ledger-read-ok: nflverse schedule CSV
        ks = kickoffs_for(text, args.gameday)
        d0 = datetime.fromisoformat(args.gameday + "T17:00:00+00:00")
        end = d0 + timedelta(hours=14)        # cron window 17:00Z -> 07:00Z next day
        print(f"{len(ks)} games on {args.gameday}: " + ", ".join(f"{k:%H:%MZ}" for k in ks))
        print("T5 only (poll_due):", json.dumps(simulate_union(ks, d0, end, None), sort_keys=True))
        print("T5 + ARITH switch ON (poll_due arith=True, one call serves both):", json.dumps(simulate_union(ks, d0, end, None, arith=True), sort_keys=True))
        for g in args.gaps_min:
            print(f"full-game cadence {g:g} min + T5:", json.dumps(simulate_union(ks, d0, end, g * 60.0), sort_keys=True))
        return 0
    root = Path(args.root) if args.root else Path(tempfile.mkdtemp(prefix="nfl_t5_dryrun_"))
    tl = json.loads(Path(args.timeline).read_text())  # ledger-read-ok: one synthetic timeline JSON
    print(json.dumps(replay(tl, Path(args.games).read_text(), root, args.timer, args.arith), sort_keys=True, indent=1))
    print(f"shadow dir: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
