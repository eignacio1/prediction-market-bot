"""C1 -- NFL live scoreboard from API-Football (API-Sports, v1.american-football.api-sports.io), free plan (W142.6, GG-2037 b).

Why: ESPN's site API 403s the box (GG-2037), the operator ruled no routing around it (12-03) and chose API-Sports as the permitted
source with its own terms (SW-10 D5). Same key as the NBA client (``API_SPORTS_KEY``), but the football API keeps its OWN 100 / day
counter (read 12-04: /status 0 of 100 while the NBA host had used 49), so this module keeps its own budget file.

What one call returns (READ 12-04 from the box; the shape below is observed, not remembered):
  ``GET /games?live=all`` (one call, every game in progress, all leagues: filter ``league.id == 1`` = NFL) and
  ``GET /games?date=YYYY-MM-DD`` (no league / season parameter: with them the free plan answers "no access to this season, try 2022
  to 2024"; date-only is served for the current season, inside a window of the day before to the day after today).
  Per game: ``game.status.short`` (NS, Q1, Q2, HT, Q3, Q4, OT, FT, ...), ``game.status.timer`` (null on a finished game; its unit
  during play is NOT verified), ``scores.{home,away}.{quarter_1..4, overtime, total}``, ``game.date.timestamp`` (kickoff, UTC).
  It carries NO down, distance, yard line, possession, play clock or update stamp. ``/games/events`` lists scoring plays only.

So the state is score + quarter + a one-minute-resolution clock. The pricer takes it with the drive term OFF (possession "", no yards,
down 0), a different model from EXP-NFLINPLAY-001's, declared in EXP-NFLINPLAY-002.

Pre-game line: ESPN ``summary`` (pickcenter) is 403 on the box, so M and T come from the nflverse schedule (``spread_line`` positive =
home favoured, ``total_line``), cached at first sight before kickoff and stamped with our own clock; a game first seen after kickoff has
``line_pre_kickoff`` false and is excluded from the judged set (same rule as the ESPN path).

Budget: every attempt counts; routine polls stop at SOFT_CAP (80), nothing ever goes past HARD_CAP (90). The server's
``x-ratelimit-requests-remaining`` header, when present, overrides the local count (NflBudget inherits ``sync_remaining``).
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from prediction_market_bot.c1_signal_ingestion.nba_apisports import (  # noqa: F401 - re-exported
    ApiSportsError, Budget, BudgetExhausted, Client, NoKey, load_key)

HOST = "https://v1.american-football.api-sports.io"
NFL_LEAGUE_ID = 1
SOFT_CAP, HARD_CAP = 80, 90
CACHE_DIR = Path("data/raw/nfl_apisports")
SCHEDULE_URL = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"
SCHEDULE_TTL_S = 3600.0
LIVE_STATUSES = frozenset({"Q1", "Q2", "HT", "Q3", "Q4", "OT"})
TIMER_ENV = "PM_NFL_INPLAY_TIMER"      # "remaining" | "elapsed": set by the window after reading the first live capture
QUARTER_S = 900.0

# Poll cadence (seconds between calls). FINE inside the late-game window, COARSE while a game is in play earlier.
FINE_GAP_S, COARSE_GAP_S = 360.0, 1800.0     # cron ticks every 120 s: these are the real cadences, 6 min and 30 min
GAP_SLACK_S = 30.0                      # the cron ticks every 2 minutes; a poll is due when the gap is within this of elapsed
FINE_FROM_H, FINE_TO_H = 2 + 10 / 60, 3 + 25 / 60     # hours after kickoff: Q4 starts ~2h20 in, ends ~3h10 (observed range)
WINDOW_END_H = 4.25                     # no poll more than this long after a kickoff

# API-Sports team name -> nflverse / Kalshi code (Kalshi shares nflverse's LA, WAS, JAX, LV).
TEAM_CODE = {
    "Arizona Cardinals": "ARI", "Atlanta Falcons": "ATL", "Baltimore Ravens": "BAL", "Buffalo Bills": "BUF",
    "Carolina Panthers": "CAR", "Chicago Bears": "CHI", "Cincinnati Bengals": "CIN", "Cleveland Browns": "CLE",
    "Dallas Cowboys": "DAL", "Denver Broncos": "DEN", "Detroit Lions": "DET", "Green Bay Packers": "GB",
    "Houston Texans": "HOU", "Indianapolis Colts": "IND", "Jacksonville Jaguars": "JAX", "Kansas City Chiefs": "KC",
    "Las Vegas Raiders": "LV", "Los Angeles Chargers": "LAC", "Los Angeles Rams": "LA", "Miami Dolphins": "MIA",
    "Minnesota Vikings": "MIN", "New England Patriots": "NE", "New Orleans Saints": "NO", "New York Giants": "NYG",
    "New York Jets": "NYJ", "Philadelphia Eagles": "PHI", "Pittsburgh Steelers": "PIT", "San Francisco 49ers": "SF",
    "Seattle Seahawks": "SEA", "Tampa Bay Buccaneers": "TB", "Tennessee Titans": "TEN", "Washington Commanders": "WAS",
}
_NFLVERSE_ALIAS = {"LAR": "LA", "WSH": "WAS", "JAC": "JAX", "OAK": "LV", "SD": "LAC", "STL": "LA"}


class NflBudget(Budget):
    soft_cap, hard_cap = SOFT_CAP, HARD_CAP


class NflClient(Client):
    HOST = HOST


@dataclass(frozen=True)
class Game:
    api_id: int
    status: str
    timer: Optional[str]
    kickoff_utc: datetime
    home: str
    away: str
    home_total: Optional[int]
    away_total: Optional[int]
    quarters_home: tuple
    quarters_away: tuple

    @property
    def live(self) -> bool:
        return self.status in LIVE_STATUSES


def parse_games(payload: dict) -> tuple[list[Game], list[str]]:
    """(NFL games, unmapped team names). A game with a team name outside TEAM_CODE is reported, never guessed or dropped silently;
    a record missing a field the parser needs raises ApiSportsError (the pass logs BLIND with it)."""
    out: list[Game] = []
    unmapped: list[str] = []
    for r in payload.get("response") or []:
        try:
            if (r["league"] or {}).get("id") != NFL_LEAGUE_ID:
                continue
            g, t, sc = r["game"], r["teams"], r["scores"]
            hn, an = t["home"]["name"], t["away"]["name"]
            if hn not in TEAM_CODE or an not in TEAM_CODE:
                unmapped += [n for n in (hn, an) if n not in TEAM_CODE]
                continue
            q = lambda side: tuple(sc[side].get(f"quarter_{i}") for i in (1, 2, 3, 4))   # noqa: E731
            out.append(Game(int(g["id"]), str(g["status"]["short"]), g["status"].get("timer"),
                            datetime.fromtimestamp(int(g["date"]["timestamp"]), timezone.utc), TEAM_CODE[hn], TEAM_CODE[an],
                            sc["home"].get("total"), sc["away"].get("total"), q("home"), q("away")))
        except (KeyError, TypeError, ValueError) as e:
            raise ApiSportsError(f"unexpected game record: {type(e).__name__}: {e}") from None
    return out, unmapped


def _quarter_remaining(timer: Any, semantics: Optional[str]) -> Optional[float]:
    """Seconds left IN THE CURRENT QUARTER from the API timer, only under an explicitly declared meaning (None otherwise)."""
    if semantics not in ("remaining", "elapsed") or timer is None:
        return None
    s = str(timer).strip()
    try:
        if ":" in s:
            m, sec = s.split(":", 1)
            if not 0 <= int(sec) <= 59:      # W156.3: "7:75" is not a clock reading (it parsed as 495 s)
                return None
            val = int(m) * 60.0 + int(sec)
        else:
            val = float(int(s)) * 60.0
    except ValueError:
        return None
    if not 0.0 <= val <= QUARTER_S:
        return None
    return val if semantics == "remaining" else QUARTER_S - val


def secs_left_q4(status: str, timer: Any, semantics: Optional[str]) -> Optional[float]:
    """Seconds left in regulation from a Q4 status and the API timer, ONLY under an explicitly declared timer meaning.
    ``semantics`` None (unverified) -> None: no price is made from a clock whose unit was never read from a live game.
    The timer is an integer count of minutes or "M:SS"; anything else, or a value outside 0..15, -> None."""
    if status != "Q4":
        return None
    return _quarter_remaining(timer, semantics)


_QUARTERS_AFTER = {"Q1": 3, "Q2": 2, "Q3": 1, "Q4": 0}


def secs_left_regulation(status: str, timer: Any, semantics: Optional[str]) -> Optional[float]:
    """W149.4 (EXP-NFLINPLAY-003): seconds left in regulation in Q1-Q4 = (4 - quarter) x 900 + the quarter's remaining seconds, under
    the same declared-unit rule as ``secs_left_q4`` (undeclared / unparseable -> None). HT, OT and anything else -> None: no row."""
    n = _QUARTERS_AFTER.get(status)
    if n is None:
        return None
    within = _quarter_remaining(timer, semantics)
    return None if within is None else n * QUARTER_S + within


# ---------------------------------------------------------------- nflverse schedule (kickoffs + pre-game lines)
def parse_schedule(text: str) -> list[dict]:
    """Games with a kickoff, a spread_line and a total_line, from nflverse ``games.csv`` text. Kickoff = gameday + gametime
    (US/Eastern). Rows without any of the three are not returned (a game with no line is not priceable)."""
    from zoneinfo import ZoneInfo
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        try:
            day, hhmm = row["gameday"], row["gametime"]
            ko = datetime.strptime(f"{day} {hhmm}", "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)
            sp, tl = float(row["spread_line"]), float(row["total_line"])
        except (KeyError, ValueError, TypeError):
            continue
        home, away = (_NFLVERSE_ALIAS.get(row[k], row[k]) for k in ("home_team", "away_team"))
        out.append({"kickoff_utc": ko.isoformat(), "home": home, "away": away, "spread_line": sp, "total_line": tl})
    return out


def slate_around(schedule: list[dict], now: datetime, days: float = 2.0) -> list[dict]:
    lo, hi = now - timedelta(days=days), now + timedelta(days=days)
    return [g for g in schedule if lo <= datetime.fromisoformat(g["kickoff_utc"]) <= hi]


# ---------------------------------------------------------------- cadence
def poll_due(now: datetime, slate: list[dict], last_call_utc: Optional[datetime], last_games: list[dict],
             arith: bool = False) -> tuple[bool, str, float]:
    """(due, reason, gap_s). Pure function of the clock, the schedule and the previous call, so it can be simulated.
    * no game inside [kickoff, kickoff + WINDOW_END_H] and none seen live in the last call -> never due
    * FINE gap while any game is inside [kickoff + FINE_FROM_H, kickoff + FINE_TO_H], or the last call saw a game in Q4 / OT
    * COARSE gap otherwise inside a window (finds games that start late / run long without paying the fine rate).
    * ``arith`` (W149.4, EXP-NFLINPLAY-003, switch PM_NFL_INPLAY_ARITH_SOURCE): FINE_GAP_S (6 min) across the whole window
      [kickoff, kickoff + WINDOW_END_H]. Default False keeps every result above byte-identical."""
    in_window = False
    fine = False
    for g in slate:
        h = (now - datetime.fromisoformat(g["kickoff_utc"])).total_seconds() / 3600.0
        if 0.0 <= h <= WINDOW_END_H:
            in_window = True
            if FINE_FROM_H <= h <= FINE_TO_H:
                fine = True
    if any(x.get("status") in ("Q4", "OT") for x in last_games):
        fine, in_window = True, True
    if not in_window:
        return False, "no_game_window", 0.0
    gap = FINE_GAP_S if (fine or arith) else COARSE_GAP_S
    if last_call_utc is not None and (now - last_call_utc).total_seconds() < gap - GAP_SLACK_S:
        return False, "gap_not_elapsed", gap
    return True, "fine_late_game" if fine else ("arith_six_min" if arith else "coarse_in_play"), gap


def simulate_day(kickoffs_utc: list[datetime], start: datetime, end: datetime, tick_s: float = 120.0) -> dict:
    """Calls a day costs under ``poll_due`` with cron ticks every ``tick_s`` and every game assumed to run 3h15 (Q4 seen from 2h20).
    Used by the fit test and the handoff numbers; no network."""
    slate = [{"kickoff_utc": k.isoformat()} for k in kickoffs_utc]
    now, last, calls, fine_calls = start, None, 0, 0
    while now <= end:
        games = []
        for k in kickoffs_utc:       # a game "in Q4" for the adaptive extension, from 2h20 to 3h15 after its kickoff
            h = (now - k).total_seconds() / 3600.0
            if 2 + 20 / 60 <= h <= 3.25:
                games.append({"status": "Q4"})
        due, why, _ = poll_due(now, slate, last, games if last is not None else [])
        if due and calls < SOFT_CAP:
            calls += 1
            fine_calls += why == "fine_late_game"
            last = now
        now += timedelta(seconds=tick_s)
    return {"calls": calls, "fine_calls": fine_calls, "coarse_calls": calls - fine_calls}


def store_json(path: Path, obj: Any) -> None:
    from prediction_market_bot.atomic_io import atomic_write_text
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(obj, sort_keys=True))
