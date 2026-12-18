"""W162.4: the golden over the FROZEN leaf maps for route() and route_dual().record(). One Situation per leaf id in each map, three model prices.

``build()`` returns plain JSON: per row [leaf, model_p, tree, side, sha256 of the full route_record + DualRoute.record() JSON]. tests/golden_w162_4/route_golden.json was generated from the code BEFORE the engine_delta change (main at
2e7660e); the test regenerates it and compares byte for byte, so any change to route() or record() with the split config empty fails.
Run (only to regenerate, which a PR must justify): python3 tests/w162_4_golden_fixture.py > tests/golden_w162_4/route_golden.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.decision_trees import leaf_map as lm, router as rt  # noqa: E402

MAPS = ("v1", "challenger_w141")
BIN_MID = {0: 0.25, 1: 0.42, 2: 0.58, 3: 0.72, 4: 0.88}
MOVE = {"up": 0.03, "down": -0.03, "flat": 0.0, "na": None}


def situations(doc: dict):
    for lid in sorted(doc["leaves"]):
        sport, mt, band, b, mv = lid.split("|")
        mid = BIN_MID[int(b)]
        prev = None if MOVE[mv] is None else round(mid - MOVE[mv], 4)
        for dp in (None, 0.08, -0.08):
            p = None if dp is None else round(min(0.97, max(0.03, mid + dp)), 4)
            yield lid, rt.Situation(sport=sport, family="KX" + mt, ticker="KX%s-26DEC18AAABBB-X" % mt, event="KX%s-26DEC18AAABBB" % mt, tier="T2",
                                    yes_bid=round(mid - 0.01, 4), yes_ask=round(mid + 0.01, 4), model_p=p, market_type=mt, band=band, prev_mid=prev)


def build() -> dict:
    out = {}
    for ver in MAPS:
        m = lm.LeafMap.load(lm.map_path(ver))
        ev = rt.Evidence(leaf_map=m)
        rows = []
        for lid, s in situations(m.doc):
            r = rt.route(s, ev)
            rec = {"route": rt.route_record(r), "dual": rt.route_dual(s, ev, 0.5 if s.model_p is None else round(1 - s.model_p, 4)).record()}
            sha = hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()[:20]
            rows.append([lid, s.model_p, rec["route"]["tree"], rec["route"]["side"], sha])
        out[ver] = rows
    return out


if __name__ == "__main__":
    json.dump(build(), sys.stdout, sort_keys=True, separators=(',', ':'))
