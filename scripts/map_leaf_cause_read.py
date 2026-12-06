#!/usr/bin/env python3
"""READ-ONLY (W149.3 / PROOF P1): WHY a logged candidate leaf id is not in the candidate's frozen map artifact. Counts only.

`map_arm_contamination_read` (W147.2) counted `leaf_not_in_artifact` (NBA router_v2 38,294 / 101,995 rows, nba_depth 56,801 / 101,995).
This splits every such row by cause, from the artifact's own key vocabulary (`sport|market_type|band|price_bin|move`, retro_route.leaf_key):

  own_table_leaf_id            the candidate is pot_of_gold: its leaf id is `series/tier/bucket` from the longshot table, no map holds it
  key_not_5_parts              the id does not parse as a leaf key (a key-format mismatch)
  sport_not_in_map             no leaf of this sport in the map
  player_prop_market_type      a NBA_PLAYER_* style market type: the game maps never hold props (nba_props_v2 does) - by design
  market_type_not_in_map       some other market type the map has no leaf for
  band_not_in_map              market type is in the map, this band is not (for that market type)
  bin_or_move_not_in_vocab     price-bin or move label the map never uses (a key-format mismatch)
  leaf_in_v2_not_in_this_map   a well-formed key the router-v2 map holds and this (older / pruned) map dropped (v1 keeps 365 of 900; checked
                               before the vocabulary causes, so v1's missing price bins 0-1 read as 'dropped', not as a format mismatch)
  combo_unseen_in_every_map    a well-formed key with every part in vocabulary that no map holds

Also splits the not-in-artifact rows by row kind (legacy = logged before W147.2, no map_arm) and by market type (top 12).
No score is computed: it imports no scoring function (score_test, due, cluster_bootstrap), writes no LOOKS.json, and its output carries
no mean / lo90 / p / CI keys (tests/test_w149_3_arm_contamination.py asserts it). Bounded output. Python 3.9-safe. Writes nothing.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, Optional

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
import candidate_arms_read as car  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees.candidate_arm import is_legacy  # noqa: E402

CAUSES = ("own_table_leaf_id", "key_not_5_parts", "sport_not_in_map", "player_prop_market_type", "market_type_not_in_map",
          "band_not_in_map", "bin_or_move_not_in_vocab", "leaf_in_v2_not_in_this_map", "combo_unseen_in_every_map")
TOP_MARKET_TYPES = 12
_LEAVES: dict = {}


def leaves_of(version: Optional[str]) -> Optional[dict]:
    """The frozen artifact's leaves for a logged map_version, or None when the version names no map (pot_of_gold)."""
    if version not in _LEAVES:
        try:
            _LEAVES[version] = json.load(open(lm.map_path(version)))["leaves"]  # ledger-read-ok: frozen map committed to git
        except Exception:  # noqa: BLE001
            _LEAVES[version] = None
    return _LEAVES[version]


class Vocab:
    """What a map's keys are made of, so a missing key can be told from a key written in a different format."""

    def __init__(self, leaves: dict):
        self.sports, self.mts, self.bands, self.bins, self.moves = set(), defaultdict(set), defaultdict(set), set(), set()
        for k in leaves:
            p = k.split("|")
            if len(p) != 5:
                continue
            self.sports.add(p[0])
            self.mts[p[0]].add(p[1])
            self.bands[(p[0], p[1])].add(p[2])
            self.bins.add(p[3])
            self.moves.add(p[4])


def classify(leaf_id: str, leaves: dict, vocab: Vocab, v2_leaves: Optional[dict]) -> str:
    """The cause a leaf id (known to be absent from `leaves`) is absent. Order matters: the first cause that applies."""
    p = str(leaf_id).split("|")
    if len(p) != 5:
        return "key_not_5_parts"
    sp, mt, band, b, mv = p
    if v2_leaves is not None and leaf_id in v2_leaves:  # an older / pruned map dropped a leaf router v2 holds: not a format problem
        return "leaf_in_v2_not_in_this_map"
    if sp not in vocab.sports:
        return "sport_not_in_map"
    if mt not in vocab.mts[sp]:
        return "player_prop_market_type" if "_PLAYER_" in mt else "market_type_not_in_map"
    if band not in vocab.bands[(sp, mt)]:
        return "band_not_in_map"
    if b not in vocab.bins or mv not in vocab.moves:
        return "bin_or_move_not_in_vocab"
    return "combo_unseen_in_every_map"


def tally(it: Iterable[dict]) -> Dict[str, dict]:
    v2 = leaves_of("v2")
    vocabs: dict = {}
    d: dict = defaultdict(lambda: {"rows": 0, "leaf_not_in_artifact": 0, "not_in_artifact_legacy": 0, "not_in_artifact_new": 0,
                                   "causes": Counter(), "by_market_type": Counter(), "map_versions": set()})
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
            ver = rec.get("map_version")
            x["map_versions"].add(str(ver))
            if name == "pot_of_gold":
                leaves = None
            else:
                leaves = leaves_of(ver)
            lid = str(rec["leaf_id"])
            if leaves is not None and lid in leaves:
                continue
            x["leaf_not_in_artifact"] += 1
            x["not_in_artifact_legacy" if is_legacy(rec) else "not_in_artifact_new"] += 1
            if leaves is None:
                cause = "own_table_leaf_id"
            else:
                if ver not in vocabs:
                    vocabs[ver] = Vocab(leaves)
                cause = classify(lid, leaves, vocabs[ver], v2)
            x["causes"][cause] += 1
            p = lid.split("|")
            x["by_market_type"][p[1] if len(p) == 5 else "(unparsed)"] += 1
    out = {}
    for (sp, n), x in sorted(d.items()):
        out[f"{sp}|{n}"] = {"rows": x["rows"], "leaf_not_in_artifact": x["leaf_not_in_artifact"],
                            "not_in_artifact_legacy": x["not_in_artifact_legacy"], "not_in_artifact_new": x["not_in_artifact_new"],
                            "causes": {k: x["causes"][k] for k in CAUSES if x["causes"][k]},
                            "by_market_type": dict(x["by_market_type"].most_common(TOP_MARKET_TYPES)),
                            "map_versions": sorted(x["map_versions"])}
    return out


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
