"""Same-game combo pricing from the NBA joint (W113.3 Part C, B-086): the bot's own fair value for 2-3 leg parlays.

W161.1: ``build_leg`` and ``price_combo`` are THIN SHIMS over ``board_draws.price`` (the one pricer): same import path, signature and
output as before (golden-pinned to 1e-9 in ``tests/test_w161_1_nba_pricer_shims.py``), no arithmetic of their own beyond the Frechet
bounds and excess this module always reported. ``GameDraws`` and ``LegSpec`` stay here (``board_draws.contract`` subclasses ``GameDraws``).

One ``GameDraws`` = one simulation (engine_v2 team scores + joint.py player stats, same draw index). A combo's joint is the
share of draws where every leg holds; the naive product is what a retail parlay prices (legs treated as independent);
``lift = joint / naive`` is the correlation that parlay ignores. Fair value only: no Kalshi NBA same-game combo market was
open at W110.4 / W113.3, so no market price or fee schedule is applied here (``quant/money.py`` / ``quant/costs.py`` do that).

When it applies: legs all from one game's draws. When it does not: a joint below ~5 hits in the draws is flagged unresolved
(``resolved``) and must not be used as a price; the joint is only as right as the dependence the draws carry (measured per
pair class in 12_EXPLORATORY/sgp_correlation/RESULT_W113_3.md).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np

from prediction_market_bot.quant import sgp as S

KINDS = ("ml", "spread", "total", "team_total", "player")


@dataclass(frozen=True)
class LegSpec:
    """kind: ml (side wins) | spread (side margin >= line, i.e. side -line / +line as margin >= line) | total (home+away >= line)
    | team_total (side points >= line) | player (stat of `player` >= line). side is 'home' or 'away'."""
    kind: str
    line: float = 0.0
    side: str = "home"
    player: str | None = None
    stat: str | None = None

    def key(self) -> str:
        if self.kind == "player":
            return f"{self.side}:{self.player}:{self.stat}>={self.line:g}"
        return f"{self.kind}:{self.side}>={self.line:g}"


@dataclass(frozen=True)
class GameDraws:
    home: np.ndarray
    away: np.ndarray
    players: Mapping[tuple, np.ndarray]     # (side, player, stat) -> (n,) draws

    @property
    def n(self) -> int:
        return len(self.home)


def _board_leg(s: LegSpec):
    """A ``LegSpec`` as the board's ``Leg`` (the same kinds, always the YES side)."""
    from prediction_market_bot.board_draws.legs import Leg
    if s.kind not in KINDS:
        raise ValueError(f"unknown leg kind {s.kind!r}")
    return Leg(ticker=s.key(), yes=True, kind=s.kind, side=s.side, line=s.line, stat=s.stat, player=s.player)


class _View:
    """The attributes ``board_draws.price`` reads, over a plain ``GameDraws`` (which has no ``periods`` / ``game_id``): no validation,
    no copy, so the shim accepts exactly what the pre-shim code accepted."""
    __slots__ = ("home", "away", "players", "periods", "game_id", "n")

    def __init__(self, g) -> None:
        self.home, self.away, self.players, self.n = g.home, g.away, g.players, g.n
        self.periods, self.game_id = getattr(g, "periods", None), getattr(g, "game_id", "")


def build_leg(g: GameDraws, s: LegSpec) -> np.ndarray:
    from prediction_market_bot.board_draws import price as PR
    leg = _board_leg(s)
    if s.kind == "player" and (s.side, s.player, s.stat) not in g.players:
        raise KeyError((s.side, s.player, s.stat))
    a, why = PR.leg_array(_View(g), leg)
    if a is None:                                    # unreachable once the kind and player checks above pass
        raise ValueError(f"leg {s.key()} not priceable from the draws: {why}")
    return a


def price_combo(g: GameDraws, specs: Sequence[LegSpec]) -> dict:
    """Joint, naive product, lift, MC se, resolved flag and Frechet bounds for 2-3 legs from one game's draws."""
    if not 2 <= len(specs) <= 3:
        raise ValueError("a combo is 2 or 3 legs")
    from prediction_market_bot.board_draws import price as PR
    arrays = [build_leg(g, s) for s in specs]        # raises exactly where the pre-shim code did (unknown kind, player not in the draws)
    r = PR.price_joint(_View(g), [_board_leg(s) for s in specs])
    pj, pi = r["p_priced_subset"], r["p_naive"]
    lo, hi = S.frechet_bounds(*arrays)
    return dict(legs=[s.key() for s in specs], p_marginals=r["p_marginals"], p_joint=pj, p_naive=pi,
                lift=(r["lift"] if r["lift"] is not None else float("nan")), excess=pj - pi, mc_se=r["mc_se"],
                resolved=r["resolved"], frechet_lo=lo, frechet_hi=hi, n_draws=g.n)
