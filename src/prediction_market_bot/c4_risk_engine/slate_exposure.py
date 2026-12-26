"""W173.5: same-game dependence between tonight's game-line bets, and what that does to a bad night. Pure: no I/O, no order.

Model (M6 Gaussian copula): each game has one latent home margin M and one latent total T. Moneyline and spread rungs load on M, totals on T,
team totals on both, so two rungs of one variable are perfectly nested. Loadings use the implied sd of margin / total read off this season's
price ladders (``12_EXPLORATORY/slate_risk/ladders.py``); corr(M, T) from ``joint_structure`` / ``nfl_joint_structure``. No outcome is used.

Player props carry the measured player / team links (W176.6). A leg with no measured link to the rest of its game (period markets, MLB,
unlisted stats, unmeasured pairs) is fully linked in the adverse direction. A leg with no game key at all is an independent coin.
``n_unmodelled`` counts legs that are neither a game line nor a listed prop.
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


# W176.6: player props and the game key. A pair with no measured link is FULLY linked in the adverse direction (the leg loses on the
# draws where the rest of its game loses), so an unmeasured market can only make a bad night worse, never better.
_GAME_KEY = re.compile(r"^KX(NBA|NFL|NHL|MLB)[A-Z0-9]*-(\d{2}[A-Z]{3}\d{2}[A-Z0-9]+)-")
_PROP = re.compile(r"^KX(NBA|NFL|NHL)(PTS|REB|AST|3PT|PASSYDS|PASSATT|PASSCOMP|RECYDS|REC|RSHYDS|RSHATT|ANYTD|TD|GOAL)$")
# realised correlations: 12_EXPLORATORY/joint_structure (NBA W161.4, NHL) and nfl_joint_structure (W166.2). NFL rows are role
# pairs (WR1, QB1, RB1); a ticker names no role, so every passer/receiver pair takes the WR1 figure.
_SAME_PLAYER = {("NBA", "PTS", "REB"): 0.231, ("NBA", "AST", "PTS"): 0.139, ("NBA", "AST", "REB"): 0.192, ("NBA", "3PT", "PTS"): 0.578,
                ("NFL", "REC", "RECYDS"): 0.793}
_TEAMMATE = {("NBA", "PTS", "PTS"): 0.001, ("NHL", "PTS", "PTS"): 0.097, ("NFL", "PASSYDS", "RECYDS"): 0.361,
             ("NFL", "PASSCOMP", "REC"): 0.326, ("NFL", "PASSATT", "REC"): 0.261}
_OWN_TEAM_POINTS = {("NBA", "PTS"): 0.188, ("NHL", "PTS"): 0.337, ("NHL", "GOAL"): 0.164, ("NFL", "RECYDS"): 0.207,
                    ("NFL", "PASSYDS"): 0.318, ("NFL", "ANYTD"): 0.348}
_OWN_MARGIN = {("NFL", "RSHYDS"): 0.249, ("NFL", "RSHATT"): 0.249}


def game_key(ticker: Any) -> Optional[str]:
    """``SPORT|GAMECODE`` for any market of a game (lines, props, periods), else None."""
    m = _GAME_KEY.match(str(ticker or ""))
    return f"{m.group(1)}|{m.group(2)}" if m else None


def parse_prop(ticker: Any) -> Optional[Tuple[str, str, str, str]]:
    """(sport, stat, team, player id) for a modelled player prop, else None."""
    parts = str(ticker or "").split("-")
    m = _PROP.match(parts[0]) if len(parts) >= 3 else None
    if not m or game_key(ticker) is None:
        return None
    teams, who = parts[1][7:], parts[2]
    team = next((who[:k] for k in (3, 2) if len(who) > k and (teams.startswith(who[:k]) or teams.endswith(who[:k]))), None)
    if team is None:
        return None
    return m.group(1), "ANYTD" if m.group(2) == "TD" else m.group(2), team, who


def _prop_prop(a: tuple, b: tuple) -> Optional[float]:
    sport, s1, s2 = a[0], min(a[1], b[1]), max(a[1], b[1])
    if a[3] == b[3]:
        return 1.0 if s1 == s2 else _SAME_PLAYER.get((sport, s1, s2))
    return _TEAMMATE.get((sport, s1, s2)) if a[2] == b[2] else None


def _prop_line(prop: tuple, line: tuple) -> Optional[float]:
    """The measured link between a prop and a parsed game line, else None."""
    sport, stat, team, _ = prop
    _, family, game, side_team, _ = line
    if family == "TEAMTOTAL":
        return _OWN_TEAM_POINTS.get((sport, stat)) if side_team == team else None
    if family in ("GAME", "SPREAD"):
        return _OWN_MARGIN.get((sport, stat))
    return None


def link_missing(a: Any, b: Any) -> Optional[str]:
    """Why the joint of two tickers of one game is not measured, or None. Two game lines share the game's margin and total."""
    pa, pb = parse_prop(a), parse_prop(b)
    if not pa and not pb:
        return None if parse(a) and parse(b) else f"unmodelled_market:{str(a if not parse(a) else b).split('-', 1)[0]}"
    if pa and pb:
        return None if _prop_prop(pa, pb) is not None else f"prop_prop_unmeasured:{pa[0]}|{pa[1]}|{pb[1]}|{'mates' if pa[2] == pb[2] else 'opps'}"
    prop, line = (pa, parse(b)) if pa else (pb, parse(a))
    if line is None:
        return f"unmodelled_market:{str(b if pa else a).split('-', 1)[0]}"
    return None if _prop_line(prop, line) is not None else f"prop_line_unmeasured:{prop[0]}|{prop[1]}|{line[1]}"


def _prop_latents(sport: str, game: str, props: List[tuple], factors, n: int, seed: int) -> Dict[str, np.ndarray]:
    """One latent normal per player-stat ticker stem, with the measured correlations to each other and to the game's M and T."""
    sd_m, sd_t, r = GAME_SD[sport]
    zm, zt = factors
    keys = list(dict.fromkeys((p[3], p[1]) for p in props))
    first = {(p[3], p[1]): p for p in props}
    A = np.zeros((len(keys), 2))  # corr(prop, M), corr(prop, T)
    for i, k in enumerate(keys):
        _, stat, team, _ = first[k]
        sign = 1.0 if game.endswith(team) else -1.0
        beta, gamma = _OWN_TEAM_POINTS.get((sport, stat)), _OWN_MARGIN.get((sport, stat))
        if beta is not None:  # team points = (T + sign*M) / 2
            norm = (sd_m ** 2 + sd_t ** 2 + 2 * sign * r * sd_m * sd_t) ** 0.5
            A[i] = beta * np.array([sign * sd_m + r * sd_t, sd_t + sign * r * sd_m]) / norm
        elif gamma is not None:
            A[i] = gamma * sign * np.array([1.0, r])
    C = np.eye(len(keys))
    for i, a in enumerate(keys):
        for j, b in enumerate(keys):
            if i != j:
                C[i, j] = _prop_prop(first[a], first[b]) or 0.0
    S = np.array([[1.0, r], [r, 1.0]])
    coef = A @ np.linalg.inv(S)
    w, v = np.linalg.eigh(C - coef @ S @ coef.T)
    root = v * np.sqrt(np.clip(w, 0.0, None))
    noise = np.stack([_rng(f"prop|{game}|{k[0]}|{k[1]}", seed).standard_normal(n) for k in keys])
    z = coef @ np.stack([zm, zt]) + root @ noise
    z /= np.sqrt(np.maximum((coef @ S @ coef.T).diagonal() + (root ** 2).sum(axis=1), 1e-12))[:, None]
    return {k: z[i] for i, k in enumerate(keys)}


def win_matrix(bets: Sequence[dict], n: int = 20000, night_corr: float = NIGHT_CORR, same_game: bool = True, seed: int = 0) -> np.ndarray:
    """(n_bets, n) booleans. ``same_game=False`` = every bet its own coin (what sizing assumes today)."""
    night = (_rng("night|fav", seed).standard_normal(n), _rng("night|over", seed).standard_normal(n))
    fav = _favourites(bets)
    out = np.empty((len(bets), n), bool)
    games: Dict[str, List[int]] = {}
    for i, leg in enumerate(bets):
        key = game_key(leg.get("ticker")) if same_game else None
        if key is None:
            out[i] = _coin(i, leg, n, seed)
        else:
            games.setdefault(key, []).append(i)
    for key, idx in games.items():
        sport, game = key.split("|", 1)
        lines = [i for i in idx if parse(bets[i].get("ticker"))]
        factors = game_factors(sport, game, n, seed, night, night_corr, fav.get(game, 0)) if sport in GAME_SD else None
        for i in lines:
            out[i] = wins(bets[i], factors)
        admitted: List[tuple] = []  # (bet index, prop); a prop needs a measured link to EVERY leg already admitted in its game
        linked: List[int] = []
        for i in idx:
            if i in lines:
                continue
            p = parse_prop(bets[i].get("ticker"))
            if p and all(_prop_line(p, parse(bets[j]["ticker"])) is not None for j in lines) and all(
                    _prop_prop(p, q) is not None for _, q in admitted):
                admitted.append((i, p))
            else:
                linked.append(i)
        if admitted:
            z = _prop_latents(sport, game, [p for _, p in admitted], factors, n, seed)
            for i, p in admitted:
                px = min(max(float(bets[i].get("price_yes", 0.5)), 0.01), 0.99)
                over = z[(p[3], p[1])] > _N.inv_cdf(1.0 - px)
                out[i] = over if bets[i].get("side") == "yes" else ~over
        if linked:
            modelled = lines + [i for i, _ in admitted]
            noise = _rng(f"linked|{key}", seed).random(n)
            pnl = np.zeros(n)
            if modelled:
                pnl = np.asarray([float(bets[i].get("stake_usd", 1.0)) for i in modelled]) @ pnl_per_dollar([bets[i] for i in modelled], out[modelled])
            u = np.empty(n)
            u[np.lexsort((noise, pnl))] = (np.arange(n) + 0.5) / n  # 0 = the game's worst draw
            for i in linked:
                q = float(bets[i].get("price_yes", 0.5))
                q = q if bets[i].get("side") == "yes" else 1.0 - q
                out[i] = u >= 1.0 - q
    return out


def _coin(i: int, leg: dict, n: int, seed: int) -> np.ndarray:
    yes = _rng(f"coin|{i}|{leg.get('ticker')}", seed).random(n) < float(leg.get("price_yes", 0.5))
    return yes if leg.get("side") == "yes" else ~yes


def game_worst_usd(legs: Sequence[dict], n: int = 20000, seed: int = 0) -> float:
    """The mean loss, in dollars, of the worst 1% of draws of ONE game's open legs."""
    return max(0.0, report(legs, n=n, night_corr=0.0, seed=seed)["expected_shortfall_1pct_usd"])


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
            "n_unmodelled": sum(parse(b.get("ticker")) is None and parse_prop(b.get("ticker")) is None for b in bets), "night_corr": night_corr}


def enabled(value: Optional[str] = None) -> bool:
    return str(os.environ.get(SWITCH_ENV, "") if value is None else value).strip().lower() == "on"


if __name__ == "__main__":  # python -m ...slate_exposure bets.json  ([{ticker, side, price_yes, stake_usd}, ...])
    import json
    import sys

    with open(sys.argv[1]) as fh:
        print(json.dumps(report(json.load(fh)), indent=2))  # ledger-read-ok: one night's bets file, passed by hand
