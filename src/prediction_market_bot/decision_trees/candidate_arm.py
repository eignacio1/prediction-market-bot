"""W147.2 (GG-2057): which arm a candidate's logged block means.

`router_candidates.<name>.arm` is the arm AFTER the live filter_splits.json override (legacy rows, and still logged for them).
Since W147.2 the block also carries `map_arm`: the candidate's own arm (the map's arm; nba_depth / nba_props keep their own
depth / prop override, the live filter split is stripped). A reader that scores or counts a candidate reads `own_arm`.
Old rows have no `map_arm`; there the post-override arm is all that was logged (`is_legacy`), and a scorer that can recover
the map's arm another way (the frozen artifact by leaf id) does that instead.
Pure and import-light so scripts, readers and the weekly look can share it. Logging only; no order path reads it.
"""
from __future__ import annotations

from typing import Optional


def is_legacy(rec: Optional[dict]) -> bool:
    """True for a row logged before W147.2: no map_arm key, so `arm` may be a live filter-split override."""
    return not isinstance(rec, dict) or "map_arm" not in rec


def own_arm(rec: Optional[dict]) -> Optional[str]:
    """The candidate's own arm: map_arm when logged (even if None-valued rows exist, an ERROR block keeps arm ERROR), else arm."""
    if not isinstance(rec, dict):
        return None
    if rec.get("arm") == "ERROR":
        return "ERROR"
    return rec.get("map_arm") if "map_arm" in rec else rec.get("arm")


def split_overrode(rec: Optional[dict]) -> Optional[bool]:
    """True / False when logged (new rows); None on a legacy row (unknown)."""
    if is_legacy(rec):
        return None
    return bool(rec.get("filter_split_overrode"))
