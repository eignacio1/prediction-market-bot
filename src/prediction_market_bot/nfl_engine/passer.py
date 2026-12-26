"""The NFL passer (W181.2): who starts, what he is worth, what he throws. Built off the box; nothing here reads a market price.

Who starts: a conditional logit over a team's candidates (the quarterbacks on its depth chart plus the last starter), from the
week's injury report, practice status, last game, depth rank and this season's starts. What he is worth: EPA a dropback shrunk to
a prior from draft round, experience and age, fit on what passers with little history really did. ``game_rating`` and
``player_usage`` read the results from files the weekly rebuild writes, each behind its own default-OFF switch.
"""
from __future__ import annotations

import csv
import math
import os
from bisect import bisect_right
from datetime import date
from pathlib import Path

from prediction_market_bot.nfl_engine import game_rating as GR  # noqa: F401  (stakes state names)

YEARS = range(2016, 2027)
FEATURES = ("last", "rank1", "rank2", "out", "doubtful", "questionable", "dnp", "limited", "returning", "share",
            "off_chart", "wk1_last", "wk1_rank1", "dead_last", "dead_rank2")
PRACTICE = {"Did Not Participate In Practice": "dnp", "Limited Participation in Practice": "limited"}
PRIOR_FEATURES = ("const", "round1", "round23", "round47", "experience", "age")


STARTER_SWITCH = "PM_NFL_STARTER_FIX"     # GG-2191: nflverse games.csv names the wrong starting passer in some team-games
CORRECTIONS = Path(__file__).resolve().parents[3] / "data" / "reference" / "nfl_starter_corrections.csv"


def corrected_starters(games, code, path: Path | None = None):
    """``games`` with ``home_qb_id`` / ``away_qb_id`` put right from the corrections file (game_id, team, listed_id, true_id), only where
    the table still names ``listed_id``. Switch off (default): the same object back. Switch on with no file: raises."""
    if str(os.environ.get(STARTER_SWITCH, "")).lower() not in ("1", "true", "on", "yes"):
        return games
    fix = {(r["game_id"], code(r["team"])): (r["listed_id"], r["true_id"]) for r in _rows(path or CORRECTIONS)}
    out = games.copy()
    for side in ("home", "away"):
        col = f"{side}_qb_id"
        out[col] = [fix[(g, code(t))][1] if fix.get((g, code(t)), ("",))[0] == q else q
                    for g, t, q in zip(out.game_id, out[f"{side}_team"], out[col])]
    return out


def features(*, last: bool, rank: int | None, status: str, practice: str, returning: bool, share: float, week: int, dead: bool) -> dict:
    """One candidate's row for the start model. ``rank`` None = not on the depth chart."""
    x = {"last": last, "rank1": rank == 1, "rank2": rank == 2, "out": status == "Out", "doubtful": status == "Doubtful",
         "questionable": status == "Questionable", "dnp": PRACTICE.get(practice) == "dnp",
         "limited": PRACTICE.get(practice) == "limited", "returning": returning, "share": share, "off_chart": rank is None,
         "wk1_last": last and week == 1, "wk1_rank1": rank == 1 and week == 1, "dead_last": dead and last,
         "dead_rank2": dead and rank == 2}
    return {k: float(v) for k, v in x.items()}


def start_probs(cands: dict, beta: dict) -> dict:
    """{passer: features} -> {passer: chance he starts}, summing to one."""
    if not cands:
        return {}
    z = {p: sum(beta.get(k, 0.0) * x.get(k, 0.0) for k in beta) for p, x in cands.items()}
    top = max(z.values())
    e = {p: math.exp(v - top) for p, v in z.items()}
    tot = sum(e.values())
    return {p: v / tot for p, v in e.items()}


def prior_row(info: dict, season: int) -> list:
    """``info``: draft_round (0 = undrafted), rookie_season, birth_year."""
    rd = info.get("draft_round") or 0
    exp = min(max(season - (info.get("rookie_season") or season), 0), 8)
    age = min(max(season - (info.get("birth_year") or season - 24), 21), 40) - 25
    return [1.0, float(rd == 1), float(rd in (2, 3)), float(rd >= 4), float(exp), float(age)]


def prior_epa(info: dict, season: int, coefs: list) -> float:
    return sum(c * v for c, v in zip(coefs, prior_row(info, season)))


def _rows(path: Path):
    with open(path, newline="") as f:
        yield from csv.DictReader(f)


def _int(v, default=0) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default


class Sources:
    """The free nflverse files, read once. ``games`` = 180.2's games table; ``code`` = its team-code normaliser."""

    def __init__(self, d: Path, games, code):
        self.code = code
        self.starts: dict = {}          # team -> [(day, season, passer)] completed games
        games = corrected_starters(games, code)
        for r in games[games.home_score.notna()].sort_values("day").itertuples():
            for team, q in ((r.home_team, r.home_qb_id), (r.away_team, r.away_qb_id)):
                if isinstance(q, str):
                    self.starts.setdefault(team, []).append((r.day, r.season, q))
        self.injuries: dict = {}        # (season, week, team) -> {passer: (status, practice)}
        for y in YEARS:
            for r in _rows(Path(d) / f"injuries_{y}.csv"):
                if r["position"] != "QB":
                    continue
                key = (_int(r["season"]), _int(r["week"]), code(r["team"]))
                self.injuries.setdefault(key, {})[r["gsis_id"]] = (r["report_status"], r["practice_status"])
        self.weekly: dict = {}          # to 2024: (season, week, team) -> {passer: rank}
        self.dated: dict = {}           # 2025 on: team -> {timestamp: {passer: rank}}
        for y in YEARS:
            for r in _rows(Path(d) / f"depth_charts_{y}.csv"):
                if "dt" in r:
                    if r["pos_abb"] != "QB" or not r["gsis_id"]:
                        continue
                    chart = self.dated.setdefault(code(r["team"]), {}).setdefault(r["dt"], {})
                    rank = _int(r["pos_rank"], 9)
                else:
                    if r["depth_position"] != "QB" or r["formation"] != "Offense" or not r["gsis_id"]:
                        continue
                    chart = self.weekly.setdefault((_int(r["season"]), _int(r["week"]), code(r["club_code"])), {})
                    rank = _int(r["depth_team"], 9)
                chart[r["gsis_id"]] = min(rank, chart.get(r["gsis_id"], 9))
        self.stamps = {t: sorted(v) for t, v in self.dated.items()}
        self.players: dict = {}
        for r in _rows(Path(d) / "players.csv"):
            if r["gsis_id"]:
                born = r.get("birth_date") or ""
                self.players[r["gsis_id"]] = {"name": r["display_name"], "draft_round": _int(r["draft_round"]),
                                              "rookie_season": _int(r["rookie_season"], None),
                                              "birth_year": _int(born[:4], None)}

    def chart(self, team: str, season: int, week: int, day) -> dict:
        """The depth chart as it stood by noon UTC on game day (before every kickoff)."""
        if season >= 2025:
            stamps = self.stamps.get(team, [])
            d = day.date() if hasattr(day, "date") else day
            i = bisect_right(stamps, f"{date(d.year, d.month, d.day).isoformat()}T12:00:00Z")
            return self.dated[team][stamps[i - 1]] if i else {}
        return self.weekly.get((season, week, team), {})

    def last_starter(self, team: str, day) -> str | None:
        prior = [x for x in self.starts.get(team, []) if x[0] < day]
        return prior[-1][2] if prior else None

    def candidates(self, team: str, season: int, week: int, day, dead: bool) -> dict:
        chart = self.chart(team, season, week, day)
        last = self.last_starter(team, day)
        mine = [q for dd, s, q in self.starts.get(team, []) if s == season and dd < day]
        usual = max(set(mine), key=mine.count) if mine else None
        report = self.injuries.get((season, week, team), {})
        pool = set(chart) | ({last} if last else set())
        out = {}
        for p in pool:
            status, practice = report.get(p, ("", ""))
            out[p] = features(last=p == last, rank=chart.get(p), status=status, practice=practice,
                              returning=p == usual and p != last, share=mine.count(p) / len(mine) if mine else 0.0,
                              week=week, dead=dead)
        return out


# ---------------------------------------------------------------- what he throws (team passing volume and yards)
def passing_mean(coefs: dict, offence: dict, defence: dict, thrower: dict, margin: float, total: float) -> tuple:
    """(attempts, passing yards) expected of one team. ``margin`` / ``total`` are the game the simulation is centred on, seen from this
    team. ``offence`` = {db, backup}; ``defence`` = {db, sr, ypa}; ``thrower`` = {ypa, sr, scr}; ypa and sr are departures from league."""
    b = float(offence["backup"])
    db = sum(c * v for c, v in zip(coefs["dropbacks"], (1.0, margin, total, offence["db"], defence["db"], b)))
    sr = sum(c * v for c, v in zip(coefs["sack"], (1.0, thrower["sr"], defence["sr"], margin)))
    att = db * max(1.0 - min(max(sr, 0.0), 0.2) - thrower["scr"], 0.5)
    ypa = sum(c * v for c, v in zip(coefs["ypa"], (1.0, thrower["ypa"], defence["ypa"], total, b)))
    return att, att * ypa


def apply_passing(players: dict, side: str, pid: str, att: float, yards: float, kappa: float, seed: int) -> dict:
    """Move one team's passer and receivers in the simulated draws to the expected passing attempts and yards, then share the yards out
    again with a little independent noise per receiver (``kappa`` = Gamma shape; 0 = none) so a passer and his top receiver move together
    about as much as they do in life. Receivers plus "everyone else" still add up to the passer in every draw."""
    import numpy as np

    key = (side, pid, "PASSYDS")
    if key not in players or players[key].mean() <= 0:
        return players
    q = players[key]
    new_q = np.rint(q * min(max(yards / q.mean(), 0.6), 1.5)).astype(q.dtype)
    out = dict(players)
    out[key] = new_q
    rec = sorted(k for k in players if k[0] == side and k[2] == "RECYDS")
    if rec:
        y = np.stack([players[k] for k in rec]).astype(float)
        y = np.vstack([y, np.maximum(q - y.sum(axis=0), 0.0)])
        if kappa > 0:
            y = y * np.random.default_rng([seed, 1 if side == "home" else 2]).gamma(kappa, 1.0 / kappa, y.shape)
        tot = y.sum(axis=0)
        share = np.divide(y, tot, out=np.zeros_like(y), where=tot > 0)
        for j, k in enumerate(rec):
            out[k] = np.rint(share[j] * new_q).astype(players[k].dtype)
            both = (side, k[1], "RRYDS")
            if both in players:
                out[both] = (players[both] - players[k] + out[k]).astype(players[both].dtype)
    akey = (side, pid, "PASSATT")
    if akey in players and players[akey].mean() > 0:
        a = np.rint(players[akey] * min(max(att / players[akey].mean(), 0.7), 1.3)).astype(players[akey].dtype)
        comp = players.get((side, pid, "PASSCOMP"))
        out[akey] = a if comp is None else np.maximum(a, comp)
    return out
