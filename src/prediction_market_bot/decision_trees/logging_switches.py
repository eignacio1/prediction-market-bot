"""W142.2 (GG-2047) / W143.4: load ONLY the leaf-logging switches (the three split flags + ``PM_NBA_BOX_SOURCE``) from ``deploy/demo_fill.env`` into a
process that does not source that file.

Every other routing writer's cron line runs ``export $(grep -sv '^#' deploy/demo_fill.env | xargs)``, which exports the whole file. The
EXP-047 props shadow (``scripts/run_nba_engine_props_shadow.py``) has no order path (``on_row=None``) and must not receive ``ARM_ORDERS`` /
``ARM_BOOK_CAPS`` / ``ARM_PLACEMENT_POLICY`` or any other key the file carries, so it calls ``load_logging_switches()`` instead of the export.
``PM_NBA_BOX_SOURCE`` (W143.4) is the box-score source for the two jobs that read NBA box scores (the props refresh and
``nba_player_box_backfill.py``; neither cron sources the env file); it is a data-source switch, not an order key.
Only uncommented ``KEY=value`` lines for the listed keys count (commented = OFF, the file's own convention). A value already in the
environment wins (an explicit ``PM_PAM_SPLITS=off`` on a command line is respected). Never raises: a missing or unreadable file = nothing set.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import MutableMapping, Optional

SPLIT_KEYS = ("PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS")
BOX_SOURCE_KEY = "PM_NBA_BOX_SOURCE"
WAVE144_KEYS = ("PM_NFL_COVERAGE_SPLITS", "PM_SLATE_COVERAGE", "PM_MULTIGAME_COMBO")   # SW-10: pre-committed for W144.1 / .2 / .4
WAVE145_KEYS = ("PM_NFL_PAM_WR_SPLITS", "PM_NHL_INPLAY_FLOW")   # SW-10: pre-committed for W145.3 / .4
WAVE146_KEYS = ("PM_LEAF_MAP_NEXT", "PM_NBA_SETTLE_KALSHI_FALLBACK")   # SW-10: pre-committed for W146.2 (the next map, logged beside v1)
WAVE148_KEYS = ("PM_NFL_V3_SPLITS",)   # W148.3: NFL v3 weather / matchup inputs + priced shift as logged-only router-row leaves (OFF until the window turns it on)
# W176.4: the player-prop context column (props_context_data). Logged only.
WAVE176_KEYS = ("PM_PROPS_CONTEXT",)
# W179.2: tonight's expected minutes on NBA prop rows (nba_engine/prop_minutes). Logged only.
WAVE179_KEYS = ("PM_PROPS_TONIGHT",)
# W177.6: shot matchup on the logged C2 player means (the demo-order stream is EXP-047 and never reads it).
WAVE177_KEYS = ("PM_NBA_SHOT_MATCHUP",)
# W178.3 (GG-2181): the props roster drops moved and long-absent players. Changes EXP-047 probabilities, so turning it on is a dated call.
WAVE178_KEYS = ("PM_NBA_ROSTER_MOVED",)
# W180.1: the v2 prop price (nba_engine/props_v2) logged beside the old ones. Logged only.
WAVE180_KEYS = ("PM_NBA_PROPS_V2",)
# W181.1: a price before the injury report. Default OFF; no order.
WAVE181_KEYS = ("PM_NBA_NO_REPORT_PRICE",)
# W174.6: DEAD names. No code reads them; turning one on does nothing. Kept so nothing is deleted. A build that wires one removes it from here.
DEAD_KEYS = ("PM_SLATE_COVERAGE", "PM_LEAF_MAP_NEXT")
# W185.1: the resting-order record (EXP-NBAREST-001) and the board rows' `resting` answer. No order path.
WAVE185_KEYS = ("PM_RESTING_ARM",)
LOGGING_KEYS = SPLIT_KEYS + (BOX_SOURCE_KEY,) + WAVE144_KEYS + WAVE145_KEYS + WAVE146_KEYS + WAVE148_KEYS + WAVE176_KEYS + WAVE177_KEYS + WAVE178_KEYS + WAVE179_KEYS + WAVE180_KEYS + WAVE181_KEYS + WAVE185_KEYS
DEFAULT_PATH = Path(__file__).resolve().parents[3] / "deploy" / "demo_fill.env"
_LINE = re.compile(r"^([A-Z0-9_]+)=(\S+)\s*$")


def load_logging_switches(path: Optional[Path] = None, environ: Optional[MutableMapping] = None) -> dict:
    """Set the logging keys found live in the file and not already in ``environ``; return what was set ({key: value})."""
    env = os.environ if environ is None else environ
    set_: dict = {}
    try:
        text = Path(path or DEFAULT_PATH).read_text()  # ledger-read-ok: deploy/demo_fill.env, a ~40-line config file, not a ledger
    except OSError:
        return set_
    for ln in text.splitlines():
        m = _LINE.match(ln.strip()) if not ln.lstrip().startswith("#") else None
        if m and m.group(1) in LOGGING_KEYS and m.group(1) not in env:
            env[m.group(1)] = m.group(2)
            set_[m.group(1)] = m.group(2)
    return set_
