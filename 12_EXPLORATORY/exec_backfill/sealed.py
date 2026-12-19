"""W164.5 (operator addendum 12-18 15:01 PT): the frozen tests' OWN populations, held back from the backfilled net.

Rule: a decision whose (arm, family / leaf, game start) falls inside a frozen or collecting test's own scored population is computed BLIND: its net goes
only to a file under exp_output/sealed/ on the box (mode 0600, gitignored), never to stdout, never to git; the key prints the file's sha256 and nothing
else about it (no count, no sign). The window opens each one at its test's scheduled look. Everything outside the list is reported.

The list is BUILT FROM HYPOTHESIS_DOCTRINE and each row was checked against the code / PREREG that fixes its start (the queue's list was not trusted):

| test | population (arm x family / leaf) | forward start | verified in | in THIS read? |
| H-POOLED-1 | MODEL_FADE x NFL_SPREAD / NBA_SPREAD / NHL_PUCK_LINE, game start >= F | 2026-12-14T00:00Z | scripts/pooled_1_look.py F; PREREG_POOLED_1.md (F guard met: frozen 12-09) | yes: rule A |
| LEAF-MAP-FWD | the v1 map's routed leaves, every arm it assigns, on shadow rows with start >= freeze | 2026-11-12T00:25Z (NOT 11-06 as the queue said) | quant/leaf_map_forward.py FREEZE; LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md ("rows logged earlier are fit or held-out data, never forward") | yes: rule B. The replay IS v1's router, so every routed decision from the freeze is one of its (leaf, arm) pairs |
| LEAF-KEY-FAV-FWD | per-leaf arms keyed by favourite price | 2026-12-05T16:42:15Z | quant/leaf_key_fav.py FORWARD_FREEZE | inside rule B by construction (later start, same rows); not a separate rule |
| H-EXEC-4 | demo FILLS of post-epoch arm orders with a fill at or after 2026-11-20T20:00Z | 2026-11-20T20:00Z | decision_trees/evidence/profit_bands.py FILL_CUT_UTC | NO: this read has no demo fills (shadow rows only; calibrate_read reads fills with no outcome) |
| LEAF-MAP-V2-FWD, H-ROUTER-2 (router v2) | v2 / pooled arms per leaf | 2026-12-04 deploy / weekly looks | HYPOTHESIS_DOCTRINE II.2; leaf_map_v2/PREREG.md | NO: this read replays v1's router; no v2 arm is computed |
| H-DEPTH-*, EXP-W119.3, H-EXEC-5 | filter / depth splits; placement variants | from their commits | HYPOTHESIS_DOCTRINE II.3 / II.4 | NO as separate rules: the replay carries no filter or depth input, and its v1 arms are already sealed by rule B from 11-12 |
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional, Tuple

LEAF_MAP_FWD_FREEZE = datetime(2026, 11, 12, 0, 25, 0, tzinfo=timezone.utc)
POOLED_1_F = datetime(2026, 12, 14, 0, 0, 0, tzinfo=timezone.utc)
POOLED_1_FAMILIES = ("NFL_SPREAD", "NBA_SPREAD", "NHL_PUCK_LINE")

# (name, arm or None for any, market types or None for any, start)
SEALS: List[Tuple[str, Optional[str], Optional[tuple], datetime]] = [
    ("H-POOLED-1", "MODEL_FADE", POOLED_1_FAMILIES, POOLED_1_F),
    ("LEAF-MAP-FWD", None, None, LEAF_MAP_FWD_FREEZE),
]


def seal_of(arm: str, market_type: str, game_start: datetime) -> Optional[str]:
    """The first test whose own population this decision belongs to, or None. ``game_start`` is the row's start_time_utc (tz-aware)."""
    for name, a, mts, start in SEALS:
        if (a is None or a == arm) and (mts is None or market_type in mts) and game_start >= start:
            return name
    return None
