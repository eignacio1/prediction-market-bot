"""W180.1: a player's line as tonight's minutes x his shrunk rate per minute x the opponent, plus the measured share of a
missing star's numbers, with a width that grows when the minutes are less sure. Pure; the offline judge and the box call the
same functions. Minutes come from ``player_credit.tonight_minutes``. Logged only, behind PM_NBA_PROPS_V2 (default OFF).
See 12_EXPLORATORY/nba_180/SPEC.md."""
from __future__ import annotations

import math
import os
from typing import Iterable, Mapping, Optional, Sequence

from . import player_credit as PC
from . import shrunk_means as S

SWITCH = "PM_NBA_PROPS_V2"
VERSION = "props_v2-1"
STATS = ("points", "rebounds", "assists", "threes")
STAR_USG, STAR_MIN, USE_TRAIL, USE_MIN = 24.0, 24.0, 10, 5
SD_SCALE, SD_FLOOR = 1.25, 1.0        # mean absolute miss -> standard deviation
MU_FLOOR = 0.05


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def role_of(mins: float) -> str:
    return "starter" if mins >= 28 else "rotation" if mins >= 18 else "bench"


def usage(games: Sequence[tuple]) -> Optional[tuple]:
    """(usage rate, minutes per game) over a player's last ten games of (min, FGA+0.44FTA+TOV, team min, team's same)."""
    h = list(games)[-USE_TRAIL:]
    if len(h) < USE_MIN:
        return None
    mins, use = sum(g[0] for g in h), sum(g[1] for g in h)
    return 100 * use * (sum(g[2] for g in h) / 5) / max(mins * sum(g[3] for g in h), 1e-9), mins / len(h)


def is_star(u: Optional[tuple]) -> bool:
    return bool(u) and u[0] >= STAR_USG and u[1] >= STAR_MIN


def sd_minutes(coef: Sequence[float], season: float, last5: float, vacated: float, games: int) -> float:
    miss = coef[0] + coef[1] * abs(last5 - season) + coef[2] * vacated + coef[3] * (games < 10)
    return max(SD_SCALE * miss, SD_FLOOR)


def rate(minutes_played: float, total: float, stat: str, prev: Optional[Mapping[str, float]], league_rate: float) -> float:
    """Per minute: this team-season, shrunk to the player's previous season, which is itself blended to the league."""
    obs = total / minutes_played if minutes_played > 0 else 0.0
    return S.shrunk_rate(minutes_played, obs, S.K[stat], S.prior_rate(prev, stat, league_rate))


def star_increment(table: Mapping, stat: str, family: str, trail_min: float, trail: float, active_total: float,
                   missing: float) -> float:
    """W176.4's cell for one team-mate: drift + k x the team-mate's share of the active volume x the missing stars' volume."""
    if missing <= 0 or active_total <= 0:
        return 0.0
    st = table["stats"][stat]
    cell = st["cells"].get(f"{family}|{role_of(trail_min)}", st)
    return cell["drift"] + cell["k"] * (trail / active_total) * missing


def mean(rate_per_min: float, minutes: float, b_opp: float, x_opp: float, increment: float) -> float:
    return max(rate_per_min * minutes * math.exp(b_opp * x_opp) + increment, MU_FLOOR)


def size(r_stat: float, sd_min: float, minutes: float) -> float:
    """Negative-binomial size with the minutes' own spread added: 1+1/r' = (1+1/r)(1+(sd/min)^2)."""
    extra = (1 + 1 / r_stat) * (1 + (sd_min / max(minutes, 1.0)) ** 2) - 1
    return 1 / extra


def at_least(mu: float, r: float, n: int) -> float:
    """P(stat >= n) under a negative binomial with mean ``mu`` and size ``r``."""
    mu = max(mu, MU_FLOOR)
    p = r / (r + mu)
    term, cdf = p ** r, 0.0
    for k in range(int(n)):
        cdf += term
        term *= (k + r) / (k + 1) * (1 - p)
    return min(max(1 - cdf, 0.001), 0.999)


def missing_stars(team: Mapping[str, Mapping], used: Mapping[str, Optional[tuple]], recent: Iterable[str]) -> set:
    """Ruled out, usage and minutes at 176.4's bar, and played in one of the team's last five games."""
    recent = set(recent)
    return {n for n, r in team.items() if r["p"] == 0.0 and n in recent and is_star(used.get(n))}


def minutes_without_stars(team: Mapping[str, Mapping], stars: Iterable[str], roles: Optional[Mapping[str, str]] = None) -> dict:
    """{name: minutes if playing} with the stars' absence left to the share table, so it is counted once."""
    return {n: r["min_if"] for n, r in PC.without(team, stars, roles).items()}
