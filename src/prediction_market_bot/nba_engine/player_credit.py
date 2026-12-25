"""W180.1: tonight's minutes (one function, read by the team side and by ``props_v2``) and player worth for the team side.
``shift`` is the ``credit`` piece of ``season_shifts``; its weight is its own and is committed at 0. Pure: the callers hand in
box rows, report statuses and last season's numbers, so the offline judge and the box run the same code.
See 12_EXPLORATORY/nba_180/SPEC.md."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence

import numpy as np

from ..c1_signal_ingestion.nba_injury_reports import norm_name
from .prop_minutes import COEF
from .who_plays import N_ROT, RECENT, UNREPORTED, load_prior, match, moved_on, probabilities, season_games

VERSION = "player_credit-1"
LAM, DECAY, CARRY = 80.0, 1.0, 0.5   # SPEC: the lead's best setting
MIN_GAMES = 3                        # a team needs this many games this season before worth says anything
SEEN = 0.05                          # a player with less summed squared weight than this has no estimate
RULE_TOP, RULE_MPG = 10, 10.0        # 179.2's rotation: the ten biggest season averages at 10 minutes or more
AVAILABLE = ("Available", "Probable", "Questionable", "Doubtful")
REFERENCE = Path(__file__).resolve().parents[3] / "data" / "reference"
STATE_PATH = REFERENCE / "nba_player_worth_2025_26.npz"      # worth after 2025-26 (12_EXPLORATORY/nba_180/export.py)
CONSTS_PATH = REFERENCE / "nba_player_credit_2025_26.json"   # last season's minutes per game by team, and positions


def season_minutes(mins: Sequence[float], last_mpg: Optional[float], team_games: int) -> float:
    """This season's minutes per game played, blended with last season's by k = team games / 10."""
    if not mins:
        return float(last_mpg or 0.0)
    now = float(np.mean(mins))
    k = min(team_games, N_ROT) / N_ROT
    return now if last_mpg is None else k * now + (1.0 - k) * float(last_mpg)


def if_playing(season: Mapping[str, float], last5: Mapping[str, float], probs: Mapping[str, tuple],
               roles: Optional[Mapping[str, str]] = None, absent: Iterable[str] = ()) -> dict:
    """179.2's rule over one team. ``probs``: {name: (status, p)}; ``absent``: left out of the vacated sums."""
    roles = roles or {}
    order = sorted((n for n in season if season[n] >= RULE_MPG), key=lambda n: (-season[n], n))[:RULE_TOP]
    out = {n for n in order if probs[n][1] == 0.0}
    counted = out - set(absent)
    avail = sum(season[n] for n in order if n not in out) or sum(season.values())
    vacated = sum(season[n] for n in counted)
    res = {}
    for n in season:
        status, p = probs[n]
        role = roles.get(n) or "F"
        same = sum(season[q] for q in counted if (roles.get(q) or "F") == role and q != n)
        share = season[n] / (avail if n in order else avail + season[n])
        x = (1.0, season[n], last5[n], (vacated - (season[n] if n in counted else 0.0)) * share, same)
        min_if = float(np.clip(np.dot(COEF, x), 1.0, 44.0))
        res[n] = dict(p=float(p), status=status, min_if=min_if, exp_min=float(p) * min_if, season=season[n], last5=last5[n],
                      vacated=vacated, vacated_role=same)
    return res


def without(team: Mapping[str, Mapping], absent: Iterable[str], roles: Optional[Mapping[str, str]] = None) -> dict:
    """``tonight_minutes``' answer for one team, recomputed with ``absent`` left out of the vacated sums."""
    return if_playing({n: r["season"] for n, r in team.items()}, {n: r["last5"] for n, r in team.items()},
                      {n: (r["status"], r["p"]) for n, r in team.items()}, roles, absent)


def tonight_minutes(games: Sequence[Mapping[str, float]], last_mpg: Mapping[str, float], official: Optional[Mapping[str, str]],
                    lineup: Optional[Mapping[str, str]], rates: Mapping[str, float], gone: Iterable[str] = (),
                    arrived: Optional[Mapping[str, Sequence[float]]] = None, roles: Optional[Mapping[str, str]] = None,
                    absent: Iterable[str] = ()) -> dict:
    """{name: {p, status, min_if, exp_min, share, season, last5, vacated, vacated_role, n}} for one team tonight.

    ``games``: the team's earlier games this season, oldest first, {name: minutes} of who played. ``last_mpg``: last season's
    minutes for this team's players (rotation filler early on). ``gone``: now elsewhere. ``arrived``: {name: minutes of his
    earlier games} for players who joined and whose history is elsewhere. ``absent``: names to leave out of the vacated sums
    (``props_v2`` passes the missing stars, whose absence it counts through the share table instead)."""
    games = list(games)
    gone, arrived, roles = set(gone), dict(arrived or {}), roles or {}
    recent = games[-N_ROT:]
    names = {n for g in recent for n, m in g.items() if m > 0} | set(arrived)
    if len(games) < N_ROT:
        names |= set(last_mpg)
    feeds = {**(official or {}), **(lineup or {})}
    known = {n for g in games for n in g} | set(last_mpg)   # back from a long absence: a feed names him and does not say out
    names |= {n for n, st in match(known, feeds).items() if st not in ("Out", "out")}
    names -= gone - set(arrived)
    if not names:
        return {}
    hist = {n: [float(g[n]) for g in games if g.get(n, 0) > 0] for n in names}
    for n, mins in arrived.items():
        hist[n] = [float(m) for m in mins] + hist.get(n, [])
    season = {n: season_minutes(hist[n], last_mpg.get(n), len(games)) for n in names}
    last5 = {n: float(np.mean(hist[n][-5:])) if hist[n] else season[n] for n in names}
    probs = probabilities(season, official, lineup, rates)
    lately = {n for g in games[-RECENT:] for n, m in g.items() if m > 0}
    lately |= {n for n in arrived if not any(g.get(n, 0) > 0 for g in games)}   # joined and not yet played here
    for n in names:   # not seen in five games and no feed says he is coming back
        status, _p = probs[n]
        if len(games) >= RECENT and n not in lately and status not in AVAILABLE:
            probs[n] = (status if status != UNREPORTED else "Absent", 0.0)
    res = if_playing(season, last5, probs, roles, absent)
    for n, r in res.items():
        r["n"] = len(hist[n])
    total = sum(r["exp_min"] for r in res.values())
    for r in res.values():
        r["share"] = r["exp_min"] / total if total > 0 else 0.0
    return res


# ---------------------------------------------------------------- player worth

class Worth:
    """Ridge of the engine's margin leftover (margin - engine margin) on each player's signed share of the five floor slots.
    ``lam`` pulls every player toward zero. ``beta`` is re-solved on demand. Keys are any hashable name or id."""

    def __init__(self, lam: float = LAM, decay: float = DECAY, carry: float = CARRY):
        self.lam, self.decay, self.carry = lam, decay, carry
        self.keys: list = []
        self.index: dict = {}
        self.A = np.zeros((0, 0))
        self.b = np.zeros(0)
        self.through = ""
        self._beta: Optional[np.ndarray] = None

    def _ids(self, keys: Sequence) -> list:
        new = [k for k in keys if k not in self.index]
        if new:
            for k in new:
                self.index[k] = len(self.keys)
                self.keys.append(k)
            n = len(self.keys)
            if n > len(self.b):
                size = max(n, 2 * len(self.b), 64)
                A, b = np.zeros((size, size)), np.zeros(size)
                A[: len(self.b), : len(self.b)] = self.A
                b[: len(self.b)] = self.b
                self.A, self.b = A, b
        return [self.index[k] for k in keys]

    def new_season(self) -> None:
        self.A *= self.carry
        self.b *= self.carry
        self._beta = None

    def new_date(self) -> None:
        if self.decay != 1.0:
            self.A *= self.decay
            self.b *= self.decay
            self._beta = None

    def add(self, home: Mapping, away: Mapping, residual: float) -> None:
        """One finished game: {player: minutes actually played} per side."""
        sh, sa = sum(home.values()), sum(away.values())
        if not sh or not sa:
            return
        idx = self._ids(list(home) + list(away))
        w = np.array([5.0 * m / sh for m in home.values()] + [-5.0 * m / sa for m in away.values()])
        self.A[np.ix_(idx, idx)] += np.outer(w, w)
        self.b[idx] += w * float(residual)
        self._beta = None

    def beta(self) -> np.ndarray:
        if self._beta is None:
            self._beta = np.zeros(len(self.keys))
            act = np.flatnonzero(np.diag(self.A)[: len(self.keys)] > SEEN)
            if len(act):
                self._beta[act] = np.linalg.solve(self.A[np.ix_(act, act)] + self.lam * np.eye(len(act)), self.b[act])
        return self._beta

    def value(self, key) -> float:
        i = self.index.get(key)
        return 0.0 if i is None else float(self.beta()[i])

    def side(self, shares: Mapping) -> float:
        """Points of margin: the sum of worth over {player: share of the team's minutes}, five floor slots."""
        return sum(5.0 * s * self.value(k) for k, s in shares.items())

    def save(self, path) -> None:
        n = len(self.keys)
        i, j = np.nonzero(np.triu(self.A[:n, :n]))
        np.savez_compressed(path, keys=np.array([str(k) for k in self.keys]), i=i.astype(np.int32), j=j.astype(np.int32),
                            v=self.A[i, j].astype(np.float32), b=self.b[:n].astype(np.float64),
                            meta=np.array([self.lam, self.decay, self.carry]), through=np.array(self.through))

    @classmethod
    def load(cls, path) -> "Worth":
        with np.load(path, allow_pickle=False) as z:  # ledger-read-ok: one fixed season-end worth table in git
            w = cls(*[float(x) for x in z["meta"]])
            keys = [str(k) for k in z["keys"]]
            w._ids(keys)
            w.A[z["i"], z["j"]] = z["v"]
            w.A[z["j"], z["i"]] = z["v"]
            w.b[: len(keys)] = z["b"]
            w.through = str(z["through"])
        return w


# ---------------------------------------------------------------- tonight, from the box store

def load_consts(path: Path = CONSTS_PATH) -> dict:
    return json.loads(Path(path).read_text())  # ledger-read-ok: one small versioned table in git


def team_tonight(team: str, before: str, player_rows: Mapping, consts: Mapping, official: Optional[Mapping[str, str]],
                 lineup: Optional[Mapping[str, str]], rates: Mapping[str, float], absent: Iterable[str] = (),
                 joined: Iterable[str] = ()) -> tuple:
    """(``tonight_minutes`` for ``team`` from the props box store's ``player_rows``, the team's games so far this season).
    ``joined``: players known to be on the team tonight with no box row for it yet (W181.1; empty by default)."""
    have = [g for _d, g in season_games(player_rows, team, before)]
    last_mpg = consts["last_mpg"].get(team, {})
    gone = moved_on(player_rows, team, before)
    here = {n for g in have for n in g} | (set(last_mpg) if len(have) < N_ROT else set())
    mine: dict = {}
    for (tm, name), rows in player_rows.items():
        n = norm_name(name)
        for d, r in rows:
            if d < before:
                mine.setdefault(n, []).append((d, tm, float(r["min"])))
    arrived = {}
    for n in here - gone:
        hist = sorted(mine.get(n, ()))
        other = [m for _d, tm, m in hist if tm != team]
        if other and hist[-1][1] == team:
            arrived[n] = other
    for n in joined:
        if n not in here and mine.get(n):
            arrived[n] = [m for _d, _tm, m in sorted(mine[n])]
    got = tonight_minutes(have, last_mpg, official, lineup, rates, gone - set(arrived), arrived, consts.get("role"), absent)
    return got, len(have)


def shift(home: str, away: str, game_date: str, as_of, inputs: Mapping) -> dict:
    """``season_shifts``' ``credit`` piece: the home side's summed player worth on tonight's expected minutes less the away side's,
    in margin points. Worth = the committed state, carried into this season, plus this season's finished games before ``game_date``.
    No total term. No report or lineup read, or a side under ``MIN_GAMES`` games: adds 0 and says why."""
    official, lineup = inputs.get("official"), inputs.get("lineup") or {}
    if official is None and not any(lineup.values()):
        return {"margin": 0.0, "total": 0.0, "why": "no player credit: no report or lineup read."}
    before, pl = str(game_date)[:10], inputs["player_rows"]
    consts, rates = load_consts(), load_prior()["rates"]
    sides = {}
    for side, team in (("home", home), ("away", away)):
        got, n = team_tonight(team, before, pl, consts, official, lineup.get(side), rates)
        if n < MIN_GAMES or not got:
            return {"margin": 0.0, "total": 0.0, "why": f"no player credit: {team} has {n} games this season in the box."}
        sides[side] = got
    worth = Worth.load(STATE_PATH)
    worth.new_season()
    played: dict = {}
    for team in {t for t, _n in pl}:
        for d, g in season_games(pl, team, before):
            played[(team, d)] = g
    used = 0
    for r in inputs.get("residuals") or []:
        h, a = played.get((r["home"], r["date"])), played.get((r["away"], r["date"]))
        if r["date"] < before and h and a:
            worth.add(h, a, float(r["margin"]) - float(r["eng_margin"]))
            used += 1
    value = {s: worth.side({n: v["share"] for n, v in got.items() if v["share"] > 0}) for s, got in sides.items()}
    top = []
    for side, team in (("home", home), ("away", away)):
        out = [(worth.value(n), n) for n, v in sides[side].items() if v["p"] < 0.5 and v["season"] >= RULE_MPG]
        top += [f"{n} ({team}, {w:+.1f}) out" for w, n in sorted(out, reverse=True)[:2]]
    said = f"{home} {value['home']:+.2f}, {away} {value['away']:+.2f} on tonight's minutes ({used} games this season)"
    return {"margin": value["home"] - value["away"], "total": 0.0, "why": said + (f"; {', '.join(top)}." if top else ".")}
