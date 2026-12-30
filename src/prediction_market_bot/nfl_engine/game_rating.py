"""NFL game rating (W180.2): our own margin and total for one game, and the terms behind them.

Pure numpy. The builder (``12_EXPLORATORY/nfl_rating_180/build.py``) fits a small dated state off the server
(team offence and defence, passer values, home edge, term sizes, this week's inputs) and writes
``data/reference/nfl_game_ratings.json``; ``rate`` turns a state and a game into the number. The judged research
and the live call go through the same ``rate``. LOGGED ONLY: nothing here moves a price, an order or a centre.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np

from prediction_market_bot.nfl_engine import who_is_out as W

RATINGS_PATH = Path(__file__).resolve().parents[3] / "data" / "reference" / "nfl_game_ratings.json"
FLAG = "PM_NFL_GAME_RATING"
MAX_STATE_AGE_DAYS = 9          # one week plus two days: older ratings are not stamped
UNITS_OWN, UNITS_OPP = ("OL", "SK"), ("DL", "BK", "CB")   # own units lower own points; opponent units raise them
SHORT_REST, BYE_REST, WIND_KNEE = 6, 13, 10.0
DEAD = ("OUT", "LOCKED", "LOCKED_BYE")
ALIAS = {"JAC": "JAX"}          # Kalshi's code -> nflverse's
# W186.1: a starter change counts from the day it is public, not from the next weekly build. OFF unless PM_NFL_QB_KNOWN=on.
QB_KNOWN_FLAG = "PM_NFL_QB_KNOWN"
QB_DATES_PATH = Path(__file__).resolve().parents[3] / "data" / "reference" / "nfl_qb_change_dates.csv"
# Extra multiple of (old man's worth - new man's worth). Least squares on the dated change games of seasons before 2026
# (12_EXPLORATORY/nfl_playoffs_186/score.py); refit before the 2027 season. Its own gain was NOT shown: the date does the work.
QB_DROP_K = 0.591


# ---------------------------------------------------------------- the fit
def fit_teams(rows: dict, teams: list, lam: float) -> dict:
    """Weighted ridge: y = mu + off[team] + def[opp]. ``rows`` = arrays team, opp (indices), y, w. mu is not penalised."""
    n, k = len(rows["y"]), len(teams)
    x = np.zeros((n, 2 * k + 1))
    x[np.arange(n), rows["team"]] = 1.0
    x[np.arange(n), k + rows["opp"]] = 1.0
    x[:, -1] = 1.0
    xw = x * rows["w"][:, None]
    pen = np.full(2 * k + 1, float(lam))
    pen[-1] = 0.0
    beta = np.linalg.solve(xw.T @ x + np.diag(pen), xw.T @ rows["y"])
    return {"mu": float(beta[-1]), "off": {t: float(beta[i]) for i, t in enumerate(teams)},
            "def": {t: float(beta[k + i]) for i, t in enumerate(teams)}}


def qb_value(epa_sum: float, n: float, prior: float, prior_n: float, league: float, per_game: float) -> float:
    """Points per game above an average passer: EPA a dropback shrunk to ``prior``."""
    return ((epa_sum + prior_n * prior) / (n + prior_n) - league) * per_game


# ---------------------------------------------------------------- one game
def rate(state: dict, game: dict) -> dict:
    """``game``: home, away, neutral, home_qb, away_qb (passer ids), home_out / away_out ({unit: usual snap share
    missing}), home_rest, away_rest, wind (mph, 0 indoors), week, home_state / away_state (stakes).
    Margin is home minus away. ``terms`` are in home-margin and total points and add up to the answer."""
    h, a = game["home"], game["away"]
    off, dfn, coef = state["off"], state["def"], state.get("coef", {})
    for t in (h, a):
        if t not in off:
            raise KeyError(f"no rating for team {t}")
    hfa = 0.0 if game.get("neutral") else state["hfa"]
    terms: dict = {}

    def add(name: str, home_pts: float, away_pts: float) -> None:
        terms[name] = {"margin": home_pts - away_pts, "total": home_pts + away_pts}

    add("league_and_home_edge", state["mu"] + hfa / 2.0, state["mu"] - hfa / 2.0)
    add("teams", off[h] + dfn[a], off[a] + dfn[h])
    qb = state["qb"]
    unknown = state.get("qb_unknown", 0.0)
    add("quarterback", qb.get(game.get("home_qb") or "", unknown), qb.get(game.get("away_qb") or "", unknown))
    ho, ao = game.get("home_out") or {}, game.get("away_out") or {}
    add("starters_out",
        sum(coef.get(u, 0.0) * ho.get(u, 0.0) for u in UNITS_OWN) + sum(coef.get(u, 0.0) * ao.get(u, 0.0) for u in UNITS_OPP),
        sum(coef.get(u, 0.0) * ao.get(u, 0.0) for u in UNITS_OWN) + sum(coef.get(u, 0.0) * ho.get(u, 0.0) for u in UNITS_OPP))
    hr, ar = game.get("home_rest"), game.get("away_rest")
    rest = 0.0
    if hr is not None and ar is not None:
        rest += coef.get("short_road", 0.0) * (1.0 if ar < SHORT_REST and not game.get("neutral") else 0.0)
        rest += coef.get("bye", 0.0) * ((hr >= BYE_REST) - (ar >= BYE_REST))
    add("rest", rest / 2.0, -rest / 2.0)
    wind = coef.get("wind", 0.0) * max(0.0, float(game.get("wind") or 0.0) - WIND_KNEE)
    add("wind", wind / 2.0, wind / 2.0)
    stakes = 0.0
    if (game.get("week") or 0) >= 17 and game.get("home_state") and game.get("away_state"):
        hd, ad = game["home_state"] in DEAD, game["away_state"] in DEAD
        stakes = coef.get("stakes", 0.0) * (float(ad) - float(hd))
    add("stakes", stakes / 2.0, -stakes / 2.0)
    return {"margin": float(sum(t["margin"] for t in terms.values())), "total": float(sum(t["total"] for t in terms.values())), "terms": terms}


# ---------------------------------------------------------------- live
def load(path: Optional[Path] = None) -> dict:
    return json.loads(Path(path or RATINGS_PATH).read_text())  # ledger-read-ok: reference file committed to git, changes only through a PR


def qb_known_on() -> bool:
    return os.environ.get(QB_KNOWN_FLAG, "").strip().lower() in ("1", "on", "true", "yes")


def load_changes(path: Optional[Path] = None) -> list:
    try:
        with open(path or QB_DATES_PATH, newline="") as f:  # ledger-read-ok: reference file committed to git
            return [r for r in csv.DictReader(f) if r.get("verdict") == "CONFIRMED" and r.get("first_date")]
    except OSError:
        return []


def known_starter(wk: dict, game: dict, as_of: datetime, rows: list) -> tuple:
    """(game, qb values, points to add to the home margin, {side: what was assumed and since when}).
    A dated row applies when it was public on or before ``as_of`` and before game day."""
    state, names = wk["state"], wk["state"].get("qb_names") or {}
    game, qb, extra, said = dict(game), dict(state["qb"]), 0.0, {}
    for side, sign in (("home", 1.0), ("away", -1.0)):
        named = f"{game.get(side + '_qb_name')} ({game.get(side + '_qb_why') or 'weekly build'}, built {state['as_of_utc'][:10]})"
        hit = [r for r in rows if int(r["season"]) == wk["season"] and int(r["week"]) == wk["week"]
               and ALIAS.get(r["team"], r["team"]) == game[side]
               and r["first_date"] <= as_of.date().isoformat() and r["first_date"] < str(game.get("gameday") or "")]
        if not hit:
            said[side] = named
            continue
        r = max(hit, key=lambda x: x["first_date"])
        new, old = names.get(r["qb_claimed"]), names.get(r["qb_before"])
        if old is None:      # no worth for the old man: the drop cannot be sized, so the change is not applied, and said
            said[side] = f"{named}; change to {r['qb_claimed']} dated {r['first_date']} NOT applied: no value for {r['qb_before']}"
            continue
        unknown = state.get("qb_unknown", 0.0)
        pid = new or f"new:{r['qb_claimed']}"
        qb.setdefault(pid, unknown)
        game[side + "_qb"], game[side + "_qb_name"] = pid, r["qb_claimed"]
        extra -= sign * QB_DROP_K * (qb.get(old, unknown) - qb[pid])
        said[side] = f"{r['qb_claimed']} (public {r['first_date']}, replaces {r['qb_before']}{'' if new else ', no passing history'})"
    return game, qb, extra, said


def named_passers(season: int, week: int, teams, gameday: str, as_of: datetime, rows: Optional[list] = None) -> dict:
    """{team: (named man, benched man)} for dated starter changes public by ``as_of`` and before game day (the rule of ``known_starter``)."""
    got: dict = {}
    for r in sorted(load_changes() if rows is None else rows, key=lambda x: x["first_date"]):
        team = ALIAS.get(r["team"], r["team"])
        if (int(r["season"]) == season and int(r["week"]) == week and team in teams
                and r["first_date"] <= as_of.date().isoformat() and r["first_date"] < gameday):
            got[team] = (r["qb_claimed"], r["qb_before"])
    return got


def file_starters(season: int, week: int, teams, as_of: datetime, doc: Optional[dict] = None) -> dict:
    """{team: starter} as the ratings file names him for this week, so the player lines and the margin price the same passer.
    Empty when the file holds no fresh state for the week."""
    got: dict = {}
    for wk in (doc or load())["weeks"]:
        built = datetime.fromisoformat(wk["state"]["as_of_utc"].replace("Z", "+00:00"))
        if wk["season"] != season or wk["week"] != week or not 0 <= (as_of - built).total_seconds() <= MAX_STATE_AGE_DAYS * 86400:
            continue
        for g in wk["games"]:
            got.update({g[s]: g[s + "_qb_name"] for s in ("home", "away") if g[s] in teams and g.get(s + "_qb_name")})
    return got


def listed_out(wk: dict, game: dict, as_of: datetime, rows: Optional[list] = None) -> tuple:
    """(game with home_out / away_out from the who-is-out list, what was assumed). A side the list cannot speak for keeps the file's."""
    rows = W.load() if rows is None else rows
    game, said = dict(game), []
    for side in ("home", "away"):
        men, state = W.for_team(rows, wk["season"], wk["week"], game[side], as_of)
        if state == "ok" or men:
            game[side + "_out"] = W.units(men)
        said.append(f"{side} {W.said(men, state)}")
    return game, "; ".join(said) + (f" (list built {rows[0]['built_utc'][:10]})" if rows else "")


def rating_for(home: str, away: str, as_of: datetime, doc: Optional[dict] = None, wind: Optional[float] = None) -> Optional[dict]:
    """Our number for ``away`` at ``home`` as of ``as_of``; None when the file holds no state for it (old, or not this game).
    ``wind`` overrides the file's forecast."""
    doc = doc or load()
    as_of = as_of.astimezone(timezone.utc)
    home, away = ALIAS.get(home, home), ALIAS.get(away, away)
    for wk in doc["weeks"]:
        built = datetime.fromisoformat(wk["state"]["as_of_utc"].replace("Z", "+00:00"))
        if not 0 <= (as_of - built).total_seconds() <= MAX_STATE_AGE_DAYS * 86400:
            continue
        for g in wk["games"]:
            if g["home"] == home and g["away"] == away:
                state, extra, said, out_said = wk["state"], 0.0, None, None
                if W.on():
                    g, out_said = listed_out(wk, g, as_of)
                if qb_known_on():
                    g, qb, extra, said = known_starter(wk, g, as_of, load_changes())
                    state = {**state, "qb": qb}
                out = rate(state, g if wind is None else {**g, "wind": wind})
                got = {**out, "home_qb": g.get("home_qb_name"), "away_qb": g.get("away_qb_name"), "built": wk["state"]["as_of_utc"]}
                if out_said is not None:
                    got["out_assumed"] = out_said
                if said is not None:
                    got["terms"]["quarterback_drop"] = {"margin": extra, "total": 0.0}
                    got["margin"] = float(got["margin"] + extra)
                    got["qb_since"] = f"home {said['home']}; away {said['away']}"
                return got
    return None


def stamp(home: str, away: str, as_of: datetime, doc: Optional[dict] = None) -> dict:
    """The one draw stamp. {} unless PM_NFL_GAME_RATING is set. Never raises: a missing number is said, not guessed."""
    if os.environ.get(FLAG, "") != "1":
        return {}
    try:
        got = rating_for(home, away, as_of, doc)
    except (OSError, ValueError, KeyError) as e:
        return {"game_rating": f"not computed: {type(e).__name__}"}
    if got is None:
        return {"game_rating": "no rating for this game at this time"}
    since = {"game_rating_qb": got["qb_since"]} if "qb_since" in got else {}
    if "out_assumed" in got:
        since["game_rating_out"] = got["out_assumed"]
    return {**since, "game_rating": f"margin {got['margin']:+.2f} total {got['total']:.2f} (home {home}; qb {got['home_qb']} / {got['away_qb']}; built {got['built']})",
            "game_rating_margin": f"{got['margin']:.3f}"}                       # W182.3: the number own_centre.py reads
