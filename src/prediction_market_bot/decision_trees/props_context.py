"""W175.5: six context leaves for a player-prop row (12_EXPLORATORY/props_context/SPEC.md). Logged only (GG-2079): nothing here
prices, sizes, routes or reads the outcome of the game being priced.

``props_context`` is pure: the same arguments give the same answer. Point in time: a game counts only if it STARTED four hours or
more before the decision time (W171.5), a PAM record only if it was effective and recorded by the decision date, and a Muse row
only if its ``snapshot_at_utc`` is before the decision time. An unknown leaf is ``"unknown"`` with a reason; there is no default.
Muse text is data: it is matched against player names and never read as anything else. ``load_*`` below are the only file readers.
"""
from __future__ import annotations

import dataclasses as dc
import datetime as dt
import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Optional, Sequence

from ..nfl_engine.player_layer import inactives_as_of
from ..pam.store import resolve_as_of
from .pam_splits import MIN_TOP, MIXED, UNKNOWN, NBA_FAMILIES

LEAVES = ("player_type", "role", "opp_defence", "fav", "mate_out", "usage_trend")
KNOWN_AFTER = dt.timedelta(hours=4)
MIN_TEAM_GAMES, MIN_TREND_GAMES, TREND_N = 5, 6, 3
BAND, SHRINK_GAMES, TOP_N = 0.10, 10, 3
MUSE_MAX_AGE = dt.timedelta(days=3)
_SUFFIX = re.compile(r"\s+(jr|sr|ii|iii|iv|v)\.?$", re.IGNORECASE)
# Names the market or Muse writes differently from the stats feed (W174.2's two, then the two misses the W175.5 coverage run listed).
ALIASES: dict = {"hollywoodbrown": "marquisebrown", "bamknight": "zonovanknight",
                 "drewogletree": "andrewogletree", "yegorchinakhov": "egorchinakhov"}


def name_key(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode().strip()
    key = re.sub(r"[^a-z]", "", _SUFFIX.sub("", plain).lower())
    return ALIASES.get(key, key)


def season_of(t: dt.datetime) -> int:
    return t.year if t.month >= 8 else t.year - 1


@dc.dataclass(frozen=True)
class Game:
    gid: str
    start: dt.datetime  # tz-aware UTC
    home: str
    away: str
    home_score: float
    away_score: float


@dc.dataclass(frozen=True)
class Line:
    """One player's game: ``scored`` = goals, touchdowns or NBA points; ``usage`` = NHL ice seconds, NFL share of team targets +
    carries, or NBA minutes."""
    gid: str
    team: str
    pid: str
    scored: float
    usage: float


@dc.dataclass
class SportData:
    sport: str  # "nfl" | "nhl" | "nba"
    games: Sequence[Game] = ()
    lines: Sequence[Line] = ()
    names: Mapping[str, str] = dc.field(default_factory=dict)  # player id -> full name
    pam: Sequence = ()  # PamRecord
    muse_dir: Optional[Path] = None  # snapshots/live/<sport>

    def __post_init__(self):
        self.by_team = defaultdict(list)
        for g in sorted(self.games, key=lambda g: g.start):
            self.by_team[(season_of(g.start), g.home)].append(g)
            self.by_team[(season_of(g.start), g.away)].append(g)
        self.by_game = defaultdict(list)
        for x in self.lines:
            self.by_game[x.gid].append(x)
        self.by_key = defaultdict(set)
        for pid, n in self.names.items():
            self.by_key[name_key(n)].add(pid)
        self.by_pid = defaultdict(list)
        for r in self.pam:
            self.by_pid[r.player_id].append(r)

    def team_games(self, team: str, season: int, cutoff: dt.datetime) -> list:
        return [g for g in self.by_team.get((season, team), ()) if g.start <= cutoff]


def find_player(data: SportData, player: str, team_pids: set) -> tuple:
    """(pid, None) or (None, reason). Team players first, then a name unique in the sport, then initial + last name on the team."""
    key = name_key(player)
    same = data.by_key.get(key, set())
    for pool in (same & team_pids, same):
        if len(pool) == 1:
            return next(iter(pool)), None
    if len(same) > 1:
        return None, "name_ambiguous"
    words = [w for w in (name_key(w) for w in player.split()) if w]
    if len(words) > 1:
        hit = [p for p in team_pids if name_key(data.names.get(p, "")).endswith(words[-1])
               and name_key(data.names.get(p, "")).startswith(words[0][0])]
        if len(hit) == 1:
            return hit[0], None
    return None, "name_not_matched"


def _player_type(data: SportData, pid, why_no_pid, day: dt.date) -> tuple:
    if pid is None:
        return UNKNOWN, why_no_pid
    r = resolve_as_of(data.by_pid.get(pid, []), data.sport, pid, day, known_at=day)
    if r is None:
        return UNKNOWN, "no_pam_record"
    top = max(r.archetypes, key=lambda a: a.weight)
    if top.weight < MIN_TOP:
        return MIXED, None
    return (NBA_FAMILIES.get(top.id, UNKNOWN), None) if data.sport == "nba" else (top.id, None)


def _totals(data: SportData, games: list, team: str) -> tuple:
    scored, usage = defaultdict(float), defaultdict(float)
    for g in games:
        for x in data.by_game.get(g.gid, ()):
            if x.team == team:
                scored[x.pid] += x.scored
                usage[x.pid] += x.usage
    return scored, usage


def _top(values: Mapping) -> set:
    """Ids with a value above zero that is at least the third largest."""
    v = sorted((x for x in values.values() if x > 0), reverse=True)
    return {p for p, x in values.items() if v and x >= v[:TOP_N][-1]}


def _scored_allowed(data: SportData, team: str, season: int, cutoff: dt.datetime) -> tuple:
    games = data.team_games(team, season, cutoff)
    return sum(x.scored for g in games for x in data.by_game.get(g.gid, ()) if x.team != team), len(games)


def _opp_defence(data: SportData, opponent: str, season: int, cutoff: dt.datetime) -> tuple:
    allowed, n = _scored_allowed(data, opponent, season, cutoff)
    if not n:
        return UNKNOWN, "no_opponent_games"
    all_teams = [_scored_allowed(data, t, season, cutoff) for s, t in list(data.by_team) if s == season]
    league = sum(a for a, _ in all_teams) / max(1, sum(m for _, m in all_teams))
    if not league:
        return UNKNOWN, "no_league_scores"
    ratio = (allowed + SHRINK_GAMES * league) / ((n + SHRINK_GAMES) * league) - 1
    return ("leaky" if ratio >= BAND else "tight" if ratio <= -BAND else "neutral"), None


def _margin(games: list, team: str) -> float:
    return sum((g.home_score - g.away_score) * (1 if g.home == team else -1) for g in games) / len(games)


def _fav(data: SportData, team: str, opponent: str, season: int, cutoff: dt.datetime) -> tuple:
    mine, theirs = data.team_games(team, season, cutoff), data.team_games(opponent, season, cutoff)
    if min(len(mine), len(theirs)) < MIN_TEAM_GAMES:
        return UNKNOWN, "fewer_than_5_games"
    a, b = _margin(mine, team), _margin(theirs, opponent)
    if a == b:
        return UNKNOWN, "equal_margin"
    return ("favourite" if a > b else "underdog"), None


def _usage_trend(data: SportData, games: list, team: str, pid) -> tuple:
    used = [x.usage for g in games for x in data.by_game.get(g.gid, ()) if x.team == team and x.pid == pid]
    if len(used) < MIN_TREND_GAMES:
        return UNKNOWN, "fewer_than_6_games"
    before = sum(used[:-TREND_N]) / (len(used) - TREND_N)
    if not before:
        return UNKNOWN, "no_earlier_usage"
    ratio = sum(used[-TREND_N:]) / TREND_N / before - 1
    return ("up" if ratio >= BAND else "down" if ratio <= -BAND else "flat"), None


def _stamp(s) -> Optional[dt.datetime]:
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else None


@lru_cache(maxsize=4)
def _lineup_rows(directory: str) -> tuple:
    out = []
    for f in sorted(Path(directory).glob("lineups-*.jsonl")):
        for line in f.read_text().splitlines():  # ledger-read-ok: repo-tracked Muse snapshot, capped at 1 MB a file
            r = json.loads(line) if line.strip() else {}
            at = _stamp(r.get("snapshot_at_utc"))
            if at and r.get("home_team") and r.get("away_team"):
                out.append((at, r))
    return tuple(out)


def _nba_mate_out(data: SportData, player: str, team: str, decided_at: dt.datetime) -> tuple:
    """``team`` is the full name Muse writes. Key teammate: top 3 by listed minutes over the lineup rows written before now."""
    best, minutes = None, {}
    for at, r in _lineup_rows(str(data.muse_dir)):
        side = "home" if r["home_team"] == team else "away" if r["away_team"] == team else None
        if side is None or at >= decided_at:
            continue
        for p in r.get(f"{side}_starters_detail") or []:
            if isinstance(p.get("min"), (int, float)):
                minutes[name_key(p.get("name", ""))] = float(p["min"])
        if decided_at - at <= MUSE_MAX_AGE and (best is None or at >= best[0]):
            best = (at, side, r)
    if best is None:
        return UNKNOWN, "no_lineup_file_before_decision"
    out = (best[2].get("out_list") or {}).get(best[1])
    if not isinstance(out, list):
        return UNKNOWN, "no_out_list"
    key = _top(minutes) - {name_key(player)}
    if not key:
        return UNKNOWN, "no_team_history"
    return ("key_out" if key & {name_key(str(s).split(",")[0]) for s in out} else "full"), None


def _nfl_mate_out(data: SportData, pid, team: str, opponent: str, games: list, decided_at: dt.datetime) -> tuple:
    listed, stamp = inactives_as_of(data.muse_dir, decided_at, team, opponent)
    if stamp is None:
        listed, stamp = inactives_as_of(data.muse_dir, decided_at, opponent, team)
    if stamp is None or team not in listed:
        return UNKNOWN, "no_inactives_file_before_decision"
    scored, usage = _totals(data, games, team)
    key = (_top(scored) | _top(usage)) - {pid}
    if not key:
        return UNKNOWN, "no_team_history"
    out = {name_key(n) for n in listed[team]}
    return ("key_out" if out & {name_key(data.names.get(p, "")) for p in key} else "full"), None


def props_context(player: str, team: str, opponent: str, start: dt.datetime, decided_at: dt.datetime, data: SportData) -> dict:
    """{leaf: value for each of LEAVES, "why": {leaf: reason for each unknown}, "pid": matched id or None}. The sport is
    ``data.sport``. ``team`` / ``opponent`` are the codes ``data.games`` uses (NBA: the full names Muse writes)."""
    if start.tzinfo is None or decided_at.tzinfo is None:
        raise ValueError("start and decided_at must be timezone-aware")
    cutoff = min(decided_at, start) - KNOWN_AFTER
    season = season_of(start)
    games = data.team_games(team, season, cutoff)
    team_pids = {x.pid for g in games for x in data.by_game.get(g.gid, ()) if x.team == team}
    if not team_pids:  # first games of a season: last season's team list identifies the name, nothing else
        team_pids = {x.pid for g in data.team_games(team, season - 1, cutoff) for x in data.by_game.get(g.gid, ()) if x.team == team}
    pid, why_no_pid = find_player(data, player, team_pids)

    out = {"player_type": _player_type(data, pid, why_no_pid, decided_at.astimezone(dt.timezone.utc).date())}
    if data.sport == "nba" and not data.games:  # no box store handed in: the game-log leaves have nothing to read
        no_log = (UNKNOWN, "no_game_log")
        out.update(role=no_log, opp_defence=no_log, fav=no_log, usage_trend=no_log)
        out["mate_out"] = (_nba_mate_out(data, player, team, decided_at) if data.muse_dir
                           else (UNKNOWN, "no_muse_directory"))
    else:
        if pid is None:
            out["role"] = out["usage_trend"] = (UNKNOWN, why_no_pid)
        else:
            scored, _ = _totals(data, games, team)
            out["role"] = ((UNKNOWN, "fewer_than_5_games") if len(games) < MIN_TEAM_GAMES
                           else (("star" if pid in _top(scored) else "depth"), None))
            out["usage_trend"] = _usage_trend(data, games, team, pid)
        out["opp_defence"] = _opp_defence(data, opponent, season, cutoff)
        out["fav"] = _fav(data, team, opponent, season, cutoff)
        if data.sport == "nba":  # W176.4: ``usage`` is minutes; a caller with injury reports overrides mate_out (props_context_data)
            out["mate_out"] = (_nba_mate_out(data, player, team, decided_at) if data.muse_dir
                               else (UNKNOWN, "no_muse_directory"))
        elif data.sport == "nhl":
            out["mate_out"] = (UNKNOWN, "no_muse_skater_availability")
        elif data.muse_dir is None:
            out["mate_out"] = (UNKNOWN, "no_muse_directory")
        else:
            out["mate_out"] = _nfl_mate_out(data, pid, team, opponent, games, decided_at)
    leaves = {k: out[k][0] for k in LEAVES}
    return {**leaves, "why": {k: out[k][1] for k in LEAVES if out[k][0] == UNKNOWN}, "pid": pid}


# ---------------------------------------------------------------- loaders (the only file readers; pandas imported here)

NHL_TO_MARKET = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}  # event-store code -> the code Kalshi writes


def load_nhl(store, seasons: Sequence[int]) -> tuple:
    """(games, lines, names) from the NHL event store parquet. Only finished regular-season and playoff games."""
    import pandas as pd

    games, lines, names = [], [], {}
    for y in seasons:
        side = {}
        # ledger-read-ok: one season file of a fixed pull, offline loader; not on any cron (hook not wired)
        for g in pd.read_parquet(Path(store) / f"games_{y}.parquet").itertuples():
            if g.game_type not in (2, 3) or pd.isna(g.home_score):
                continue
            home, away = NHL_TO_MARKET.get(g.home, g.home), NHL_TO_MARKET.get(g.away, g.away)
            side[int(g.game_id)] = {True: home, False: away}
            games.append(Game(str(int(g.game_id)), _stamp(g.start_time_utc), home, away, float(g.home_score), float(g.away_score)))
        # ledger-read-ok: one season file of a fixed pull, offline loader; not on any cron (hook not wired)
        for r in pd.read_parquet(Path(store) / f"box_players_{y}.parquet").itertuples():
            gid = int(r.game_id)
            if gid in side and r.toi_s == r.toi_s and r.toi_s > 0:
                lines.append(Line(str(gid), side[gid][bool(r.is_home)], str(int(r.player_id)),
                                  float(r.goals) if r.goals == r.goals else 0.0, float(r.toi_s)))
        # ledger-read-ok: one season file of a fixed pull, offline loader; not on any cron (hook not wired)
        for r in pd.read_parquet(Path(store) / f"rosters_{y}.parquet").itertuples():
            names[str(int(r.player_id))] = f"{r.first} {r.last}"
    return games, lines, names


NFL_PBP_COLS = ("game_id", "posteam", "home_team", "away_team", "home_score", "away_score", "rush_attempt", "pass_attempt",
                "sack", "rusher_player_id", "receiver_player_id", "touchdown", "td_team", "td_player_id")


def load_nfl(pbp_files: Sequence, kickoffs: Mapping[str, dt.datetime], roster_files: Sequence) -> tuple:
    """(games, lines, names) from nflverse play-by-play parquet. ``kickoffs`` = {game_id: UTC kickoff}; a game without one is skipped."""
    import pandas as pd

    games, lines, names = [], [], {}
    for f in pbp_files:
        # ledger-read-ok: one season file of a fixed pull, offline loader; not on any cron (hook not wired)
        p = pd.read_parquet(f, columns=list(NFL_PBP_COLS))
        p = p[p["game_id"].isin(kickoffs)]
        for gid, g in p.groupby("game_id", sort=False):
            first = g.iloc[0]
            if pd.isna(first["home_score"]):
                continue
            games.append(Game(gid, kickoffs[gid], first["home_team"], first["away_team"],
                              float(first["home_score"]), float(first["away_score"])))
            touches, tds = defaultdict(float), defaultdict(float)
            for r in g.itertuples():
                if r.rush_attempt == 1 and isinstance(r.rusher_player_id, str):
                    touches[(r.posteam, r.rusher_player_id)] += 1
                if r.pass_attempt == 1 and r.sack != 1 and isinstance(r.receiver_player_id, str):
                    touches[(r.posteam, r.receiver_player_id)] += 1
                if r.touchdown == 1 and isinstance(r.td_player_id, str):
                    tds[(r.td_team, r.td_player_id)] += 1
            total = defaultdict(float)
            for (team, _), n in touches.items():
                total[team] += n
            for team, pid in sorted(set(touches) | set(tds)):
                share = touches.get((team, pid), 0.0) / total[team] if total[team] else 0.0
                lines.append(Line(gid, team, pid, tds.get((team, pid), 0.0), share))
    for f in roster_files:
        # ledger-read-ok: one season file of a fixed pull, offline loader; not on any cron (hook not wired)
        r = pd.read_parquet(f).dropna(subset=["gsis_id", "full_name"])
        names.update(zip(r["gsis_id"], r["full_name"]))
    return games, lines, names
