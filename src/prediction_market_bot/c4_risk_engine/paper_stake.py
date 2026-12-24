"""W177.4: the PAPER stake, sized by strength of evidence. Pure: no I/O, no order, no Kelly band, no real-money limit.

Rule and derivations: ``12_EXPLORATORY/paper_stake/SPEC.md``. A row carries the size BEFORE the game and night limits (it is sized on an
empty book); ``apply_limits`` cuts a whole night in one pass. ``PM_PAPER_STAKE`` (default OFF) is read by ``decision_trees.row_sizing``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from prediction_market_bot.c4_risk_engine import slate_exposure as sx

SWITCH_ENV = "PM_PAPER_STAKE"
BANKROLL_USD = 1000.0  # a paper unit, not a claim about any balance
FLOOR_USD = 1.0        # the flat demo stake
PRIOR_SD = 0.02        # prior sd of a leaf's true net per contract
MIN_GAMES = 10         # unseen games before a positive mean counts
Z90 = 1.6449


def _ruin_fraction(p_half: float) -> float:
    """Kelly fraction at which the chance of ever losing half is about ``p_half`` (0.5 ** (2/f - 1))."""
    return 2.0 / (1.0 + math.log(p_half) / math.log(0.5))


NONE, MEASURING, UNSEEN, JUDGED = "none", "measuring", "unseen", "judged"
FRACTION = {UNSEEN: _ruin_fraction(0.01), JUDGED: _ruin_fraction(0.10)}

LARGE_MULTIPLE = 5          # floors: at or above this a ticket is "larger"
LARGE_MIN_REASONS = 2       # draft, not fitted
CLIP_UNQUALIFIED_USD = 4.0  # where a larger ticket that does not qualify lands

GAME_LIMIT_USD = 5.00    # worst-1% loss of one game (W176.6)
NIGHT_LIMIT_USD = 100.0  # worst-1% loss of one night: $500 / five worst-1% nights a season


@dataclass(frozen=True)
class Record:
    """What is known about a leaf's arm from games it was not chosen on."""

    mean: float            # net per contract, dollars
    games: int
    se: float              # standard error of ``mean``, game clustered
    judged: bool = False   # passed a forward look


@dataclass(frozen=True)
class Paper:
    usd: float
    step: str
    why: str


def step_of(routed: bool, record: Optional[Record]) -> str:
    if not routed:
        return NONE
    if record is None or record.games < MIN_GAMES or record.mean <= 0:
        return MEASURING
    return JUDGED if record.judged else UNSEEN


def shrunk(record: Record, cost: float) -> Tuple[float, float]:
    """(posterior mean, posterior sd) of the leaf's net. The standard error is floored by the price: a win-heavy leaf has no spread."""
    se = max(record.se, math.sqrt(cost * (1.0 - cost) / record.games))
    t2, s2 = PRIOR_SD ** 2, se ** 2
    return record.mean * t2 / (t2 + s2), math.sqrt(t2 * s2 / (t2 + s2))


def agreeing(reasons: Optional[Sequence[dict]], side: Optional[str]) -> bool:
    """True when the row's ``reasons`` qualify a larger ticket. Missing means unknown, which does not."""
    sides = [str(r.get("side")).lower() for r in reasons or [] if isinstance(r, dict)]
    against = {"yes": "no", "no": "yes"}.get(side or "")
    return bool(against) and sides.count(side) >= LARGE_MIN_REASONS and against not in sides


def size(routed: bool, record: Optional[Record], cost: Optional[float], side: Optional[str] = None,
         reasons: Optional[Sequence[dict]] = None) -> Paper:
    """The row's paper stake before the game and night limits. ``cost`` = price paid per contract including the fee."""
    step = step_of(routed, record)
    if step == NONE:
        return Paper(0.0, step, "no routed arm: no stake")
    if cost is None or not 0.0 < cost < 1.0:
        return Paper(0.0, step, "no usable price: no stake")
    if step == MEASURING:
        return Paper(FLOOR_USD, step, "measuring: floor stake (no positive result on unseen games)")
    m, s = shrunk(record, cost)
    u = m * m / (m * m + s * s)
    raw = FRACTION[step] * u * m / (1.0 - cost) * BANKROLL_USD
    usd = max(FLOOR_USD, raw)
    why = (f"{step}: net {record.mean * 100:+.1f}c on {record.games} games, shrunk {m * 100:+.2f}c sd {s * 100:.2f}c, "
           f"cost {cost:.3f}, fraction {FRACTION[step]:.2f}x{u:.2f}")
    if raw < FLOOR_USD:
        why += ", raised to the floor"
    if usd >= LARGE_MULTIPLE * FLOOR_USD and not (step == JUDGED and agreeing(reasons, side)):
        usd = CLIP_UNQUALIFIED_USD
        why += ", larger ticket not qualified: clipped"
    return Paper(round(usd, 2), step, why)


def _game_worst(bets: Sequence[dict]) -> float:
    return sx.game_worst_usd(bets)


def _night_worst(bets: Sequence[dict]) -> float:
    return sx.report(bets)["expected_shortfall_1pct_usd"]


def apply_limits(bets: Sequence[dict], game_of: Callable[[dict], str] = lambda b: sx.game_key(b.get("ticker")),
                 game_worst: Callable[[Sequence[dict]], float] = _game_worst,
                 night_worst: Callable[[Sequence[dict]], float] = _night_worst,
                 game_limit: float = GAME_LIMIT_USD, night_limit: float = NIGHT_LIMIT_USD) -> List[dict]:
    """One night. ``bets`` need ticker, side, price_yes, stake_usd (the before-limits size). Returns copies with ``stake_usd`` cut and
    ``limits`` naming what cut it. The worst-1% loss is linear in the stakes, so one scale per game and one for the night suffice."""
    out = [dict(b, limits=[]) for b in bets]
    games: Dict[str, List[dict]] = {}
    for i, b in enumerate(out):
        if b["stake_usd"] > 0:
            games.setdefault(game_of(b) or f"?{i}", []).append(b)
    for legs in games.values():
        worst = game_worst(legs)
        if worst > game_limit:
            for b in legs:
                b["stake_usd"] *= game_limit / worst
                b["limits"].append("game")
    live = [b for legs in games.values() for b in legs]
    worst = night_worst(live) if live else 0.0
    if worst > night_limit:
        for b in live:
            b["stake_usd"] *= night_limit / worst
            b["limits"].append("night")
    return out
