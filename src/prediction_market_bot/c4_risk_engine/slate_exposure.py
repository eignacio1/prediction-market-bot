"""W173.5: same-game dependence between tonight's game-line bets, and what that does to a bad night. Pure: no I/O, no order.

Model (M6 Gaussian copula): each game has one latent home margin M and one latent total T. Moneyline and spread rungs load on M, totals on T,
team totals on both, so two rungs of one variable are perfectly nested. Loadings use the implied sd of margin / total read off this season's
price ladders (``12_EXPLORATORY/slate_risk/ladders.py``); corr(M, T) from ``joint_structure`` / ``nfl_joint_structure``. No outcome is used.

NOT MODELLED (treated as independent, counted in ``n_unmodelled``): player props, period markets, MLB. Those figures UNDERSTATE risk.
A Gaussian copula has no asymptotic tail dependence, so the 1-in-100 figure is a floor on joint extremes, not a bound.

``PM_SAME_GAME_DRAWS`` (default OFF) is read by ``decision_trees.row_sizing``; off means sizing is exactly as before this module.
"""
from __future__ import annotations

import os
import re
import zlib
from statistics import NormalDist
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

SWITCH_ENV = "PM_SAME_GAME_DRAWS"
# sport -> (sd of home margin, sd of game total, corr(margin, total))
GAME_SD: Dict[str, Tuple[float, float, float]] = {"NBA": (12.6, 17.4, 0.029), "NFL": (11.8, 12.6, 0.0), "NHL": (2.46, 2.35, 0.0)}
NIGHT_CORR = 0.045  # between-game correlation of totals, NBA, W161.4; applying it to favourites is an assumption
_SERIES = re.compile(r"^KX(NBA|NFL|NHL)(GAME|SPREAD|TOTAL|TEAMTOTAL)-")
_N = NormalDist()


def parse(ticker: Optional[str]) -> Optional[Tuple[str, str, str, str, float]]:
    """(sport, family, game, team, strike number) for a game-line ticker, else None."""
    t = str(ticker or "")
    m = _SERIES.match(t)
    parts = t.split("-")
    if not m or len(parts) != 3:
        return None
    s = re.match(r"^([A-Z]*)([0-9.]*)$", parts[2])
    if not s:
        return None
    sport, fam, game, team = m.group(1), m.group(2), parts[1], s.group(1)
    if fam != "TOTAL" and not (team and (game.endswith(team) or game[7:].startswith(team))):
        return None
    return sport, fam, game, team, float(s.group(2) or 0)


def loading(sport: str, family: str, game: str, team: str) -> Tuple[float, float]:
    """(a_M, a_T): the market's YES latent is a_M*M + a_T*T, with unit variance. M = home margin (game code = date + away + home)."""
    sd_m, sd_t, rho = GAME_SD[sport]
    side = 1.0 if game.endswith(team) else -1.0
    if family in ("GAME", "SPREAD"):
        return side, 0.0
    if family == "TOTAL":
        return 0.0, 1.0
    norm = (sd_m ** 2 + sd_t ** 2 + 2.0 * side * rho * sd_m * sd_t) ** 0.5  # team score = (T +/- M) / 2
    return side * sd_m / norm, sd_t / norm


def _rng(key: str, seed: int) -> np.random.Generator:
    return np.random.default_rng([zlib.crc32(key.encode()), seed])


def game_factors(sport: str, game: str, n: int, seed: int = 0, night: Optional[Tuple[np.ndarray, np.ndarray]] = None,
                 night_corr: float = 0.0, favourite: int = 0) -> Tuple[np.ndarray, np.ndarray]:
    """(M, T) draws for one game. ``night`` = shared (favourites, overs) factors; ``favourite`` = +1 home, -1 away, 0 unknown."""
    g = _rng(f"{sport}|{game}", seed)
    e_m, e_t = g.standard_normal(n), g.standard_normal(n)
    rho = GAME_SD[sport][2]
    e_t = rho * e_m + (1.0 - rho ** 2) ** 0.5 * e_t
    if night is None or night_corr <= 0:
        return e_m, e_t
    a, b = night_corr ** 0.5, (1.0 - night_corr) ** 0.5
    m = e_m if not favourite else favourite * a * night[0] + b * e_m
    return m, a * night[1] + b * e_t


def wins(leg: dict, factors: Tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """Boolean 'this leg wins' over the game's factor draws. ``leg`` needs ticker, side, price_yes."""
    sport, fam, game, team, _ = parse(leg["ticker"])
    a_m, a_t = loading(sport, fam, game, team)
    p = leg.get("price_yes")
    p = min(max(float(0.5 if p is None else p), 1e-4), 1.0 - 1e-4)
    yes = a_m * factors[0] + a_t * factors[1] > _N.inv_cdf(1.0 - p)
    return yes if leg.get("side") == "yes" else ~yes


def draws(leg: dict, n: int = 2000, seed: int = 0) -> Optional[np.ndarray]:
    """The ``row_sizing.DRAWS_PROVIDER`` signature: shared draws for legs of one game, None for a market this module does not model."""
    p = parse(leg.get("ticker"))
    return None if p is None else wins(leg, game_factors(p[0], p[2], n, seed))


def dollar_sd(q: float) -> float:
    """sd of the profit on one dollar spent on a contract bought at price q."""
    q = min(max(float(q), 1e-4), 1.0 - 1e-4)
    return ((1.0 - q) / q) ** 0.5


def variance_neutral_stake(flat: float, q_new: float, new: np.ndarray, open_legs: Sequence[Tuple[float, float, np.ndarray]]) -> float:
    """Largest stake (never above ``flat``) that adds no more variance of dollars than an unrelated ``flat`` bet would.
    ``open_legs`` = (stake, price paid, win draws) of the same game. s = f (sqrt(b^2+1) - b), b = sum s_j sd_j rho_j / (f sd_new)."""
    if flat <= 0 or not open_legs:
        return flat
    x = np.asarray(new, float)
    cov = 0.0
    for stake, q, d in open_legs:
        y = np.asarray(d, float)
        if x.std() and y.std():
            cov += float(stake) * dollar_sd(q) * float(np.corrcoef(x, y)[0, 1])
    b = cov / (float(flat) * dollar_sd(q_new))
    return float(flat) * min(1.0, (b * b + 1.0) ** 0.5 - b)


def _favourites(legs: Iterable[dict]) -> Dict[str, int]:
    """game -> +1 / -1 from the implied home margin of its moneyline and spread legs."""
    mu: Dict[str, List[float]] = {}
    for leg in legs:
        p = parse(leg.get("ticker"))
        if p and p[1] in ("GAME", "SPREAD") and leg.get("price_yes") is not None:
            sport, fam, game, team, k = p
            px = min(max(float(leg["price_yes"]), 0.01), 0.99)
            line = k - 0.5 if fam == "SPREAD" else 0.0
            side = 1.0 if game.endswith(team) else -1.0
            mu.setdefault(game, []).append(side * (line + GAME_SD[sport][0] * _N.inv_cdf(px)))
    return {g: int(np.sign(np.mean(v))) for g, v in mu.items()}


def win_matrix(bets: Sequence[dict], n: int = 20000, night_corr: float = NIGHT_CORR, same_game: bool = True, seed: int = 0) -> np.ndarray:
    """(n_bets, n) booleans. ``same_game=False`` = every bet its own coin (what sizing assumes today)."""
    night = (_rng("night|fav", seed).standard_normal(n), _rng("night|over", seed).standard_normal(n))
    fav = _favourites(bets)
    cache: Dict[str, Any] = {}
    out = np.empty((len(bets), n), bool)
    for i, leg in enumerate(bets):
        p = parse(leg.get("ticker"))
        if p is None or not same_game:
            q = float(leg.get("price_yes", 0.5))
            yes = _rng(f"coin|{i}|{leg.get('ticker')}", seed).random(n) < q
            out[i] = yes if leg.get("side") == "yes" else ~yes
            continue
        key = f"{p[0]}|{p[2]}"
        if key not in cache:
            cache[key] = game_factors(p[0], p[2], n, seed, night, night_corr, fav.get(p[2], 0))
        out[i] = wins(leg, cache[key])
    return out


def pnl_per_dollar(bets: Sequence[dict], w: np.ndarray, cost: Optional[Sequence[float]] = None) -> np.ndarray:
    """(n_bets, n) profit per dollar spent. ``cost`` = all-in price paid per contract; default the price of the side (no fee)."""
    q = [float(b.get("price_yes", 0.5)) if b.get("side") == "yes" else 1.0 - float(b.get("price_yes", 0.5)) for b in bets]
    c = np.clip(np.asarray(q if cost is None else cost, float), 0.01, 0.995)
    return w / c[:, None] - 1.0


def report(bets: Sequence[dict], n: int = 20000, night_corr: float = NIGHT_CORR, seed: int = 0) -> dict:
    """Tonight's open bets (ticker, side, price_yes, stake_usd) -> effective independent bets and the 1-in-20 / 1-in-100 loss and the
    1% expected shortfall in dollars."""
    bets = [b for b in bets if b.get("price_yes") is not None]
    if not bets:
        return {"n_bets": 0, "effective_bets": 0.0, "staked_usd": 0.0, "loss_1_in_20_usd": 0.0, "loss_1_in_100_usd": 0.0,
                "loss_1_in_100_independent_usd": 0.0, "expected_shortfall_1pct_usd": 0.0, "n_unmodelled": 0, "night_corr": night_corr}
    stake = np.asarray([float(b.get("stake_usd", 1.0)) for b in bets])
    dep = stake @ pnl_per_dollar(bets, win_matrix(bets, n, night_corr, True, seed))
    ind = stake @ pnl_per_dollar(bets, win_matrix(bets, n, night_corr, False, seed))
    worst = np.sort(dep)[:max(int(n * 0.01), 1)]  # expected shortfall: mean loss in the worst 1%
    return {"n_bets": len(bets), "expected_shortfall_1pct_usd": float(-worst.mean()), "effective_bets": float(len(bets) * ind.var() / dep.var()) if dep.var() else float(len(bets)),
            "staked_usd": float(stake.sum()), "loss_1_in_20_usd": float(-np.quantile(dep, 0.05)),
            "loss_1_in_100_usd": float(-np.quantile(dep, 0.01)), "loss_1_in_100_independent_usd": float(-np.quantile(ind, 0.01)),
            "n_unmodelled": sum(parse(b.get("ticker")) is None for b in bets), "night_corr": night_corr}


def enabled(value: Optional[str] = None) -> bool:
    return str(os.environ.get(SWITCH_ENV, "") if value is None else value).strip().lower() == "on"


if __name__ == "__main__":  # python -m ...slate_exposure bets.json  ([{ticker, side, price_yes, stake_usd}, ...])
    import json
    import sys

    with open(sys.argv[1]) as fh:
        print(json.dumps(report(json.load(fh)), indent=2))  # ledger-read-ok: one night's bets file, passed by hand
