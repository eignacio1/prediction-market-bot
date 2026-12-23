"""W172.5 ablation: which router inputs can change an NBA route? Counts routes only; the outcome column ``y`` is never loaded.

Usage (from the repo root):  PYTHONPATH=src python3 12_EXPLORATORY/route_ablation/ablate_w172_5.py --mode shipped|all_on
``all_on`` sets every split switch in this process's own environment before the router is imported; nothing is written outside this folder.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = HERE.parent / "market_calibration" / "rows.parquet"
FAMILIES = ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL")
# band from horizon (pregame_shadow/bands.py): T1 [12,48)h, T2 [4,8)h, T3 [0.25,1)h. The 2h rows are in no band and are not routed.
BAND = {"24h": ("T1", 24.0), "6h": ("T2", 6.0), "30m": ("T3", 0.5)}
ALL_ON = {"PM_PAM_SPLITS": "on", "PM_ARCHIVE_SPLITS": "on", "PM_LEAF_MAP_VERSION": "v1+nba_depth",
          "PM_NBA_AVAILABILITY": "on", "PM_MUSE_SNAPSHOT_VENDOR": "on", "PM_MUSE_SNAPSHOT_FAMILIES": "nba:refs,nba:lineups"}
MOVE_C, ENGINE_C = 0.15, 0.05
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402


def load_rows(families=FAMILIES):
    import pandas as pd

    cols = ["ticker", "series", "sport", "family", "game", "start_ts", "horizon", "mid", "spread"]   # no y
    d = pd.read_parquet(ROWS, columns=cols)
    return d[(d.sport == "NBA") & d.family.isin(families) & d.horizon.isin(list(BAND))]


def build(frame, supply):
    """[(family, Situation)] with real filters and depth from the same supply the shadow runner uses."""
    from prediction_market_bot.board_draws.challenger import registry_names
    from prediction_market_bot.decision_trees.router import Situation
    from prediction_market_bot.decision_trees.shadow_route import tier_for_hours

    mids = {(r.ticker, r.horizon): float(r.mid) for r in frame.itertuples(index=False)}
    prior = {"24h": None, "6h": "24h", "30m": "6h"}       # the runner's prev_mid is the ledger tail = the previous band's row
    fcache, dcache, out = {}, {}, []
    for r in frame.itertuples(index=False):
        band, hours = BAND[r.horizon]
        event = r.ticker.rsplit("-", 1)[0]
        start = datetime.fromisoformat(r.start_ts.replace("Z", "+00:00")).astimezone(timezone.utc)
        ts = (start - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        mid, half = float(r.mid), float(r.spread) / 2.0
        row = {"sport": "NBA", "event_ticker": event, "market_ticker": r.ticker, "series_ticker": r.series, "ts_utc": ts, "band": band}
        key = (event, ts[:10])
        if key not in fcache:
            fcache[key] = supply.for_row(row)[0]
            dcache[key] = (supply.depth_for_row(row) or {}).get("leaves") or None   # as shadow_route passes it
        _, mtype = registry_names(r.series)
        out.append((r.family, Situation(
            sport="NBA", family=r.series, ticker=r.ticker, event=event, tier=tier_for_hours(hours),
            yes_bid=round(mid - half, 4), yes_ask=round(mid + half, 4), half_spread=half, model_p=mid,
            prev_mid=mids.get((r.ticker, prior[r.horizon])) if prior[r.horizon] else None,
            market_type=mtype, band=band, filters=fcache[key], depth=dcache[key])))
    return out


def key_of(route):
    return (route.tree, route.side)


def count_changes(sits, ev, base, mutate):
    from prediction_market_bot.decision_trees.router import route

    changed = Counter()
    for (fam, s), b in zip(sits, base):
        m = mutate(s)
        if m is not s and key_of(route(m, ev)) != b:
            changed[fam] += 1
    return {"total": sum(changed.values()), "by_family": dict(changed)}


def clip(p):
    return min(0.999, max(0.001, p))


def mutations(p99_half):
    """name -> {value label: mutate(situation)}. Each moves ONE input to an extreme real value."""
    def book(s, half):
        return replace(s, half_spread=half, yes_bid=round(s.mid - half, 4), yes_ask=round(s.mid + half, 4))

    return {
        "engine_prob": {"+5c": lambda s: replace(s, model_p=clip(s.mid + ENGINE_C)), "-5c": lambda s: replace(s, model_p=clip(s.mid - ENGINE_C)),
                        "absent": lambda s: replace(s, model_p=None)},
        "engine_delta": {"+0.30": lambda s: replace(s, engine_delta=0.30), "-0.30": lambda s: replace(s, engine_delta=-0.30)},
        "move_prev_mid": {"up": lambda s: replace(s, prev_mid=clip(s.mid - MOVE_C)), "down": lambda s: replace(s, prev_mid=clip(s.mid + MOVE_C)),
                          "none": lambda s: replace(s, prev_mid=None)},
        "spread_book": {"wide_p99": lambda s: book(s, p99_half), "zero": lambda s: book(s, 0.0)},
        "half_spread_field_only": {"p99": lambda s: replace(s, half_spread=p99_half)},
        "move_1h": {"+0.15": lambda s: replace(s, move_1h=0.15), "-0.15": lambda s: replace(s, move_1h=-0.15)},
        "tier": {"T>24h": lambda s: replace(s, tier="T>24h"), "T0-2h": lambda s: replace(s, tier="T0-2h")},
        "t3": {"FADE": lambda s: replace(s, t3="FADE")},
    }


def split_leaves():
    """(filter splits, depth splits) on disk for NBA, KEPT only: {name: {leaf: {series or (market_type, band)}}}."""
    from prediction_market_bot.decision_trees import leaf_map as lm

    filt, depth = {}, {}
    fsp = lm.default_splits()
    for (sport, series, name, leaf), v in fsp.index.items():
        if sport == "NBA" and v.get("arm"):
            filt.setdefault(name, {}).setdefault(leaf, set()).add(series)
    for (sport, name, leaf), v in fsp.index_any.items():
        if sport == "NBA" and v.get("arm"):
            filt.setdefault(name, {}).setdefault(leaf, set()).add(None)  # any series
    for (mtype, band, name, leaf) in lm.default_depth_splits().kept:
        if mtype.startswith("NBA_"):
            depth.setdefault(name, {}).setdefault(leaf, set()).add((mtype, band))
    return filt, depth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("shipped", "all_on"), required=True)
    mode = ap.parse_args().mode
    for k in ALL_ON:
        os.environ.pop(k, None)
    if mode == "all_on":
        os.environ.update(ALL_ON)

    from prediction_market_bot.decision_trees import filter_supply as fs
    from prediction_market_bot.decision_trees import leaf_map as lm
    from prediction_market_bot.decision_trees import ride
    from prediction_market_bot.decision_trees.router import Evidence, route

    # the router re-reads the split tables from disk on every call; cache them for this process (the routes are the same)
    lm.default_splits = lru_cache(maxsize=None)(lm.default_splits)
    lm.default_depth_splits = lru_cache(maxsize=None)(lm.default_depth_splits)

    frame = load_rows()
    sits = build(frame, fs.default_supply())
    ev = Evidence(ride=ride.load(), leaf_map=lm.default_map(), filter_splits=lm.default_splits())
    if mode == "all_on":
        ev = replace(ev, prop_splits=lm.default_prop_splits(), delta_splits=lm.default_delta_splits())
    routes = [route(s, ev) for _, s in sits]
    base = [key_of(r) for r in routes]

    arms, reasons = Counter(), Counter()
    for (fam, s), r in zip(sits, routes):
        arms[(fam, s.band, r.tree)] += 1
        if r.tree == "NO_BET":
            reasons[(fam, r.reasons[0] if r.reasons else "?")] += 1

    supplied, depth_supplied = {}, {}
    for _, s in sits:
        for d, src in ((supplied, s.filters), (depth_supplied, s.depth)):
            for n, v in (src or {}).items():
                d.setdefault(n, Counter())[str(v)] += 1

    spreads = frame.spread.sort_values()
    p99_half = float(spreads.iloc[int(len(spreads) * 0.99)]) / 2.0
    result = {
        "mode": mode, "map_version": os.environ.get("PM_LEAF_MAP_VERSION") or "v1", "rows": len(sits), "games": int(frame.game.nunique()),
        "p99_half_spread": p99_half,
        "arms": {f"{a}|{b}|{c}": n for (a, b, c), n in sorted(arms.items())},
        "no_bet_reasons": {f"{a}|{b}": n for (a, b), n in reasons.most_common()},
        "inputs": {}, "filters_supplied": {k: dict(v) for k, v in supplied.items()},
        "depth_supplied": {k: dict(v) for k, v in depth_supplied.items()},
    }
    for name, values in mutations(p99_half).items():
        result["inputs"][name] = {label: count_changes(sits, ev, base, fn) for label, fn in values.items()}

    print("baseline and market inputs done", flush=True)
    filter_names, depth_names = split_leaves()
    for kind, names, attr in (("filter", filter_names, "filters"), ("depth", depth_names, "depth")):
        for n, leaves in sorted(names.items()):
            per = {}
            for leaf, where in sorted(leaves.items(), key=lambda kv: str(kv[0])):
                # only rows the split is keyed to can move; the rest are unchanged by construction
                idx = [i for i, (_, s) in enumerate(sits)
                       if (None in where or (s.family in where if kind == "filter" else (s.market_type, s.band) in where))]
                per[str(leaf)] = count_changes([sits[i] for i in idx], ev, [base[i] for i in idx],
                                               lambda s, n=n, leaf=leaf, attr=attr: replace(s, **{attr: {**(getattr(s, attr) or {}), n: leaf}}))
            result["inputs"][f"{kind}:{n}"] = per
            print(f"{kind}:{n} done", flush=True)
        # the whole family removed: how many of today's routes it is actually moving
        result["inputs"][f"{kind}:ALL_REMOVED"] = {"none": count_changes(sits, ev, base, lambda s, attr=attr: replace(s, **{attr: None}))}
    result["kept_split_names"] = {"filter": sorted(filter_names), "depth": sorted(depth_names)}

    safe_out(HERE / f"ablation_{mode}.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("rows", "games", "arms", "no_bet_reasons")}, indent=1))
    for name, per in result["inputs"].items():
        print(name, {k: v["total"] for k, v in per.items()})


if __name__ == "__main__":
    main()
