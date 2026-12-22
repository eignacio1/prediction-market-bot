"""Population rules for W170.1: which series is which family, which dates are in, which are sealed."""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "exec_backfill"))
from sealed import POOLED_1_F  # noqa: E402

FIRST_DAY = {s: datetime(2026, 11, 6, tzinfo=timezone.utc) for s in ("NFL", "NBA", "NHL")}
FIRST_DAY["MLB"] = datetime(2026, 9, 29, tzinfo=timezone.utc)  # 2026 postseason, its own cell
_GAME_KINDS = ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL")


def classify_series(series: str) -> tuple:
    """(sport, family kind). Game lines keep their kind (MLB first-N-innings kept apart); everything else is PROP."""
    m = re.match(r"KX(NFL|NBA|NHL|MLB)(.+)$", series)
    sport, rest = m.group(1), m.group(2)
    if sport == "MLB":
        if rest.startswith("F") and rest[1:2].isdigit():
            return sport, "PERIOD"
        return sport, rest if rest in _GAME_KINDS else "PROP"
    if re.fullmatch(r"(?:[1-4][HQP]|2H)?SPREAD", rest):
        return sport, "SPREAD"
    return sport, rest if rest in _GAME_KINDS else "PROP"


def sealed(series: str, start: datetime) -> bool:
    """H-POOLED-1 (NFL/NBA spreads, NHL puck line, games from 12-14): every side of these, not only MODEL_FADE."""
    sport, kind = classify_series(series)
    return sport != "MLB" and kind == "SPREAD" and start >= POOLED_1_F
