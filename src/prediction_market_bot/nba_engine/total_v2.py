"""W182.7, PM_NBA_TOTAL_V2 (default OFF): the game total built from possessions and points per possession.

For tonight's game: each team's possessions and efficiency from a daily weighted ridge over team-games before today (the league's
own level decayed separately, luck partly taken out of threes and free throws), who plays from each player's effect on points for,
points against and possession length, an overtime allowance, and a correction for the model's own recent miss on the level. The
price moves ``weight`` of the way from today's total to this one; the margin is not touched.

The history, the player effects and the fitted coefficients are one committed file, written offline by
``12_EXPLORATORY/nba_total_182/export.py``. Result and rule: ``12_EXPLORATORY/nba_total_182/RESULT_W182_7.md``."""
from __future__ import annotations

import gzip
import json
import os
from datetime import date as Date
from pathlib import Path
from typing import Mapping, Optional, Sequence

import numpy as np

SWITCH = "PM_NBA_TOTAL_V2"
VERSION = "nba_total_v2"
REFERENCE = Path(__file__).resolve().parents[3] / "data" / "reference" / "nba_total_v2_2026_27.json.gz"
NUM = ("day", "season", "home", "points", "ps", "pace", "fgm", "tpm", "tpa", "fta", "ftm", "ot")
FIELDS = ("team", "opp") + NUM
MIN_ROWS = 300


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def load_reference(path: Path = REFERENCE) -> dict:
    with gzip.open(path, "rt") as fh:  # ledger-read-ok: one committed versioned table, ~2.5k team-games
        return json.load(fh)


def day_of(iso: str) -> int:
    return Date.fromisoformat(iso[:10]).toordinal()


def table(*blocks: Mapping[str, Sequence]) -> dict:
    """Team-game rows (one per team per game) as arrays, the blocks stacked."""
    return {k: np.concatenate([np.asarray(b[k], dtype=float if k in NUM else object) for b in blocks]) for k in FIELDS}


# ---------------------------------------------------------------- the team ratings

def _ridge(X, y, w, lam):
    A = X * w[:, None]
    return np.linalg.solve(A.T @ X + lam * np.eye(X.shape[1]), A.T @ (y - np.average(y, weights=w)))


class Ratings:
    """``predict(day, season, matchups)`` from the rows before ``day`` only; ``params``: hl, lam, luck, carry, lghl, lgcarry, window."""

    def __init__(self, rows: Mapping, params: Mapping) -> None:
        self.r, self.c = rows, dict(params)
        self.teams = sorted(set(rows["team"]) | set(rows["opp"]))
        self.ix = {t: i for i, t in enumerate(self.teams)}
        n, m = len(self.teams), len(rows["team"])
        o = np.array([self.ix[t] for t in rows["team"]])
        d = np.array([self.ix[t] for t in rows["opp"]])
        self.X = np.zeros((m, 2 * n + 1))
        self.X[np.arange(m), o] = 1
        self.X[np.arange(m), n + d] = 1
        self.X[:, 2 * n] = rows["home"] - .5
        self.P = np.zeros((m, n))
        self.P[np.arange(m), o] += 1
        self.P[np.arange(m), d] += 1
        luck, fta, ftm = self.c["luck"], rows["fta"], rows["ftm"]
        have = np.isfinite(fta) & np.isfinite(ftm)
        ft = np.where(have, ftm / np.maximum(fta, 1), 0.0)
        p3 = rows["tpm"] / np.maximum(rows["tpa"], 1)
        adj = (2 * (rows["fgm"] - rows["tpm"]) + 3 * rows["tpa"] * (luck * p3 + (1 - luck) * .36)
               + fta * (luck * ft + (1 - luck) * .78)) / rows["ps"] * 100
        self.adj = np.where(have, adj, rows["points"] / rows["ps"] * 100)   # no free-throw line: the raw points, luck left in

    def predict(self, day: int, season: int, matchups: Sequence[tuple]) -> Optional[list]:
        """[{pa, eff: (home, away), lg_ot}] per (home, away), or None under ``MIN_ROWS`` earlier rows or for an unknown team."""
        c, r = self.c, self.r
        b = (r["day"] < day) & (r["day"] > day - c["window"])
        if b.sum() < MIN_ROWS or any(t not in self.ix for m in matchups for t in m):
            return None
        age = day - r["day"][b]
        same = r["season"][b] == season
        w = .5 ** (age / c["hl"]) * np.where(same, 1, c["carry"])
        wl = .5 ** (age / c["lghl"]) * np.where(same, 1, c["lgcarry"])
        pace = r["pace"][b]
        mp = np.average(pace, weights=wl)
        cp = _ridge(self.P[b], pace, w, c["lam"])
        lg = np.average((r["points"] / r["ps"] * 100)[b], weights=wl)
        ce = _ridge(self.X[b], self.adj[b], w, c["lam"])
        lg_ot = float(np.average(r["ot"][b], weights=.5 ** (age / 400)))
        n, out = len(self.teams), []
        for h, a in matchups:
            i, j = self.ix[h], self.ix[a]
            eff = (lg + ce[i] + ce[n + j] + .5 * ce[2 * n], lg + ce[j] + ce[n + i] - .5 * ce[2 * n])
            out.append(dict(pa=float(mp + cp[i] + cp[j]), eff=(float(eff[0]), float(eff[1])), lg_ot=lg_ot))
        return out


def points(p: Mapping, who: Optional[Mapping] = None, coef: Optional[Mapping] = None) -> float:
    """The total of one prediction, overtime allowance included. ``who``: {home, away}: (d_off, d_def, d_dur) per side."""
    pa, (eh, ea) = p["pa"], p["eff"]
    if who is not None:
        (oh, dh, ph), (oa, da, pa_) = who["home"], who["away"]
        kf, ka = coef["eff"]
        eh += kf * oh + ka * da
        ea += kf * oa + ka * dh
        pa += coef["pace"] * (ph + pa_)
    return pa * (eh + ea) / 100 * (1 + p["lg_ot"] * 5 / 48)


def level_offset(model: Ratings, day: int, season: int, hl: float, k: float) -> tuple:
    """(offset, games): the decayed mean of (actual - predicted) over this season's games before ``day``, shrunk by ``k`` games."""
    r = model.r
    sel = np.flatnonzero((r["season"] == season) & (r["day"] < day) & (r["home"] == 1))
    total = {(int(d), t, o): float(p) for d, t, o, p, s in zip(r["day"], r["team"], r["opp"], r["points"], r["season"]) if s == season}
    by: dict = {}
    for i in sel:
        by.setdefault(int(r["day"][i]), []).append((r["team"][i], r["opp"][i]))
    num = den = n = 0.0
    for d, games in by.items():
        got = model.predict(d, season, games)
        if got is None:
            continue
        w = .5 ** ((day - d) / hl)
        for (h, a), p in zip(games, got):
            if (d, a, h) not in total:
                continue
            num += w * (total[(d, h, a)] + total[(d, a, h)] - points(p))
            den += w
            n += 1
    return float(num / (den + k)), int(n)


# ---------------------------------------------------------------- who plays

def lineup_delta(ref: Mapping, team: str, day: int, season_games: Sequence[tuple], shares: Mapping[str, float]) -> tuple:
    """(d_off, d_def, d_dur): five times the change in the share-weighted player effect of tonight's expected lineup against the
    lineups behind this team's rating (last season's, decayed, and this season's). ``season_games``: [(iso, {name: minutes})]."""
    if not shares:
        return (0.0, 0.0, 0.0)
    prev = ref["prev_shares"].get(team)
    w_tot, past = 0.0, {}
    if prev:
        f = ref["carry"] * .5 ** ((day - prev["day"]) / ref["base_hl"])
        w_tot = f * prev["w"]
        past = {n: f * v for n, v in prev["share"].items()}
    for iso, g in season_games:
        d, s = day_of(iso), sum(g.values())
        if d >= day or s <= 0:
            continue
        w = .5 ** ((day - d) / ref["base_hl"])
        w_tot += w
        for n, m in g.items():
            past[n] = past.get(n, 0.0) + w * m / s
    if w_tot <= 0:
        return (0.0, 0.0, 0.0)
    out = np.zeros(3)
    for n in {*shares, *past}:
        e = ref["effects"].get(n)
        if e is not None:
            out += 5 * (shares.get(n, 0.0) - past.get(n, 0.0) / w_tot) * np.asarray(e)
    return (float(out[0]), float(out[1]), float(out[2]))


def tonight_shares(season_games: Sequence[tuple], official: Optional[Mapping], lineup: Optional[Mapping], rates: Mapping) -> dict:
    """{name: expected share of floor time} from the repo's one minutes function; empty before the team's first game."""
    from prediction_market_bot.nba_engine.player_credit import tonight_minutes
    games = [g for _d, g in season_games]
    if not games:
        return {}
    got = tonight_minutes(games, {}, official, lineup, rates)
    s = sum(v["exp_min"] for v in got.values())
    return {n: v["exp_min"] / s for n, v in got.items() if v["exp_min"] > 0} if s > 0 else {}


# ---------------------------------------------------------------- this season's rows

def box_free_throws(box: Mapping, code) -> dict:
    """{(iso date, team): (made, attempted)} from the props box store (ESPN-shaped)."""
    key = "freeThrowsMade-freeThrowsAttempted"
    out = {}
    for g in box.values():
        for t in g["box"]["players"]:
            st = t["statistics"][0]
            if key not in st["keys"]:
                continue
            i, made, att = st["keys"].index(key), 0.0, 0.0
            for a in st["athletes"]:
                try:
                    m, n = str(a["stats"][i]).split("-")
                    made, att = made + float(m), att + float(n)
                except (IndexError, ValueError, KeyError):
                    continue
            if att:
                out[(g["date"], code(t["team"]["abbreviation"]))] = (made, att)
    return out


def current_rows(frame, abbr: Mapping, free: Mapping, season: int) -> dict:
    """The current-season team-game table as rows. It keeps no possessions or free throws: possessions come back from the rating
    (points per 100), game length from the pace, free throws from the box store."""
    rows = {k: [] for k in FIELDS}
    f = frame[(frame["season"] == season) & (frame["season_type"] == "regular-season")]
    for gid, game in f.groupby("game_id", sort=False):
        if len(game) != 2:
            continue
        two = list(game.to_dict("records"))
        poss = [100 * x["pts"] / x["ortg"] for x in two]
        ps = sum(poss) / 2
        minutes = sum(p * 240 / x["pace"] for p, x in zip(poss, two)) / 2 / 5
        for i, x in enumerate(two):
            o = two[1 - i]
            team, opp = abbr.get(x["team_id"]), abbr.get(o["team_id"])
            if team is None or opp is None:
                break
            iso = str(x["game_date"])[:10]
            made, att = free.get((iso, team), (np.nan, np.nan))
            for k, v in zip(FIELDS, (team, opp, day_of(iso), season, float(x["side"] == "home"), x["pts"], ps, ps / minutes * 48,
                                     x["field_goals_made"], x["three_pointers_made"], x["three_pointers_attempted"], att, made,
                                     max(0.0, round((minutes - 48) / 5)))):
                rows[k].append(v)
    return rows


# ---------------------------------------------------------------- tonight

def total(ref: Mapping, rows: Mapping, game_date: str, home: str, away: str, season_games: Mapping, tonight: Mapping,
          rates: Mapping) -> Optional[dict]:
    """{"total", "plain", "offset", "who", "pa", ...} for one game, or None with too little history or an unknown team.
    ``season_games``: {"home"/"away": [(iso, {name: minutes})]} before today; ``tonight``: who_plays.news' two feeds."""
    day, season = day_of(game_date), ref["season"]
    model = Ratings(rows, ref["params"])
    got = model.predict(day, season, [(home, away)])
    if got is None:
        return None
    p = got[0]
    who, listed = {}, {}
    for side, team in (("home", home), ("away", away)):
        shares = tonight_shares(season_games[side], tonight.get("official"), (tonight.get("lineup") or {}).get(side), rates)
        who[side] = lineup_delta(ref, team, day, season_games[side], shares)
        listed[side] = round(sum(v for n, v in shares.items() if n in ref["effects"]), 3)
    offset, games = level_offset(model, day, season, ref["level"]["hl"], ref["level"]["k"])
    plain = points(p)
    full = points(p, who, ref["who"]) + offset
    return dict(total=full, plain=plain, who_points=full - plain - offset, offset=offset, offset_games=games, pa=p["pa"],
                eff=list(p["eff"]), rated_share=listed)


def rows_through(rows: Mapping) -> str:
    return Date.fromordinal(int(rows["day"].max())).isoformat()


def usual_pace(now: Mapping, team: str, day: int, min_games: int = 10) -> Optional[float]:
    """The team's mean possessions per 48 this season before ``day``, or None under ``min_games``."""
    v = [p for t, d, p in zip(now["team"], now["day"], now["pace"]) if t == team and d < day]
    return sum(v) / len(v) if len(v) >= min_games else None


def correction(ref: Mapping, frame, ids: Mapping, box: Mapping, code, player_rows: Mapping, tonight: Mapping, rates: Mapping,
               game_date: str, home: str, away: str, today: float) -> tuple:
    """(points to add to today's total, the game's pieces). ``frame``: the current-season team-game table; ``ids``: {abbr: team id};
    ``today``: the total as priced without this. Raises ValueError when there is nothing to build from."""
    from prediction_market_bot.nba_engine import who_plays as WP
    abbr = {ids[t]: t for t in ref["teams"] if t in ids}
    now = current_rows(frame, abbr, box_free_throws(box, code), ref["season"])
    before = [i for i, d in enumerate(now["day"]) if d < day_of(game_date)]
    rows = table(ref["rows"], {k: [v[i] for i in before] for k, v in now.items()})
    games = {s: WP.season_games(player_rows, t, game_date) for s, t in (("home", home), ("away", away))}
    got = total(ref, rows, game_date, home, away, games, tonight, rates)
    if got is None:
        raise ValueError("too little history, or a team the history does not know")
    got["rows_through"] = rows_through(rows)
    got["usual_pace"] = [usual_pace(now, t, day_of(game_date)) for t in (home, away)]     # W183.1
    return ref["weight"] * (got["total"] - today), got
