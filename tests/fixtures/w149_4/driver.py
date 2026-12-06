"""W149.4 fixture driver: one synthetic game walked through Q1..OT at 2-minute cron ticks over a runner module ``r``.
Used twice: once against the BASE runner (commit bd5e52a, before the ARITH switch) to write the golden files, and by the test against the
current runner with the switch OFF. Same inputs, so the outputs must be byte-identical (EXP-NFLINPLAY-003 build rule)."""
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

UTC = timezone.utc
KO = datetime(2026, 12, 6, 18, 0, tzinfo=UTC)            # 13:00 ET
CSV = ("gameday,gametime,home_team,away_team,spread_line,total_line\n"
       "2026-12-06,13:00,KC,ARI,6.5,47.5\n2026-12-06,16:25,LA,SEA,-3.0,44.5\n")
# (minutes after kickoff the phase starts, status, minutes of the quarter, quarter number)
PHASES = [(0, "Q1", 45, 1), (45, "Q2", 45, 2), (90, "HT", 13, None), (103, "Q3", 47, 3), (150, "Q4", 45, 4), (195, "OT", 10, None)]


def game_at(mins: float, gid: int = 21700):
    """The API-Sports game record at ``mins`` after kickoff, or None before kickoff / after the game (absent from live=all)."""
    if mins < 0 or mins >= 205:
        return None
    for start, status, length, q in reversed(PHASES):
        if mins >= start:
            frac = (mins - start) / length
            timer = None if q is None else str(max(0, math.ceil(15 * (1 - frac))))        # whole minutes REMAINING (synthetic)
            hs, as_ = int(mins // 22) * 3, int(mins // 31) * 3 + 1
            z = {f"quarter_{i}": None for i in (1, 2, 3, 4)}
            return {"game": {"id": gid, "stage": "Regular Season", "week": "Week 14", "date": {"timezone": "UTC", "timestamp": int(KO.timestamp())},
                             "venue": {"name": None, "city": None}, "status": {"short": status, "long": status, "timer": timer}},
                    "league": {"id": 1, "name": "NFL", "season": "2026"},
                    "teams": {"home": {"id": 1, "name": "Kansas City Chiefs"}, "away": {"id": 2, "name": "Arizona Cardinals"}},
                    "scores": {"home": {**z, "overtime": None, "total": hs}, "away": {**z, "overtime": None, "total": as_}}}
    return None


def _mk(ticker, bid, ask, strike=None):
    d = {"ticker": ticker, "event_ticker": ticker.rpartition("-")[0], "yes_bid_dollars": str(bid), "yes_ask_dollars": str(ask)}
    if strike is not None:
        d["floor_strike"] = strike
    return d


MARKETS = {
    "KXNFLGAME": [_mk("KXNFLGAME-26DEC06ARIKC-KC", 0.80, 0.82), _mk("KXNFLGAME-26DEC06ARIKC-ARI", 0.17, 0.19)],
    "KXNFLSPREAD": [_mk("KXNFLSPREAD-26DEC06ARIKC-KC3", 0.55, 0.58, 2.5)],
    "KXNFLTOTAL": [_mk("KXNFLTOTAL-26DEC06ARIKC-38", 0.5, 0.53, 37.5)],
    "KXNFLTEAMTOTAL": [_mk("KXNFLTEAMTOTAL-26DEC06ARIKC-KC24", 0.3, 0.33, 23.5)],
}


def make_io(r, tick):
    class FakeIo(r.ApiSportsIo):
        def __init__(self):
            self.live_calls = 0

        def now(self):
            return tick["now"]

        def live(self):
            self.live_calls += 1
            g = game_at((tick["now"] - KO).total_seconds() / 60.0)
            return {"errors": [], "results": 1 if g else 0, "response": [g] if g else []}

        def schedule_text(self):
            return CSV

        def markets(self, et):
            return MARKETS.get(et.split("-")[0], [])
    return FakeIo()


def run_day(r, root: Path, env: dict, start_min: int = -60, end_min: int = 270) -> dict:
    """Every 2-minute cron tick from ``start_min`` to ``end_min`` after kickoff. Returns {"calls": n, "ticks": n}."""
    r._git_sha = lambda: "fixture"                       # the real one shells out to git
    tick = {"now": KO + timedelta(minutes=start_min)}
    io = make_io(r, tick)
    n = 0
    while tick["now"] <= KO + timedelta(minutes=end_min):
        r.run_pass_apisports(root, io, run_id=f"FIX-{n:04d}", env=env)
        tick["now"] += timedelta(minutes=2)
        n += 1
    return {"calls": io.live_calls, "ticks": n}


def snapshot(root: Path) -> dict:
    return {p.name: p.read_bytes().decode() for p in sorted(root.glob("*")) if p.is_file()}
