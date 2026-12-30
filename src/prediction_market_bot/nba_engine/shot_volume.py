"""W184.4: recent form in what a player TRIES, never in what went in. A multiplier on a per-minute mean: the last five and ten
games' opportunity per minute against the season's, each pulled toward season by its own minutes. Pure; the offline judge and
the box call the same functions. Behind PM_NBA_TRIES (default OFF). See 12_EXPLORATORY/per_minute_184/SPEC.md.

Opportunity per stat (box score only, so live can compute it): points FGA + 0.44 FTA; threes 3PA; rebounds the game's missed
field goals x the player's share of 48 minutes; assists his team-mates' field-goal attempts x the same share."""
from __future__ import annotations

import os
from datetime import date
from typing import Mapping, Optional, Sequence

SWITCH = "PM_NBA_TRIES"
VERSION = "tries_v1"
STATS = ("points", "rebounds", "assists", "threes")
WINDOWS = (5, 10)
LO, HI = 0.85, 1.15


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def opportunity(stat: str, g: Mapping) -> Optional[float]:
    """One game's opportunity from {min, fga, fta, tpa, team_fga, game_miss}; None where the box lacks a number."""
    try:
        if stat == "points":
            return g["fga"] + 0.44 * g["fta"]
        if stat == "threes":
            return float(g["tpa"])
        if stat == "rebounds":
            return g["game_miss"] * g["min"] / 48.0
        return max(g["team_fga"] - g["fga"], 0.0) * g["min"] / 48.0
    except (KeyError, TypeError):
        return None


def deviations(history: Sequence[tuple], k: float) -> tuple:
    """(d5, d10) from [(minutes, opportunity)] oldest first, this season only, games before tonight. A window he has not filled
    yet, or a season with no opportunity, adds 0."""
    total_m = sum(m for m, _o in history)
    total_o = sum(o for _m, o in history)
    out = []
    for w in WINDOWS:
        if len(history) <= w or total_m <= 0 or total_o <= 0:      # with w games or fewer the window IS the season
            out.append(0.0)
            continue
        m = sum(x for x, _o in history[-w:])
        o = sum(y for _x, y in history[-w:])
        out.append(0.0 if m <= 0 else (m / (m + k)) * ((o / m) / (total_o / total_m) - 1.0))
    return tuple(out)


def factor(history: Sequence[tuple], k: float, a: float, b: float) -> float:
    d5, d10 = deviations(history, k)
    return min(max(1.0 + a * d5 + b * d10, LO), HI)


def multiplier(games: Sequence[Mapping], stat: str, coef: Mapping[str, Mapping[str, float]]) -> float:
    """The factor for one stat from a player's games (oldest first). 1.0 where no coefficient was kept."""
    c = coef.get(stat)
    if not c:
        return 1.0
    pairs = [(g["min"], opportunity(stat, g)) for g in games]
    return factor([(m, o) for m, o in pairs if o is not None], c["k"], c["a"], c["b"])


# The declared version's coefficients, fitted 2021-22 to 2023-24 (12_EXPLORATORY/per_minute_184/TONIGHT.json, FIT.json).
COEF = {
    "points": {"k": 400, "a": 0.6617, "b": 0.3059, "opp": 0.6114},
    "rebounds": {"k": 100, "a": 0.0926, "b": 0.078, "opp": 0.6375, "vac": -0.0381, "rest": -0.0123},
    "assists": {"k": 400, "a": -0.0522, "b": -0.6813, "opp": 0.8369, "rest": 0.032},
    "threes": {"k": 50, "a": 0.1697, "b": 0.1319, "opp": 0.5968, "vac": 0.064},
}
OPP_SHRINK_GAMES = 10
STAR_USG, STAR_MIN = 24, 24


def position(abbr) -> Optional[str]:
    """ESPN's position to G / F / C (PG -> G, SF -> F)."""
    p = str(abbr or "")[-1:].upper()
    return p if p in ("G", "F", "C") else None


class Season:
    """This season's finished games before tonight, read once. ``games`` = the v2 forecaster's ``season_rows`` records
    ({gid, date, team, opp, rows}), already cut to dates before tonight; each row needs min, fga, fta, fgm, tpa, use, tm, tu,
    pos (the box's position) and started. ``key`` folds a box name to the id used for players."""

    def __init__(self, games: Sequence[Mapping], key) -> None:
        by_game: dict = {}
        for x in games:
            by_game.setdefault((x["date"], x["gid"]), []).append(x)
        self.hist: dict = {}          # player -> [{min, fga, fta, tpa, team_fga, game_miss}], any team, oldest first
        self.team: dict = {}          # team -> player -> [row], that team only
        self.rows: dict = {}          # player -> [row], any team, oldest first
        self.recent: dict = {}        # team -> the last five games' player sets
        self.last_day: dict = {}
        self.games_of: dict = {}      # team -> games played
        self.allowed: dict = {}       # (defence, position) -> [minutes, four opportunities]
        self.league: dict = {}        # position -> the same
        started: dict = {}            # player -> {position: starts}
        for (date, _gid), sides in sorted(by_game.items()):
            game_miss = sum(r["fga"] - r["fgm"] for x in sides for r in x["rows"])
            for x in sides:
                team, opp = x["team"], x["opp"]
                team_fga = sum(r["fga"] for r in x["rows"])
                here = set()
                for r in x["rows"]:
                    p = key(r["name"])
                    here.add(p)
                    g = dict(min=r["min"], fga=r["fga"], fta=r.get("fta"), tpa=r["tpa"], team_fga=team_fga, game_miss=game_miss)
                    opps = [opportunity(s, g) for s in STATS]
                    self.hist.setdefault(p, []).append(g)
                    self.team.setdefault(team, {}).setdefault(p, []).append(dict(r, opps=opps))
                    self.rows.setdefault(p, []).append(r)
                    starts = started.get(p)
                    if starts and None not in opps:
                        pos = max(starts, key=starts.get)
                        for table, k in ((self.allowed, (opp, pos)), (self.league, pos)):
                            table[k] = [a + b for a, b in zip(table.get(k, [0.0] * 5), [r["min"], *opps])]
                    if r.get("started") and position(r.get("pos")):
                        c = started.setdefault(p, {})
                        c[position(r["pos"])] = c.get(position(r["pos"]), 0) + 1
                self.games_of[team] = self.games_of.get(team, 0) + 1
                self.recent[team] = (self.recent.get(team, []) + [here])[-5:]
                self.last_day[team] = date
        self.position = {p: max(c, key=c.get) for p, c in started.items()}

    def opp(self, player: str, defence: str, stat: str) -> float:
        """Opportunity per minute ``defence`` has allowed to this player's position, against the league, shrunk by games."""
        pos = self.position.get(player)
        al, lg, j = self.allowed.get((defence, pos)), self.league.get(pos), STATS.index(stat)
        if not al or not lg or al[0] <= 0 or lg[1 + j] <= 0:
            return 0.0
        k = self.games_of.get(defence, 0)
        return k / (k + OPP_SHRINK_GAMES) * ((al[1 + j] / al[0]) / (lg[1 + j] / lg[0]) - 1.0)

    def vacated(self, team: str, absent: set, stat: str) -> float:
        """The usual opportunities of rotation team-mates in ``absent`` who are not stars (the star rule has those), over the
        team's usual."""
        j, usual, gone = STATS.index(stat), 0.0, 0.0
        for p, rows in self.team.get(team, {}).items():
            if len(rows) < 4 or not any(p in s for s in self.recent.get(team, [])):
                continue
            mpg = sum(r["min"] for r in rows) / len(rows)
            if mpg < 10:
                continue
            per = [r["opps"][j] for r in rows if r["opps"][j] is not None]
            if not per:
                continue
            per = sum(per) / len(per)
            usual += per
            last = [r for r in rows[-10:] if r.get("use") is not None and r.get("tu")]
            mins = sum(r["min"] for r in last)
            usage = 100 * sum(r["use"] for r in last) * (sum(r["tm"] for r in last) / 5) / max(mins * sum(r["tu"] for r in last), 1e-9)
            star = usage >= STAR_USG and sum(r["min"] for r in rows[-10:]) / len(rows[-10:]) >= STAR_MIN
            if p in absent and not star:
                gone += per
        return gone / usual if usual > 0 else 0.0

    def rested(self, team: str, tonight: str) -> float:
        """1.0 on the second night of a back-to-back (the fitted term's name is rest)."""
        last = self.last_day.get(team)
        return 1.0 if last and (date.fromisoformat(tonight[:10]) - date.fromisoformat(last[:10])).days == 1 else 0.0

    def _devs(self, player: str, stat: str, k: float) -> tuple[float, float]:
        pairs = [(g["min"], opportunity(stat, g)) for g in self.hist.get(player, [])]
        return deviations([(m, o) for m, o in pairs if o is not None], k)

    def form(self, player: str, stat: str, coef: Mapping = COEF) -> float:
        """What his recent tries add to the multiplier."""
        c = coef[stat]
        d5, d10 = self._devs(player, stat, c["k"])
        return c["a"] * d5 + c["b"] * d10

    def factor(self, player: str, stat: str, team: str, defence: str, tonight: str, absent: set = frozenset(),
               coef: Mapping = COEF, up_only: bool = False) -> float:
        """The multiplier on this player's per-minute mean tonight. The opponent term is not centred on the team: on 2023-24,
        on top of follow_game, centring it lost accuracy on points and assists (FOLLOW_CHECK.json)."""
        c = coef[stat]
        d5, d10 = self._devs(player, stat, c["k"])
        f = 1.0 + c["a"] * d5 + c["b"] * d10 + c.get("opp", 0.0) * self.opp(player, defence, stat)
        if up_only:                               # W186.3: a settled player's downward form counts for nothing
            f -= min(c["a"] * d5 + c["b"] * d10, 0.0)
        if c.get("vac") and absent:
            f += c["vac"] * self.vacated(team, set(absent), stat)
        if c.get("rest"):
            f += c["rest"] * self.rested(team, tonight)
        return min(max(f, LO), HI)
