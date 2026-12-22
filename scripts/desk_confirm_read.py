#!/usr/bin/env python3
"""W169.2 box keys `desk_confirm_read` / `desk_confirm_gate1_read`. READ-ONLY: stdout only.

Default: the forward scorer of 12_EXPLORATORY/desk_confirm/PREREG_*.md (games accrued; a statistic only at a reached look).
--gate1: false-discovery control (BH q=0.10) over EVERY cell of the unsealed backfill net read; frozen populations are never summarised.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for p in ("src", "scripts", "12_EXPLORATORY/exec_backfill", "12_EXPLORATORY/desk_confirm"):
    sys.path.insert(0, str(REPO / p))

import net_read as nr  # noqa: E402
import scorer  # noqa: E402

SHADOW = REPO / "exp_output" / "PREGAME_SHADOW"
NHL = REPO / "data" / "shadow" / "nhl"
TAPE = REPO / "exp_output" / "TRADE_PRINTS"
Q = 0.10


def load_rows(shadow: Path, sport: str) -> list:
    """Settled rows of one sport, outcomes dropped on read."""
    from prediction_market_bot import io_jsonl
    settled = shadow / "settled"
    pat = sport + "_*.jsonl"
    files = {str(p) for p in io_jsonl.ledger_files(settled, pat)} | {str(p) for p in io_jsonl.jsonl_files(settled, pat)}
    return [{k: r[k] for k in scorer.KEEP if k in r} for f in sorted(files) for r in io_jsonl.iter_ledger_rows(f)]


def forward(shadow: Path) -> dict:
    from prediction_market_bot.decision_trees import shadow_route as sr
    recs: list = []
    for sport in ("NFL", "NBA", "MLB"):
        sr._SEEN.clear()
        recs.extend(scorer.pairs(load_rows(shadow, sport), nr.decide))
    return {"forward_start": scorer.FORWARD_START.strftime("%Y-%m-%dT%H:%M:%SZ"), "tests": scorer.report(recs)}


def p_two_sided(net: float, lo: float, hi: float) -> float:
    """Normal approximation from a 95% interval."""
    se = (hi - lo) / 3.92
    if se <= 0:
        return 0.0 if net else 1.0
    return math.erfc(abs(net) / se / math.sqrt(2.0))


def gate1_table(result: dict) -> dict:
    """BH within each grouping and over all cells together; only a positive net can pass."""
    from prediction_market_bot.quant.inference import benjamini_hochberg
    cells = []
    for group in ("by_arm", "by_family_arm", "by_leaf_arm"):
        for key, cell in result[group].items():
            for col in ("taker", "taker_plus_sure_rest"):
                c = cell[col]
                if c.get("lo") is not None:
                    cells.append({"group": group, "col": col, "cell": key, "net": c["net"], "games": c["games"], "p": p_two_sided(c["net"], c["lo"], c["hi"])})
    out = {"tested": {}, "survivors": [], "best": []}
    for col in ("taker", "taker_plus_sure_rest"):
        for group in ("by_arm", "by_family_arm", "by_leaf_arm", "all"):
            part = [c for c in cells if c["col"] == col and group in ("all", c["group"])]
            keep = benjamini_hochberg([c["p"] for c in part], Q) if part else []
            out["tested"]["%s|%s" % (group, col)] = len(part)
            out["survivors"] += [dict(c, round=group) for c, k in zip(part, keep) if k and c["net"] > 0]
        best = sorted((c for c in cells if c["col"] == col and c["net"] > 0), key=lambda c: c["p"])[:8]
        out["best"] += [dict(c, p=round(c["p"], 4)) for c in best]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gate1", action="store_true")
    ap.add_argument("--shadow-dir", type=Path, default=SHADOW)
    ap.add_argument("--nhl-dir", type=Path, default=NHL)
    ap.add_argument("--tape", type=Path, default=TAPE)
    a = ap.parse_args(argv)
    os.environ["PM_SHADOW_DIR"] = tempfile.mkdtemp(prefix="desk_noledger_")   # the replay's own memory serves the previous mid
    if a.gate1:
        out = gate1_table(nr.run(a.shadow_dir, a.nhl_dir, a.tape, None))   # write_sealed=None: sealed records are never summarised
    else:
        out = forward(a.shadow_dir)
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
