"""W147.2 (GG-2057): which arm a candidate's logged block means.

`router_candidates.<name>.arm` is the arm AFTER the live filter_splits.json override (legacy rows, and still logged for them).
Since W147.2 the block also carries `map_arm`: the candidate's own arm (the map's arm; nba_depth / nba_props keep their own
depth / prop override, the live filter split is stripped). A reader that scores or counts a candidate reads `own_arm`.
Old rows have no `map_arm`; there the post-override arm is all that was logged (`is_legacy`), and a scorer that can recover
the map's arm another way (the frozen artifact by leaf id) does that instead.
Pure and import-light so scripts, readers and the weekly look can share it. Logging only; no order path reads it.
"""
from __future__ import annotations

from typing import Optional, Tuple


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


# W149.3: candidates whose depth / prop override IS their own arm (shadow_route._OWN_OVERRIDE, pinned equal by a test). On a legacy row
# the override was not logged apart from the live filter split, so the row's own arm is unknown there.
OWN_OVERRIDE = ("nba_depth", "nba_props")
_ART: dict = {}


def artifact_arm(version: Optional[str], leaf_id: Optional[str]) -> Optional[str]:
    """The frozen map's arm for a leaf id (NO_BET when thin), or None when the version names no map or the leaf is not in it."""
    if not leaf_id:
        return None
    if version not in _ART:
        try:
            import json
            from prediction_market_bot.decision_trees import leaf_map as lm
            _ART[version] = json.load(open(lm.map_path(version)))["leaves"]  # ledger-read-ok: frozen map committed to git
        except Exception:  # noqa: BLE001
            _ART[version] = None
    leaves = _ART[version]
    rec = leaves.get(leaf_id) if isinstance(leaves, dict) else None
    return None if rec is None else ("NO_BET" if rec.get("thin") else rec.get("arm"))


def reader_arm(name: str, rec: Optional[dict]) -> Tuple[Optional[str], str]:
    """(arm, status) for a DESCRIPTIVE reader (never a scorer; the frozen scorers read the artifact by leaf id themselves).

    own            a row logged since W147.2: its map_arm
    error          the candidate errored: arm ERROR
    recovered      a legacy row of a map-pure candidate: the frozen artifact's arm for its leaf id (what the frozen scorer does)
    excluded_own_override_unknown   a legacy nba_depth / nba_props row: its own override was not logged apart, so the arm is
                                    unknown; it is excluded and counted, NEVER rescored from the router_v2 artifact
    excluded_leaf_not_in_artifact   a legacy row whose leaf id the artifact does not hold (and so cannot recover)
    excluded_no_block               not a candidate block
    """
    if not isinstance(rec, dict):
        return None, "excluded_no_block"
    if rec.get("arm") == "ERROR":
        return "ERROR", "error"
    if not is_legacy(rec):
        return own_arm(rec), "own"
    if name in OWN_OVERRIDE:
        return None, "excluded_own_override_unknown"
    a = artifact_arm(rec.get("map_version"), rec.get("leaf_id"))
    return (a, "recovered") if a is not None else (None, "excluded_leaf_not_in_artifact")
