#!/usr/bin/env python3
"""W145.1 (B-179, EXP-PROFITBANDS-001): banded, regression-backed profit acceptance, read on the box. READ-ONLY apart from its own result file.

Reads the settled shadow rows whose game started before 2026-11-12T00:25Z (v1's corpus; forward rows are dropped as they are read), fits
router v2's pooled model on the earliest 70% of games, and reports each leaf's held-out evidence in the loose / middle / strict bands
(decision_trees/evidence/profit_bands.py, pre-registered in 12_EXPLORATORY/profit_bands/PREREG.md). The realised basis comes only from
the latest H-EXEC-4 look output; size and placement are fitted on PRE-CUT arm-order fills (demo GETs, paged once, joined by order_id).

Per-leaf results go to exp_output/PROFIT_BANDS/result.json (its own file). stdout carries the band counts, the power note and the
mechanics / calibration summary only, bounded for the box-task bridge. No order, arm, switch or ledger is touched.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))

SHADOW = REPO / "exp_output" / "PREGAME_SHADOW"
NHL = REPO / "data" / "shadow" / "nhl"
OUT = REPO / "exp_output" / "PROFIT_BANDS" / "result.json"
LOOKS = REPO / "12_EXPLORATORY" / "edge_location" / "exec_fills"
FORWARD_LOOKS = REPO / "12_EXPLORATORY" / "retro_route" / "LEAF_MAP_FORWARD_LOOKS.json"   # W146.1: leaves that earned their arm are strict
ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
FROZEN_MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"


def latest_look(folder: Path):
    """The newest scheduled look output (look_N_result.json). Nothing else is read for the realised basis."""
    paths = sorted(glob.glob(str(folder / "look_*_result.json")), key=lambda p: int(Path(p).stem.split("_")[1]) if Path(p).stem.split("_")[1].isdigit() else -1)
    if not paths:
        return None
    with open(paths[-1], "r", encoding="utf-8") as fh:
        j = json.load(fh)  # ledger-read-ok: one look_N_result.json, a few KB
    j["_file"] = os.path.basename(paths[-1])
    return j


def fills_block(orders_log: Path, now: datetime):
    """Size / placement on pre-cut fills (DESCRIPTIVE). Returns (block, note). Any failure is a stated note, never a guess."""
    from prediction_market_bot.c5_execution.placement import fill_join as fj
    from prediction_market_bot.decision_trees.evidence import profit_bands as pb
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        return None, "fills skipped: " + str(why)
    try:
        orders, _ = fj.load_placed(orders_log)
        res = fj.run(orders, client._get, now)
        h = res["horizon"]
        if not (h["fills_complete"] and h["settlements_complete"]):
            return None, "fills skipped: pull incomplete (%s)" % (h.get("fills_error") or "settlements")
        return pb.fill_mechanics(res["records"], pb.spread_by_order(orders_log)), "ok"
    except Exception as e:  # noqa: BLE001 - the bands must still print
        return None, "fills skipped: " + type(e).__name__


def run(shadow: Path, nhl: Path, out: Path, look_dir: Path, orders_log: Path, no_fills: bool, now: datetime = None,
        forward_looks: Path = FORWARD_LOOKS) -> dict:
    from prediction_market_bot.decision_trees.evidence import profit_bands as pb
    now = now or datetime.now(timezone.utc)
    prep = pb.load_prepared(str(shadow), str(nhl))
    leaf_doc = pb.leaf_results(prep, judged_forward=pb.load_forward_looks(str(forward_looks)))
    del prep
    look = latest_look(look_dir)
    fills, note = (None, "fills skipped: --no-fills") if no_fills else fills_block(orders_log, now)
    try:
        with open(FROZEN_MAP, "r", encoding="utf-8") as fh:
            frozen = json.load(fh)  # ledger-read-ok: the frozen leaf map, ~365 leaves, <1 MB
    except (OSError, ValueError):
        frozen = None
    doc = pb.build(leaf_doc, pb.realised_block(look), fills, now.strftime("%Y-%m-%dT%H:%M:%SZ"), frozen)
    doc["fills_note"] = note
    doc["look_file"] = look.get("_file") if look else None
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, sort_keys=True)
    os.replace(tmp, out)
    return doc


def brief(doc: dict, out: Path) -> dict:
    s = pb_summary(doc)
    s["result_file"] = str(out)
    s["calibration"] = doc["calibration"]
    s["mechanics_skill"] = {a: {"skill": m.get("skill"), "spread_c": (m["coef"] or [None])[0] if m.get("coef") else None,
                                "spread_c_se": (m["se"] or [None])[0] if m.get("se") else None, "held_rows": m.get("held_rows")}
                            for a, m in doc["mechanics"].items()}
    s["frozen_map_games"] = doc.get("frozen_map_games")
    f = doc.get("fills_mechanics")
    s["fills_mechanics"] = f if f else doc.get("fills_note")
    s["realised"] = {k: v for k, v in (doc.get("realised") or {}).items() if k != "cells"}
    s["top_leaves"] = [{k: l[k] for k in ("leaf", "arm", "held_games", "mean", "lo", "p_pos", "mde80", "highest")}
                       for l in sorted(doc["leaves"], key=lambda l: (-(l["mean"] if l["mean"] is not None and l["held_games"] >= 10 else -9), l["leaf"]))[:8]
                       if l["arm"] != "NO_BET"]
    return s


def pb_summary(doc: dict) -> dict:
    from prediction_market_bot.decision_trees.evidence import profit_bands as pb
    return pb.summary(doc)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow-dir", default=os.environ.get("PM_SHADOW_DIR", str(SHADOW)))
    ap.add_argument("--nhl-dir", default=str(NHL))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--look-dir", default=str(LOOKS))
    ap.add_argument("--orders-log", default=str(ORDERS))
    ap.add_argument("--no-fills", action="store_true")
    ap.add_argument("--forward-looks", default=str(FORWARD_LOOKS))
    a = ap.parse_args(argv)
    doc = run(Path(a.shadow_dir), Path(a.nhl_dir), Path(a.out), Path(a.look_dir), Path(a.orders_log), a.no_fills, forward_looks=Path(a.forward_looks))
    print(json.dumps(brief(doc, Path(a.out)), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
