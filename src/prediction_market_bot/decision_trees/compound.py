"""W181.4 compound splits, NFL player props. OFF: nothing imports this; it moves no price and places no order.

Facts in, correction and reason out. The correction is what combinations of facts add to our NFL player price over the
same facts taken one at a time, in the price's own standard deviations (multiply by sd for yards or catches).
It passed its declared rule by a hair and showed nothing in the season before (RESULT_W181_4.md): do not wire it
without a fresh forward test. Facts are defined as in 12_EXPLORATORY/compound_181/build.py, all known before kickoff.
NBA has no model here: its shuffled-facts check failed.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

MODEL = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "compound_181" / "compound_nfl.json"


@lru_cache(maxsize=1)
def _model() -> dict:
    return json.loads(MODEL.read_text())  # ledger-read-ok: one fixed, committed model file, read once


def correction(stat: str, facts: dict) -> tuple[float, list[str]]:
    """(shift in price sds, the three paths that pushed hardest). A missing or NaN fact follows the tree's missing side."""
    m = _model()
    total, paths = float(m["base"][stat]), []
    for nodes in m["trees"][stat]:
        i, said = 0, []
        while "leaf" not in nodes[i]:
            n = nodes[i]
            v = facts.get(n["fact"])
            known = v is not None and not math.isnan(v)
            left = v <= n["at"] if known else n["missing_left"]
            said.append(f"{n['fact'][2:]} {'<=' if left else '>'} {n['at']:.3g}" if known else f"{n['fact'][2:]} unknown")
            i = n["left"] if left else n["right"]
        total += nodes[i]["leaf"]
        paths.append((abs(nodes[i]["leaf"]), " and ".join(said)))
    reasons: list[str] = []
    for _, p in sorted(paths, reverse=True):
        if p and p not in reasons:
            reasons.append(p)
    return total, reasons[:3]
