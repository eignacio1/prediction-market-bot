"""NHL game-level xG splits from Muse's MoneyPuck game-by-game chunks (W152.3, H-DEPTH-NHL-XG-1; spec 12_EXPLORATORY/archive_nhl_xg/SPEC.md).

Two layer-3 splits, oriented to the MARKET FAVOURITE (a game leaf says who the factor favours relative to the price):
  ``xg_luck@side``  -- finishing vs xG: per team, over its last 20 prior games, ((GF - GA) - (xGF - xGA)) per game at 5on5; game gap =
                       favourite minus underdog. Leaves: fav_luckier / even / dog_luckier (terciles fitted on the train part only).
  ``xg_trend@side`` -- xG momentum: per team, 5on5 xG share over the last 5 prior games minus the last 20; game gap = favourite minus
                       underdog. Leaves: fav_rising / flat / dog_rising.
Deliberately NOT an xG-share split: the NHL engine already carries 5v5 xG for / against rates (nhl_engine/inputs.py) and W112.4 already tested
high-danger shot quality (nhl_engine/filters.py). Luck and trend are residual / change terms the engine does not carry.
Point-in-time: a team's features use only games dated STRICTLY BEFORE the game's date (no same-day row), and fewer than ``MIN_PRIOR`` prior
games gives ``unknown`` (counted, never scored, never imputed). Rolling windows stay inside the table passed in (one season at a time).
Source: MoneyPuck.com game-by-game team file, via Muse's archive at a pinned SHA (credit MoneyPuck; free for non-commercial use, research only).
Built OFF: ``PM_NHL_ARCHIVE_XG`` (default off); the table on the box is Earl's call (B-134). Nothing here calls the router.
Applies when: tagging an NHL moneyline row whose favourite and underdog are known, before routing, in shadow. Interface: ``split_leaves(...)``.
"""
from __future__ import annotations

import csv
import gzip
import os
from typing import Mapping, Optional, Sequence

SPLIT_NAMES = ("xg_luck@side", "xg_trend@side")
LEAVES = {"xg_luck@side": ("fav_luckier", "even", "dog_luckier"), "xg_trend@side": ("fav_rising", "flat", "dog_rising")}
LUCK_WINDOW = 20
TREND_SHORT = 5
MIN_PRIOR = 10
SITUATION = "5on5"
ARCHIVE_REPO = "eignacio1/sports-intel-archive"
ARCHIVE_SHA = "feab5346af580ae17496c4a6e9a62b2bb75bca74"


class PITViolation(ValueError):
    """An input that was not known before the row's date."""


def nhl_archive_xg_on() -> bool:
    """Default OFF (built OFF, W152.3): PM_NHL_ARCHIVE_XG=on turns the tagging on. Nothing in the router calls this module."""
    return os.environ.get("PM_NHL_ARCHIVE_XG", "off").strip().lower() == "on"


def assert_pit(source_day: Optional[str], row_day: str) -> None:
    """YYYYMMDD strings compare lexically. A source dated on or after the row's day is a leak."""
    if source_day and source_day >= row_day:
        raise PITViolation(f"source dated {source_day} is not before row day {row_day}")


def prior_games(team_games: Sequence[Mapping], day: str) -> list:
    """The team's games dated strictly before ``day`` (YYYYMMDD), oldest first. Same-day rows are never prior."""
    return sorted((g for g in team_games if str(g["date"]) < day), key=lambda g: (str(g["date"]), str(g.get("game_id", ""))))


def _share(ws: Sequence[Mapping]) -> Optional[float]:
    f, a = sum(float(g["xgf"]) for g in ws), sum(float(g["xga"]) for g in ws)
    return f / (f + a) if f + a > 0 else None


def team_features(prior: Sequence[Mapping]) -> Optional[dict]:
    """{'luck': goals per game that results outran xG differential, 'trend': xG share last 5 minus last 20, 'n_prior': games} or None under
    MIN_PRIOR prior games. ``prior`` must already be strictly earlier games, oldest first (use ``prior_games``)."""
    if len(prior) < MIN_PRIOR:
        return None
    w = list(prior)[-LUCK_WINDOW:]
    luck = sum((float(g["gf"]) - float(g["ga"])) - (float(g["xgf"]) - float(g["xga"])) for g in w) / len(w)
    s5, s20 = _share(w[-TREND_SHORT:]), _share(w)
    if s5 is None or s20 is None:
        return None
    return {"luck": luck, "trend": s5 - s20, "n_prior": len(prior)}


def game_gaps(fav: Optional[dict], dog: Optional[dict]) -> Optional[dict]:
    """Favourite minus underdog for each feature; None when either team lacks features."""
    if not fav or not dog:
        return None
    return {"xg_luck@side": fav["luck"] - dog["luck"], "xg_trend@side": fav["trend"] - dog["trend"]}


def quantile(sorted_vals: Sequence[float], q: float) -> float:
    """Linear-interpolation quantile (numpy's default), pure python so the filter needs no numpy."""
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("empty")
    pos = q * (n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def fit_cuts(gaps: Sequence[float]) -> tuple:
    """(33rd, 67th) percentile of the gaps it is given: pass the TRAIN part only."""
    s = sorted(gaps)
    return quantile(s, 1 / 3), quantile(s, 2 / 3)


def leaf(split: str, gap: Optional[float], cuts: Optional[tuple]) -> str:
    """Tercile leaf of a gap. ``unknown`` with no gap or no fitted cuts."""
    if gap is None or not cuts:
        return "unknown"
    lo, hi = cuts
    names = LEAVES[split]
    return names[2] if gap <= lo else names[0] if gap >= hi else names[1]


def split_leaves(day: str, fav_games: Sequence[Mapping], dog_games: Sequence[Mapping], cuts: Optional[Mapping] = None) -> dict:
    """{split_name: leaf} for one game on ``day`` (YYYYMMDD). ``fav_games`` / ``dog_games`` are each team's table rows (any date: the
    point-in-time cut is applied here). ``cuts`` = {split_name: (lo, hi)} fitted on a train part; without it every leaf is ``unknown``."""
    gaps = game_gaps(team_features(prior_games(fav_games, day)), team_features(prior_games(dog_games, day)))
    return {s: leaf(s, (gaps or {}).get(s), (cuts or {}).get(s)) for s in SPLIT_NAMES}


def load_table(path: str) -> dict:
    """{team: [row, ...]} from ``xg_team_games_<season>.csv.gz`` (situation 5on5 only), rows with date, game_id, gf, ga, xgf, xga."""
    out: dict = {}
    with gzip.open(path, "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["situation"] != SITUATION:
                continue
            out.setdefault(r["team"], []).append({"game_id": r["game_id"], "date": r["date"], "ha": r["ha"], "opp": r["opp"],
                                                  "gf": float(r["goalsFor"]), "ga": float(r["goalsAgainst"]),
                                                  "xgf": float(r["xGoalsFor"]), "xga": float(r["xGoalsAgainst"])})
    for v in out.values():
        v.sort(key=lambda g: (g["date"], g["game_id"]))
    return out
