#!/usr/bin/env python3
"""READ-ONLY (W114.2 / B-090): D6 (cells wired through all seven layers) counted on the box against its real logs.

Runs decision_trees/coverage.d6_layers with the box's arm-order log (layers 6 and 7) and the box's own filter data (layer 3),
then prints d6_summary: wired / registered, per sport, cells per layer, every cell missing exactly one layer, and the layer-3
inputs that decide NHL (does exp_output/NHL_EVENTS exist on this host). Layer 7 (W134.3) reads the complete fill join (fill_join.py: paged
read-only demo GETs of /portfolio/fills, joined to every post-epoch placed order); if unavailable layer 7 reads 0 and the output says so. Writes nothing: stdout only.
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
    from prediction_market_bot.io_jsonl import iter_ledger_lines, ledger_files
    for f in ledger_files(repo / "exp_output" / "PREGAME_SHADOW_EXP047", "NBAENG_*_T[123].jsonl"):   # W144.5: union of segments + live file
        try:
            for line in iter_ledger_lines(f):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = aor.parse_ts(r.get("ts_utc")) if isinstance(r, dict) else None
                if ts is not None and ts >= since and r.get("market_type") in NBA_PROPS_CELLS and r.get("band") in ("T1", "T2", "T3"):
                    rt = {k: (r.get("router") or {}).get(k) for k in ("split_kept", "split_logged_only")}
                    # W147.1: layer 3 for props is the prop split path (router_candidates.nba_props.prop_split_kept), not the game-level router
                    # block above. A kept prop split is a kept split on this cell's rows; none logged leaves the v1 value as it was.
                    pk = ((r.get("router_candidates") or {}).get("nba_props") or {}).get("prop_split_kept")
                    if pk and not rt["split_kept"]:
                        rt["split_kept"] = list(pk)
                    yield {"market_type": r["market_type"], "band": r["band"], "p_yes": r.get("p_yes"), "router": rt}
        except OSError:
            continue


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


PROFIT_BANDS_RESULT = REPO / "exp_output" / "PROFIT_BANDS" / "result.json"   # W145.1: written by scripts/profit_bands_read.py


def build(orders: list, fills_for, note: str, source: str, now: Optional[datetime] = None,
          ledger_ev: Optional[dict] = None, props_orders: Optional[list] = None, bands_doc: Optional[dict] = None,
          props_map_doc: Optional[dict] = None, props_skips: Optional[dict] = None) -> dict:
    from prediction_market_bot.decision_trees import coverage
    ev = ledger_ev
    cells = coverage.d6_layers(orders=orders, fills_for=fills_for, box_evidence=ev, props_orders=props_orders, profit_bands_doc=bands_doc,
                              props_map_doc=props_map_doc)
    s = coverage.d6_summary(cells)
    s["layer_names"] = list(coverage.LAYER_NAMES)
    # W142.5: layer 5 counts held-out NET per arm (theoretical until fills), three counts per sport; games logged never passes.
    s["layer5_rule"] = ("profitable = a non-NO_BET leaf with held-out net per contract after fees > 0 (point estimate), basis "
                        + coverage.L5_BASIS + " (frozen leaf map, shadow rows); games_logged is reported and never passes")
    s["layer5_by_cell"] = {c["market_type"] + "|" + c["band"]: c["l5"] for c in cells if c["l5"]["games_logged"]}
    band_note = None
    if bands_doc is not None:   # W145.1: the band counts only; per-leaf results stay in the result file
        band_note = {"read_utc": bands_doc.get("read_utc"), "basis": bands_doc.get("basis"), "range_cells_strict_middle_loose": bands_doc.get("range_cells"),
                     "layer5_bands": s.get("layer5_bands"), "wired_range": s.get("wired_range"), "wired_point_estimate_old": s.get("wired_point_estimate_old"),
                     "rule": "loose = held-out mean > 0 on >= 10 games; middle = loose + pooled P(net>0) >= 0.90; strict = >= 15 games, lower bound > 0, BH q 0.10 (PREREG 12_EXPLORATORY/profit_bands)"}
    # W147.1: the NBA props cells' own layer flags and where layers 3-5 came from (rows / props map), one line per cell
    props_cells = {c["market_type"] + "|" + c["band"]: {"layers": [int(h) for h in c["layers"]], "l3_kept": bool(c.get("l3_kept")),
                                                          "l4_from_props_map": bool(c.get("l4_props")), "l4_stump": bool(c.get("l4_stump")),
                                                          "l5": c["l5"]}
                   for c in cells if c["market_type"] in coverage.PROPS_MAP_TYPES and c["band"] in ("T1", "T2", "T3")}
    return {"props_cells": props_cells,
            "props_order_skips": props_skips if props_skips is not None else "not read",
            "props_layers_rule": "L3 = prop_split_kept on the cell's shadow rows (router_candidates.nba_props); L4 / L5 from leaf_maps/nba_props_v2.json "
                                 "(armed non-thin leaf or stump root; held-out net after costs, theoretical); a layer with no evidence stays uncredited; "
                                 "threes have no PAM split (pam_splits PAM_CELLS covers KXNBAPTS / KXNBAREB / KXNBAAST)",
            "profit_bands": band_note if band_note else "no result file (run the profit_bands_read box task)",
            "source": source, "read_utc": (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "arm_order_rows": len(orders), "props_order_rows": len(props_orders or []),
            "props_credit": [c["market_type"] + "|" + c["band"] for c in cells if c.get("l2_props")],
            "ledger_rows": None if ev is None else sum(d["rows"] for d in ev.values()),
            "layer3_rule": "box rows: stump = splits tested and logged with verdicts (kept or not); l3_kept = a kept split on box rows"
                           if ev is not None else "split file (no ledger rows read)",
            "layer3_kept_cells": [c["market_type"] + "|" + c["band"] for c in cells if c.get("l3_kept")], "fills_note": note or "ok", "d6": s,
            "missing_exactly_one_layer": coverage.missing_one_layer(cells), "layer3_inputs": layer3_inputs(),
            "wired_cells": [{"sport": c["sport"], "market_type": c["market_type"], "band": c["band"]}
                            for c in cells if c["wired"]],
            "unwired_cause": unwired_causes(cells, coverage.LAYER_NAMES),
            "cells_by_n_layers": {str(n): sum(1 for c in cells if c["n_layers"] == n) for n in range(8)}}


ORDER_KEYS = ("event", "ts", "market_type", "band", "order_id", "side", "ticker", "ok", "price_yes", "mid_yes")
PROPS_LOG = REPO / "logs" / "props_arm_orders" / "orders.jsonl"  # W143.1: props_arm_orders.order_log_path(), installed 12-04
PROPS_MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_maps" / "nba_props_v2.json"  # W147.1
FILLS_BUDGET_S = 420  # W130.5: the 00:30Z read hit the bridge's 900 s timeout and printed nothing (exit 124)


def props_skip_counts(path: Path) -> dict:
    """W147.1: the props order log's own outcome counts, streamed (events; skip reasons; rows carrying a price). Answers why props_credit is empty."""
    from collections import Counter
    ev, why, priced, total = Counter(), Counter(), 0, 0
    try:
        with aor.io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                total += 1
                ev[r.get("event")] += 1
                priced += r.get("price_yes") is not None
                if r.get("event") == "arm_skip":
                    why[str(r.get("reason"))[:48]] += 1
    except (OSError, EOFError):
        pass
    return {"rows": total, "events": dict(ev), "with_price_yes": priced, "skip_reasons": dict(why.most_common(25))}


def load_rows_slim(path: Path) -> list:
    """W130.5: the order log is 155 MB; the full rows (1 GB box) were the timeout. Keep only what d6 reads."""
    out: list = []
    try:
        with aor.io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                o = {k: r.get(k) for k in ORDER_KEYS if k in r}
                sf = r.get("size_for")
                if isinstance(sf, dict):
                    o["size_for"] = {"arm": sf.get("arm")}
                out.append(o)
    except (OSError, EOFError):
        pass
    return out


def budgeted(fills_for, budget_s: float = FILLS_BUDGET_S, clock=None):
    """Wrap fills_for with a wall-clock budget. Past it, answers None (no evidence), so the read still prints. Returns (fn, state)."""
    import time as _t
    clock = clock or _t.monotonic
    t0 = clock()
    state = {"exhausted": False, "calls": 0}

    def fn(oid, tk):
        if clock() - t0 > budget_s:
            state["exhausted"] = True
            return None
        state["calls"] += 1
        return fills_for(oid, tk)
    return fn, state


def join_fills_for(log: Path, get, now: Optional[datetime] = None, extra_logs: tuple = ()):
    """W134.3: layer 7 from the COMPLETE fill join (fill_join, #608), read-only. Pages /portfolio/fills once, joins every post-epoch
    placed order by order_id (no per-order GETs, no wall-clock budget, no market GETs: d6 needs fill / no-fill, not the result).
    Returns (fills_for, info). An order the join cannot resolve answers None (no evidence), never a guessed no-fill."""
    from prediction_market_bot.c5_execution.placement import fill_join as fj
    now = now or datetime.now(timezone.utc)
    orders, meta = fj.load_placed(log)
    for extra in extra_logs:   # W143.1: the props order log, same reader, one fills pull for both
        if Path(extra).exists():
            more, m2 = fj.load_placed(extra)
            orders, meta = orders + more, {**meta, "placed_pre_epoch": meta["placed_pre_epoch"] + m2["placed_pre_epoch"]}
    fills = fj.pull_fills(get, {str(o["order_id"]) for o in orders})
    recs = fj.join_orders(orders, fills, lambda tk: None, now)
    info = {"source": "fill_join", "orders_joined": len(orders), "unresolved": sum(1 for r in recs if r["filled"] is None),
            "fills_pulled": fills["n_total"], "fills_pages": fills["pages"], "fills_complete": fills["complete"],
            "fills_error": fills.get("error"), "placed_pre_epoch": meta["placed_pre_epoch"]}
    return fj.fills_for_from(recs), info


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(aor.LOG))
    ap.add_argument("--props-log", default=str(PROPS_LOG))
    ap.add_argument("--no-fills", action="store_true")
    ap.add_argument("--per-order-fills", action="store_true", help="old layer-7 path: one budget-capped GET per order (superseded by the join)")
    a = ap.parse_args(argv)
    rows = load_rows_slim(Path(a.log))
    props_log = Path(a.props_log)
    props_rows = load_rows_slim(props_log) if props_log.exists() else []
    state = None
    join_info = None
    if a.no_fills:
        fills_for, note = None, "fills skipped: --no-fills"
    elif a.per_order_fills:
        fills_for, note = aor.make_fills_for(rows)
        if fills_for is not None:
            fills_for, state = budgeted(fills_for)
    else:
        client, why = aor.demo_client()
        if client is None:
            fills_for, note = None, why
        else:
            try:
                fills_for, join_info = join_fills_for(Path(a.log), client._get, extra_logs=(props_log,))
                note = "ok" if join_info["fills_complete"] else "fills pull incomplete: " + str(join_info["fills_error"])
            except Exception as e:  # noqa: BLE001 - the counts must still print
                fills_for, note = None, "fills skipped: join " + type(e).__name__
    now = datetime.now(timezone.utc)
    from prediction_market_bot.decision_trees import coverage
    ledger = coverage.ledger_evidence(itertools.chain(ledger_rows(now - timedelta(days=LEDGER_DAYS)), passyds_t1_rows(now - timedelta(days=LEDGER_DAYS)), nba_props_rows(now - timedelta(days=LEDGER_DAYS))))  # streamed: counters only
    from prediction_market_bot.decision_trees.evidence import profit_bands as _pb   # W145.1: a result file read, not a run
    try:   # W147.1: the frozen props map; a missing file leaves props layers 4-5 uncredited rather than failing the read
        with open(PROPS_MAP) as fh:
            props_map_doc = json.load(fh)  # ledger-read-ok: frozen leaf map committed to git, changes only through a PR
    except (OSError, ValueError):
        props_map_doc = None
    out = build(rows, fills_for, note, a.log, now, ledger, props_rows, _pb.load(str(PROFIT_BANDS_RESULT)), props_map_doc,
                props_skip_counts(props_log) if props_log.exists() else None)
    if join_info is not None:
        out["fills_join"] = join_info
    if state is not None:
        out["fills_calls"] = state["calls"]
        if state["exhausted"]:
            out["fills_note"] = "fills budget exhausted after %d GETs (%ds): layer 7 may be understated" % (state["calls"], FILLS_BUDGET_S)
    print(json.dumps(out, indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
