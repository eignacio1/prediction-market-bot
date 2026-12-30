"""W180.1: the v2 prop price, live. Tonight's minutes from ``nba_engine.player_credit`` (the same function the team side reads),
last season and the fits from ``data/reference/nba_props_v2_2025_26.json``, this season from box.json. It mirrors
12_EXPLORATORY/nba_180/props.py ``walk``. Logs beside C2 and S; sends nothing. PM_NBA_PROPS_V2, default OFF.

W181.1: with no report or lineup it prices from the season's rotation with nobody ruled out and the row says NO_REPORT_YET;
names are folded to ASCII before matching; a player the market lists for a team he has no box row for yet is read from his
other team's rows; every quote left unpriced has a reason in ``skips``.

W184.4, PM_NBA_TRIES (default OFF): ``nba_engine.shot_volume`` multiplies each mean by what he has tried lately, what
tonight's opponent allows his position, tonight's non-star absences and rest. ``base_means`` gives the board's shared game
the same means with nobody ruled out.

Two places live differs from the offline judge: positions are last season's, and a game whose box row has no free throws or
turnovers (the API-NBA fallback) is left out of the usage that decides who is a star."""
from __future__ import annotations

import collections
import hashlib
import json
import math
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

import numpy as np

from ..c1_signal_ingestion.nba_ingest import kalshi_code
from ..c1_signal_ingestion.nba_injury_reports import norm_name
from ..nba_engine import player_credit as PC
from ..nba_engine import player_form as FORM
from ..nba_engine import props_v2 as V
from ..nba_engine import shot_volume as SHOTS
from ..nba_engine import shrunk_means as S
from .contract import PregameForecast
from .nba_engine_props_forecaster import SPORT, parse_box, parse_market_ticker
from .nba_player_points_forecaster import _norm_surname

MODEL_ID = "nba_props_v2"
CONSTS_PATH = PC.REFERENCE / "nba_props_v2_2025_26.json"
W = {"points": "points", "rebounds": "rebounds", "assists": "assists", "threes": "tpa"}   # W176.4 moves threes on attempts
ROTATION, ROS_GAMES, ROS_MPG, TRAIL_GAMES = 10, 4, 10.0, 5
NO_REPORT = "NO_REPORT_YET: season rotation, nobody ruled out"


def _named(shown: str, p: Mapping) -> bool:
    """The market's initial and surname against a box name, accents folded first (the shared helpers drop accented letters)."""
    n = unicodedata.normalize("NFKD", shown).encode("ascii", "ignore").decode().upper()   # not norm_name: it splits - ' .
    return n[:1] == p["initial"] and _norm_surname(n) == p["surname"]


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
                                 fgm=fgm, fga=fga, use=use,
                                 fta=None if use is None else _pair(v[ix["freeThrowsMade-freeThrowsAttempted"]])[1],
                                 pos=(a["athlete"].get("position") or {}).get("abbreviation"), started=bool(a.get("starter"))))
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
        self.skips: dict = {}               # ticker -> why it has no price
        self.blind: set = set()             # tickers priced with no report or lineup
        self.parts: dict = {}               # ticker -> season part, form part and minutes (PM_NBA_SETTLED_FORM only)
        self._seasons: dict = {}
        if SHOTS.enabled():                 # the logged sha says which price made the row
            self.sha = hashlib.sha256(self.sha.encode() + json.dumps(SHOTS.COEF, sort_keys=True).encode()).hexdigest()
        if FORM.enabled():
            self.sha = hashlib.sha256(f"{self.sha} {FORM.VERSION}".encode()).hexdigest()

    def season(self, date: str) -> "SHOTS.Season":
        if date not in self._seasons:
            self._seasons[date] = SHOTS.Season([x for x in self.games if x["date"] < date], norm_name)
        return self._seasons[date]

    def _rate(self, n: str, rows: list, s: str) -> float:
        M = float(sum(x["min"] for x in rows))
        pv = self.consts["prev"].get(n)
        band = S.band(pv["min"] / pv["games"]) if pv and pv["games"] else S.band(M / len(rows))
        lg = self.league.get(band) or {k: float(np.mean([v[k] for v in self.league.values()])) for k in V.STATS}
        return V.rate(M, sum(x[s] for x in rows), s, pv, lg[s])

    def base_means(self, team: str, defence: str, date: str, names: list) -> dict:
        """{folded name: (minutes, {stat: mean})} for ``team``'s players in ``names`` with NOBODY ruled out and no star
        increment (the board applies absences itself)."""
        hist: dict = collections.defaultdict(list)
        for x in self.games:
            if x["team"] == team and x["date"] < date:
                for r in x["rows"]:
                    hist[norm_name(r["name"])].append(r)
        players, _n = PC.team_tonight(team, date, self.pl, self.credit, {}, None, self.rates)
        season = self.season(date)
        xopp = opponent_terms(self.consts["defence"], defence_counters(self.games, date), defence,
                              self.consts["shot_k"], self.consts["team_k"])
        have, keep = {}, set()
        for name in names:
            n = norm_name(name)
            if not hist.get(n):
                continue
            r = players.get(n)
            mins = float(r["min_if"]) if r else float(np.mean([x["min"] for x in hist[n]]))
            if FORM.enabled() and FORM.settled(season, n):
                mins = FORM.minutes(season, n, mins)
                keep.add(n)
            have[n] = (mins, {s: self._rate(n, hist[n], s) for s in V.STATS})
        out = {n: (m, {}) for n, (m, _r) in have.items()}
        for s in V.STATS:
            for n, (m, rates) in have.items():
                f = season.factor(n, s, team, defence, date, up_only=n in keep)
                out[n][1][s] = V.mean(rates[s], m, self.consts["b_b"][s], xopp[s], 0.0) * f
        return out

    def joined(self, p: Mapping) -> tuple:
        """The market's player, when he has no box row for its team this season and exactly one man of that name has one elsewhere."""
        date, team = p["game_date"], p["team"]
        here: set = set()
        other: set = set()
        for x in self.games:
            if x["date"] < date:
                for r in x["rows"]:
                    if _named(r["name"], p):
                        (here if x["team"] == team else other).add(norm_name(r["name"]))
        return tuple(other) if not here and len(other) == 1 else ()

    def context(self, p: Mapping, as_of: datetime, joined: tuple = ()) -> Optional[dict]:
        """One team tonight: rotation, minutes, stars and the opponent's terms. None without a tip."""
        date, team = p["game_date"], p["team"]
        key = (date, p["home"], p["away"], team, as_of, joined)
        if key in self._team:
            return self._team[key]
        self._team[key] = None
        tip = self.tips.get((date, frozenset((p["home"], p["away"]))))
        if tip is None:
            return None
        official, lineup = self.feeds({"date": date, "home": p["home"], "away": p["away"], "tip": tip.isoformat()}, as_of)
        side = "home" if team == p["home"] else "away"
        blind = official is None and not (lineup or {}).get(side)
        if blind:
            official = {}
        players, _n = PC.team_tonight(team, date, self.pl, self.credit, official, (lineup or {}).get(side), self.rates,
                                      joined=joined)
        mine = [x for x in self.games if x["team"] == team and x["date"] < date]
        hist: dict = collections.defaultdict(list)
        shown: dict = {}
        for x in mine:
            for r in x["rows"]:
                n = norm_name(r["name"])
                hist[n].append(r)
                shown[n] = r["name"]
        for x in self.games:                # a new man's games so far are on his old team
            if x["date"] < date and x["team"] != team:
                for r in x["rows"]:
                    n = norm_name(r["name"])
                    if n in joined:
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
            blind=blind, opp=opp, players=players, hist=hist, shown=shown, ros=ros, min_if=min_if, trail=trail, star_ids=star_ids,
            kept=[n for n in ros if n in trail and n not in star_ids and players.get(n, {}).get("p") != 0.0],
            xopp=opponent_terms(self.consts["defence"], defence_counters(self.games, date), opp,
                                self.consts["shot_k"], self.consts["team_k"]))
        return self._team[key]

    def explain(self, market_ticker: str, as_of: datetime) -> Optional[dict]:
        """The price and what it is made of, else None (no game, no report, not in the rotation, or listed out)."""
        self.parts.pop(market_ticker, None)
        p = parse_market_ticker(market_ticker)
        if p is None:
            return self._skip(market_ticker, "ticker not in today's format")
        new = self.joined(p)
        c = self.context(p, as_of, new)
        if c is None:
            return self._skip(market_ticker, "no tip time for the game")
        hits = [n for n in c["ros"] if _named(c["shown"][n], p)]
        if len(hits) > 1:
            return self._skip(market_ticker, "two rotation players fit the name")
        if not hits:
            seen = [n for n in c["hist"] if _named(c["shown"][n], p)]
            return self._skip(market_ticker, "outside the rotation (under 4 games, under 10 minutes a game, or past the top 10)"
                              if seen else "no box row under this name this season")
        n, s = hits[0], p["stat"]
        r = c["players"].get(n)
        if r is not None and r["p"] == 0.0:
            return self._skip(market_ticker, f"not expected to play ({r['status']})")
        self.skips.pop(market_ticker, None)
        rows, M = c["hist"][n], float(sum(x["min"] for x in c["hist"][n]))
        if r is not None:
            min_if, last5, season, vacated = c["min_if"][n], r["last5"], r["season"], r["vacated"]
        else:
            min_if = season = M / len(rows)
            last5, vacated = float(np.mean([x["min"] for x in rows[-5:]])), 0.0
        rate = self._rate(n, rows, s)
        asked, held = min_if, False
        if FORM.enabled() and FORM.settled(self.season(p["game_date"]), n):
            min_if, held = FORM.minutes(self.season(p["game_date"]), n, min_if), True
        inc = 0.0
        if c["star_ids"] and n in c["kept"]:
            w, trail = W[s], c["trail"]
            inc = V.star_increment(self.shares, s, self.consts["family"].get(n, "unknown"), trail[n]["min"], trail[n][w],
                                   sum(trail[q][w] for q in c["kept"]), sum(trail[q][w] for q in c["star_ids"]))
        mu = V.mean(rate, min_if, self.consts["b_b"][s], c["xopp"][s], inc)
        tries, parts = None, None
        if SHOTS.enabled():
            absent = {q for q, v in c["players"].items() if v["p"] == 0.0}
            tries = self.season(p["game_date"]).factor(n, s, p["team"], c["opp"], p["game_date"], absent, up_only=held)
            if FORM.enabled():
                form = self.season(p["game_date"]).form(n, s)
                parts = dict(season_part=round(float(mu), 3), form_part=round(float(max(form, 0.0) if held else form), 4),
                             minutes=round(float(min_if), 2), minutes_asked=round(float(asked), 2), settled=held)
                self.parts[market_ticker] = parts
            mu = max(mu * tries, V.MU_FLOOR)
        sd = V.sd_minutes(self.consts["sd_coef"], season, last5, vacated, len(rows))
        size = V.size(self.consts["r"][s], sd, min_if)
        return dict(parsed=p, player=c["shown"][n], p_yes=float(V.at_least(mu, size, p["n"])), mean=float(mu),
                    minutes=float(min_if), minutes_sd=float(sd), season_minutes=float(season), rate=float(rate),
                    opponent=float(math.exp(self.consts["b_b"][s] * c["xopp"][s])), stars_out=[c["shown"][q] for q in c["star_ids"]],
                    star_add=float(inc), games=len(rows), no_report=c["blind"], new_to_team=n in new,
                    **({} if tries is None else {"tries": float(tries)}), **({} if parts is None else {"form_parts": parts}))

    def row_note(self, ticker: str) -> dict:
        """The row's own column for a price made before the report; not `reasons`, which readers take as factor dicts."""
        note = {"report_state": NO_REPORT} if ticker in self.blind else {}
        if ticker in self.parts:
            note["form_parts"] = self.parts[ticker]
        return note

    def _skip(self, ticker: str, why: str) -> None:
        self.skips[ticker] = why
        return None

    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        x = self.explain(market_ticker, as_of_utc)
        self.blind.discard(market_ticker)
        if x is not None and x["no_report"]:
            self.blind.add(market_ticker)
        if x is None:
            return None
        p = x["parsed"]
        sha = hashlib.sha256(json.dumps([x["player"], x["mean"], x["minutes"], x["minutes_sd"]]).encode()).hexdigest()
        return PregameForecast(SPORT, p["market_type"], p["event_ticker"], market_ticker, x["p_yes"], as_of_utc,
                               MODEL_ID, self.sha, sha)
