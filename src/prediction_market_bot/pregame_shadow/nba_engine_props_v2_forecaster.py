"""W180.1: the v2 prop price, live. Tonight's minutes from ``nba_engine.player_credit`` (the same function the team side reads),
last season and the fits from ``data/reference/nba_props_v2_2025_26.json``, this season from box.json. It mirrors
12_EXPLORATORY/nba_180/props.py ``walk``. Logs beside C2 and S; sends nothing. PM_NBA_PROPS_V2, default OFF.

Two places live differs from the offline judge: positions are last season's, and a game whose box row has no free throws or
turnovers (the API-NBA fallback) is left out of the usage that decides who is a star."""
from __future__ import annotations

import collections
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

import numpy as np

from ..c1_signal_ingestion.nba_ingest import kalshi_code
from ..c1_signal_ingestion.nba_injury_reports import norm_name
from ..nba_engine import player_credit as PC
from ..nba_engine import props_v2 as V
from ..nba_engine import shrunk_means as S
from .contract import PregameForecast
from .nba_engine_props_forecaster import SPORT, parse_box, parse_market_ticker
from .nba_player_points_forecaster import _initial, _norm_surname

MODEL_ID = "nba_props_v2"
CONSTS_PATH = PC.REFERENCE / "nba_props_v2_2025_26.json"
W = {"points": "points", "rebounds": "rebounds", "assists": "assists", "threes": "tpa"}   # W176.4 moves threes on attempts
ROTATION, ROS_GAMES, ROS_MPG, TRAIL_GAMES = 10, 4, 10.0, 5


def _pair(v) -> tuple:
    a, b = str(v).split("-")
    return float(a), float(b)


def season_rows(raw: Mapping[str, Any]) -> list:
    """One record per team-game from box.json, oldest first: {date, team, opp, rows}. ``use`` is None where the row has no
    free throws or turnovers."""
    out = []
    for gid, g in raw.items():
        sides = []
        for t in g["box"]["players"]:
            st = t["statistics"][0]
            ix = {k: i for i, k in enumerate(st["keys"])}
            rows = []
            for a in st["athletes"]:
                v = a.get("stats") or []
                if not v or a.get("didNotPlay"):
                    continue
                try:
                    mins = float(v[ix["minutes"]])
                    fgm, fga = _pair(v[ix["fieldGoalsMade-fieldGoalsAttempted"]])
                    tpm, tpa = _pair(v[ix["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]])
                except (ValueError, KeyError):
                    continue
                if mins <= 0:
                    continue
                try:
                    use = fga + 0.44 * _pair(v[ix["freeThrowsMade-freeThrowsAttempted"]])[1] + float(v[ix["turnovers"]])
                except (ValueError, KeyError):
                    use = None
                rows.append(dict(name=a["athlete"]["displayName"], min=mins, points=float(v[ix["points"]]),
                                 rebounds=float(v[ix["rebounds"]]), assists=float(v[ix["assists"]]), threes=tpm, tpa=tpa,
                                 fgm=fgm, fga=fga, use=use))
            sides.append((kalshi_code(t["team"]["abbreviation"]), rows))
        if len(sides) != 2 or not all(r for _c, r in sides):
            continue
        for (team, rows), (opp, _r) in (sides, sides[::-1]):
            tm = sum(r["min"] for r in rows)
            tu = None if any(r["use"] is None for r in rows) else sum(r["use"] for r in rows)
            out.append(dict(gid=str(gid), date=g["date"], team=team, opp=opp, rows=[dict(r, tm=tm, tu=tu) for r in rows]))
    return sorted(out, key=lambda x: (x["date"], x["gid"], x["team"]))


def defence_counters(games: list, before: str) -> dict:
    """{team: score.build's counters on this season's games before ``before``}: what was done against the team."""
    by_game = collections.defaultdict(list)
    for x in games:
        if x["date"] < before:
            by_game[x["gid"]].append(x)
    out: dict = collections.defaultdict(collections.Counter)
    for sides in by_game.values():
        miss = sum(r["fga"] - r["fgm"] for x in sides for r in x["rows"])
        for x in sides:
            theirs = x["rows"]                      # this side's shots are taken against x["opp"]
            c = out[x["opp"]]
            c["games"] += 1
            c["fga"] += sum(r["fga"] for r in theirs)
            c["fgm"] += sum(r["fgm"] for r in theirs)
            c["xpts"] += sum(2 * r["fgm"] + r["threes"] for r in theirs)
            c["tpa"] += sum(r["tpa"] for r in theirs)
            c["ast"] += sum(r["assists"] for r in theirs)
            c["miss"] += miss
    return out


def opponent_terms(prev: Mapping, now: Mapping, opp: str, shot_k: float, team_k: float) -> dict:
    """179.2's opponent term per stat: log of the opponent's rate over the league's, shrunk; last season plus this one."""
    league: collections.Counter = collections.Counter()
    for c in list(prev.values()) + list(now.values()):
        league.update(c)
    d = collections.Counter(prev.get(opp, {}))
    d.update(now.get(opp, {}))

    def per(num: str, den: str, k: float) -> float:
        base = league[num] / league[den]
        return (d[num] + k * base) / (d[den] + k) / base

    return {"points": math.log(per("xpts", "fga", shot_k)), "threes": math.log(per("tpa", "games", team_k)),
            "rebounds": math.log(per("miss", "games", team_k)), "assists": math.log(per("ast", "fgm", team_k * 40))}


class NBAEnginePropsV2:
    """One night's prices. ``feeds(rec, as_of)`` -> (official {name: status} or None, {"home","away"} lineup statuses)."""
    sport = SPORT

    def __init__(self, raw_box: Mapping, tips: Mapping[tuple, datetime], feeds: Callable,
                 consts_path: Path = CONSTS_PATH, credit: Optional[Mapping] = None, shares: Optional[Mapping] = None) -> None:
        from ..nba_engine import who_plays as WP
        body = Path(consts_path).read_bytes()  # ledger-read-ok: one small versioned table in git
        self.consts, self.sha = json.loads(body), hashlib.sha256(body).hexdigest()
        self.credit = credit or PC.load_consts()
        self.shares = shares or WP.load_share_table()
        self.rates = WP.load_prior()["rates"]
        self.league = S.league_band_rates(self.consts["prev"])
        self.games = season_rows(raw_box)
        _g, self.pl = parse_box(raw_box)
        self.tips, self.feeds = tips, feeds
        self._team: dict = {}

    def context(self, p: Mapping, as_of: datetime) -> Optional[dict]:
        """One team tonight: rotation, minutes, stars and the opponent's terms. None without a report or a lineup."""
        date, team = p["game_date"], p["team"]
        key = (date, p["home"], p["away"], team, as_of)
        if key in self._team:
            return self._team[key]
        self._team[key] = None
        tip = self.tips.get((date, frozenset((p["home"], p["away"]))))
        if tip is None:
            return None
        official, lineup = self.feeds({"date": date, "home": p["home"], "away": p["away"], "tip": tip.isoformat()}, as_of)
        side = "home" if team == p["home"] else "away"
        if official is None and not (lineup or {}).get(side):
            return None
        players, _n = PC.team_tonight(team, date, self.pl, self.credit, official, (lineup or {}).get(side), self.rates)
        mine = [x for x in self.games if x["team"] == team and x["date"] < date]
        hist: dict = collections.defaultdict(list)
        shown: dict = {}
        for x in mine:
            for r in x["rows"]:
                n = norm_name(r["name"])
                hist[n].append(r)
                shown[n] = r["name"]
        mean = lambda n, c: float(np.mean([r[c] for r in hist[n]]))
        ros = [(mean(n, "min"), n) for n, v in hist.items() if len(v) >= ROS_GAMES and mean(n, "min") >= ROS_MPG]
        ros = [n for _m, n in sorted(ros, key=lambda x: (-x[0], x[1]))[:ROTATION]]
        roles = self.credit.get("role", {})
        used = {n: V.usage([(r["min"], r["use"], r["tm"], r["tu"]) for r in v if r["use"] is not None and r["tu"] is not None])
                for n, v in hist.items()}
        lately = {norm_name(r["name"]) for x in mine[-5:] for r in x["rows"]}
        stars = V.missing_stars(players, used, lately) if players else set()
        min_if = (V.minutes_without_stars(players, stars, roles) if stars else {n: r["min_if"] for n, r in players.items()})
        trail = {n: {c: float(np.mean([r[c] for r in v[-10:]])) for c in ("min", "points", "rebounds", "assists", "threes", "tpa")}
                 for n, v in hist.items() if len(v) >= TRAIL_GAMES}
        star_ids = [n for n in stars if n in trail]
        opp = p["away"] if side == "home" else p["home"]
        self._team[key] = dict(
            players=players, hist=hist, shown=shown, ros=ros, min_if=min_if, trail=trail, star_ids=star_ids,
            kept=[n for n in ros if n in trail and n not in star_ids and players.get(n, {}).get("p") != 0.0],
            xopp=opponent_terms(self.consts["defence"], defence_counters(self.games, date), opp,
                                self.consts["shot_k"], self.consts["team_k"]))
        return self._team[key]

    def explain(self, market_ticker: str, as_of: datetime) -> Optional[dict]:
        """The price and what it is made of, else None (no game, no report, not in the rotation, or listed out)."""
        p = parse_market_ticker(market_ticker)
        if p is None:
            return None
        c = self.context(p, as_of)
        if c is None:
            return None
        hits = [n for n in c["ros"] if _initial(c["shown"][n]) == p["initial"] and _norm_surname(c["shown"][n]) == p["surname"]]
        if len(hits) != 1:
            return None
        n, s = hits[0], p["stat"]
        r = c["players"].get(n)
        if r is not None and r["p"] == 0.0:
            return None
        rows, M = c["hist"][n], float(sum(x["min"] for x in c["hist"][n]))
        if r is not None:
            min_if, last5, season, vacated = c["min_if"][n], r["last5"], r["season"], r["vacated"]
        else:
            min_if = season = M / len(rows)
            last5, vacated = float(np.mean([x["min"] for x in rows[-5:]])), 0.0
        pv = self.consts["prev"].get(n)
        band = S.band(pv["min"] / pv["games"]) if pv and pv["games"] else S.band(M / len(rows))
        lg = self.league.get(band) or {k: float(np.mean([v[k] for v in self.league.values()])) for k in V.STATS}
        rate = V.rate(M, sum(x[s] for x in rows), s, pv, lg[s])
        inc = 0.0
        if c["star_ids"] and n in c["kept"]:
            w, trail = W[s], c["trail"]
            inc = V.star_increment(self.shares, s, self.consts["family"].get(n, "unknown"), trail[n]["min"], trail[n][w],
                                   sum(trail[q][w] for q in c["kept"]), sum(trail[q][w] for q in c["star_ids"]))
        mu = V.mean(rate, min_if, self.consts["b_b"][s], c["xopp"][s], inc)
        sd = V.sd_minutes(self.consts["sd_coef"], season, last5, vacated, len(rows))
        size = V.size(self.consts["r"][s], sd, min_if)
        return dict(parsed=p, player=c["shown"][n], p_yes=float(V.at_least(mu, size, p["n"])), mean=float(mu),
                    minutes=float(min_if), minutes_sd=float(sd), season_minutes=float(season), rate=float(rate),
                    opponent=float(math.exp(self.consts["b_b"][s] * c["xopp"][s])), stars_out=[c["shown"][q] for q in c["star_ids"]],
                    star_add=float(inc), games=len(rows))

    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        x = self.explain(market_ticker, as_of_utc)
        if x is None:
            return None
        p = x["parsed"]
        sha = hashlib.sha256(json.dumps([x["player"], x["mean"], x["minutes"], x["minutes_sd"]]).encode()).hexdigest()
        return PregameForecast(SPORT, p["market_type"], p["event_ticker"], market_ticker, x["p_yes"], as_of_utc,
                               MODEL_ID, self.sha, sha)
