"""W181.1: starters' minutes from February (judged, adds nothing: it is research code, no switch, not in the live tree). Teams rest, shut down and stop trying; a starter's
expected minutes are multiplied by a factor for (period, team standing before the date, back-to-back), learned from earlier seasons
and shrunk hard toward 1. Before February, and for everyone under the starter line, the factor is exactly 1."""
from __future__ import annotations

from typing import Iterable, Mapping, Optional

MIN_SEASON_MPG = 24.0
PRIOR_GAMES = 200.0            # player-games of "no change" mixed into every cell
LOW, HIGH = 0.35, 0.60         # team win share before the game's date


def cell(day: str, win_share: float, b2b: bool) -> Optional[str]:
    """The cell for a game on ``day`` (ISO), None from May to January."""
    month = int(day[5:7])
    period = "feb-mar" if month in (2, 3) else "april" if month == 4 else None
    if period is None:
        return None
    standing = "low" if win_share < LOW else "high" if win_share > HIGH else "middle"
    return f"{period}|{standing}|{'b2b' if b2b else 'rested'}"


def fit(rows: Iterable[tuple]) -> dict:
    """{cell: factor} from (cell or None, expected minutes, minutes played) of starters not listed Out. A cell's ratio is played /
    expected, divided by the same ratio before February so only the late-season change is kept."""
    sums: dict = {}
    for c, expected, played in rows:
        s = sums.setdefault(c, [0.0, 0.0, 0])
        s[0] += expected
        s[1] += played
        s[2] += 1
    base = sums.pop(None)
    level = base[1] / base[0]
    return {c: (n * (p / e / level) + PRIOR_GAMES) / (n + PRIOR_GAMES) for c, (e, p, n) in sums.items()}


def factor(table: Mapping[str, float], day: str, win_share: float, b2b: bool, season_mpg: float) -> float:
    if season_mpg < MIN_SEASON_MPG:
        return 1.0
    return float(table.get(cell(day, win_share, b2b), 1.0))
