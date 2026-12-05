#!/usr/bin/env python3
"""READ-ONLY (W147.2 / PROOF, GG-2057): how many logged candidate rows carry a post-filter-split arm instead of the map's own arm.

For every router_candidates.<name> block the map's arm is looked up in the frozen artifact by leaf_id. Per (sport, candidate):
rows, rows_new (carry map_arm, logged from W147.2 on), rows_legacy (no map_arm), legacy_arm_ne_artifact (UPPER BOUND on contaminated
legacy rows: the logged arm differs from the artifact's arm for that leaf; for nba_depth / nba_props part of that is the candidate's own
depth / prop override), new_map_arm_ne_artifact (must be 0 for the map-pure candidates), first_ts / last_ts. Bounded output.
Python 3.9-safe. Writes nothing.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
import candidate_arms_read as car  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees.candidate_arm import is_legacy  # noqa: E402

_ART: dict = {}


def artifact_arm(version, leaf_id):
    if version not in _ART:
        try:
            _ART[version] = json.load(open(lm.map_path(version)))["leaves"]  # ledger-read-ok: frozen map committed to git
        except Exception:  # noqa: BLE001
            _ART[version] = None
    leaves = _ART[version]
    rec = leaves.get(leaf_id) if isinstance(leaves, dict) else None
    return None if rec is None else ("NO_BET" if rec.get("thin") else rec.get("arm"))


def tally(it) -> dict:
    d: dict = defaultdict(lambda: {"rows": 0, "rows_new": 0, "rows_legacy": 0, "legacy_arm_ne_artifact": 0,
                                   "new_map_arm_ne_artifact": 0, "leaf_not_in_artifact": 0, "first_ts": None, "last_ts": None})
    for r in it:
        c = r.get("router_candidates")
        if not isinstance(c, dict):
            continue
        sp = str(r.get("sport") or "?").upper()
        for name, rec in c.items():
            if not isinstance(rec, dict) or not rec.get("leaf_id") or rec.get("arm") == "ERROR":
                continue
            x = d[(sp, name)]
            x["rows"] += 1
            ts = str(r.get("ts_utc"))
            x["first_ts"] = ts if x["first_ts"] is None or ts < x["first_ts"] else x["first_ts"]
            x["last_ts"] = ts if x["last_ts"] is None or ts > x["last_ts"] else x["last_ts"]
            a = artifact_arm(rec.get("map_version"), rec["leaf_id"])
            if a is None:
                x["leaf_not_in_artifact"] += 1
            if is_legacy(rec):
                x["rows_legacy"] += 1
                x["legacy_arm_ne_artifact"] += a is not None and rec.get("arm") != a
            else:
                x["rows_new"] += 1
                x["new_map_arm_ne_artifact"] += a is not None and rec.get("map_arm") != a
    return {f"{sp}|{n}": v for (sp, n), v in sorted(d.items())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24 * 60)
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    print(json.dumps({"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "window_hours": a.hours,
                      "candidates": tally(car.rows(now - timedelta(hours=a.hours)))}, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
