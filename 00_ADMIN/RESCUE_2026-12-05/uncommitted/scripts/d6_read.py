#!/usr/bin/env python3
"""READ-ONLY (W114.2 / B-090): D6 (cells wired through all seven layers) counted on the box against its real logs.

Runs decision_trees/coverage.d6_layers with the box's arm-order log (layers 6 and 7) and the box's own filter data (layer 3),
then prints d6_summary: wired / registered, per sport, cells per layer, every cell missing exactly one layer, and the layer-3
inputs that decide NHL (does exp_output/NHL_EVENTS exist on this host). Layer 7 uses read-only demo GETs for fill status
(in-memory cache); if they are unavailable layer 7 reads 0 and the output says so. Writes nothing: stdout only.
"""
from __future__ import annotations

import argparse
import glob
import itertools
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))
import arm_orders_read as aor  # noqa: E402


def layer3_inputs() -> dict:
    """What layer 3 stands on, per sport, on THIS host."""
    from prediction_market_bot.decision_trees import coverage, filter_supply as fsup
    d = fsup.nhl_store_dir()
    return {"sports_with_filter_data": sorted(coverage.filter_layer_sports()),
            "nhl_store_dir": d, "nhl_store_dir_exists": os.path.isdir(d),
            "nhl_games_parquet": sorted(os.path.basename(p) for p in glob.glob(d + "/games_202[56].parquet"))}


LEDGER_DAYS = 30


def ledger_rows(since: datetime, repo: Path = REPO):
    """W117.3 (GG-1951): stream the box's shadow-ledger rows newer than ``since`` (router block + p_yes only), one line at a time."""
    base = Path(os.environ.get("PM_SHADOW_DIR", str(repo / "exp_output" / "PREGAME_SHADOW")))
    for f in sorted(base.glob("*.jsonl")) + sorted((repo / "data" / "shadow" / "nhl").glob("*_T[123].jsonl")):
        try:
            fh = f.open("r", encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = aor.parse_ts(r.get("ts_utc")) if isinstance(r, dict) else None
                if ts is not None and ts >= since and r.get("market_type"):
                    yield {"market_type": r.get("market_type"), "band": r.get("band"), "p_yes": r.get("p_yes"),
                           "router": {k: (r.get("router") or {}).get(k) for k in ("split_kept", "split_logged_only")}}


def passyds_t1_rows(since: datetime, repo: Path = REPO):
    """W122.3: NFL_PLAYER_PASS_YDS x T1 rows for layer 1. Only snapshot rows from the pre24h slot (inside the T1 band, 12-48 h) with a
    logged model p count; pre30 / pre2h rows are another horizon and are never credited to T1."""
    for f in sorted((repo / "exp_output" / "PREGAME_SHADOW_PASSYDS").glob("snap_*.jsonl")):
        try:
            fh = f.open("r", encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = aor.parse_ts(r.get("ts_utc")) if isinstance(r, dict) else None
                if ts is not None and ts >= since and r.get("slot") == "pre24h" and r.get("model_p") is not None:
                    yield {"market_type": "NFL_PLAYER_PASS_YDS", "band": "T1", "p_yes": r["model_p"], "router": {}}


NBA_PROPS_CELLS = ("NBA_PLAYER_REBOUNDS", "NBA_PLAYER_ASSISTS", "NBA_PLAYER_THREES")


def nba_props_rows(since: datetime, repo: Path = REPO):
    """W137.2: layer 1 for the NBA engine props cells. scripts/run_nba_engine_props_shadow.py writes its rows (p_yes, router block, band
    T1-T3 from the row's own horizon) to exp_output/PREGAME_SHADOW_EXP047/NBAENG_<MARKET_TYPE>_<band>.jsonl, a directory ledger_rows
    never read. Only the three registered props market types are credited, each to the band stamped on its own row."""
    for f in sorted((repo / "exp_output" / "PREGAME_SHADOW_EXP047").glob("NBAENG_*_T[123].jsonl")):
        try:
            fh = f.open("r", encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = aor.parse_ts(r.get("ts_utc")) if isinstance(r, dict) else None
                if ts is not None and ts >= since and r.get("market_type") in NBA_PROPS_CELLS and r.get("band") in ("T1", "T2", "T3"):
                    yield {"market_type": r["market_type"], "band": r["band"], "p_yes": r.get("p_yes"),
                           "router": {k: (r.get("router") or {}).get(k) for k in ("split_kept", "split_logged_only")}}


def unwired_causes(cells: list, names) -> dict:
    """W116.3 (B-091): for every cell not wired, its ONE cause = the first layer (1..7, pipeline order) it lacks.
    Per sport: {cause: [ 'MARKET_TYPE|BAND', ... ]}. The first gap upstream is the one that blocks every layer after it."""
    out: dict = {}
    for c in cells:
        if c["wired"]:
            continue
        cause = names[c["layers"].index(False)]
        out.setdefault(c["sport"], {}).setdefault(cause, []).append(c["market_type"] + "|" + c["band"])
    return out


def build(orders: list, fills_for, note: str, source: str, now: Optional[datetime] = None,
          ledger_ev: Optional[dict] = None) -> dict:
    from prediction_market_bot.decision_trees import coverage
    ev = ledger_ev
    cells = coverage.d6_layers(orders=orders, fills_for=fills_for, box_evidence=ev)
    s = coverage.d6_summary(cells)
    s["layer_names"] = list(coverage.LAYER_NAMES)
    # W142.5: layer 5 counts held-out NET per arm (theoretical until fills), three counts per sport; games logged never passes.
    s["layer5_rule"] = ("profitable = a non-NO_BET leaf with held-out net per contract after fees > 0 (point estimate), basis "
                        + coverage.L5_BASIS + " (frozen leaf map, shadow rows); games_logged is reported and never passes")
    s["layer5_by_cell"] = {c["market_type"] + "|" + c["band"]: c["l5"] for c in cells if c["l5"]["games_logged"]}
    return {"source": source, "read_utc": (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "arm_order_rows": len(orders), "ledger_rows": None if ev is None else sum(d["rows"] for d in ev.values()),
            "layer3_rule": "box rows: stump = splits tested and logged with verdicts (kept or not); l3_kept = a kept split on box rows"
                           if ev is not None else "split file (no ledger rows read)",
            "layer3_kept_cells": [c["market_type"] + "|" + c["band"] for c in cells if c.get("l3_kept")], "fills_note": note or "ok", "d6": s,
            "missing_exactly_one_layer": coverage.missing_one_layer(cells), "layer3_inputs": layer3_inputs(),
            "wired_cells": [{"sport": c["sport"], "market_type": c["market_type"], "band": c["band"]}
                            for c in cells if c["wired"]],
            "unwired_cause": unwired_causes(cells, coverage.LAYER_NAMES),
            "cells_by_n_layers": {str(n): sum(1 for c in cells if c["n_layers"] == n) for n in range(8)}}


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(aor.LOG))
    ap.add_argument("--no-fills", action="store_true")
    a = ap.parse_args(argv)
    rows = aor.load_rows(Path(a.log))
    fills_for, note = (None, "fills skipped: --no-fills") if a.no_fills else aor.make_fills_for(rows)
    now = datetime.now(timezone.utc)
    from prediction_market_bot.decision_trees import coverage
    ledger = coverage.ledger_evidence(itertools.chain(ledger_rows(now - timedelta(days=LEDGER_DAYS)), passyds_t1_rows(now - timedelta(days=LEDGER_DAYS)), nba_props_rows(now - timedelta(days=LEDGER_DAYS))))  # streamed: counters only
    print(json.dumps(build(rows, fills_for, note, a.log, now, ledger), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
