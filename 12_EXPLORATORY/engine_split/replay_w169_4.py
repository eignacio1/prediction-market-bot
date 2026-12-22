"""W169.4: fit the engine-gap split on backfill and replay the challenger route on the engine-priced rows. Read-only; prints JSON.

    PYTHONPATH=src python3 12_EXPLORATORY/engine_split/replay_w169_4.py <w167_4_out dir> <PRICE_ARCHIVE dir>

Outcomes are read only for games that start before CUT (COMMON_RULES_W169 3: router-v2 / LEAF-MAP-FWD arms from 11-06 are sealed).
Route-change counts use every game and no outcome. Paper costs (cross at the ask, exact fee), not fills (GG-527). Exploratory.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "12_EXPLORATORY" / "exec_backfill"))
sys.path.insert(0, str(ROOT / "scripts"))

import net_read as NR  # noqa: E402
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import quotes as Q  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm, ride  # noqa: E402
from prediction_market_bot.decision_trees.router import Evidence, route  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

CUT = "2026-11-06T00:00:00Z"
HOURS_BEFORE_TIP = {"T1": 13.0, "T2": 6.0, "T3": 1.0}   # T3 = the engine rows' own decision time
ROUTED = {("nfl", "ml"), ("nfl", "total"), ("nhl", "ml"), ("nhl", "spread"), ("nhl", "team_total")}


def iso(t: float) -> str:
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_rows(out_dir: Path, archive: str) -> tuple:
    """One row per (engine-routed ticker x band) with the archive book at that band's decision time."""
    jobs, skips = [], defaultdict(int)
    for sport in ("nfl", "nhl"):
        cov = json.loads((out_dir / f"coverage_{'nhl' if sport == 'nhl' else 'nba_nfl'}.json").read_text())
        tips = {(g["sport"], g["suffix"]): g["tip"] for g in cov["games"]}
        for line in (out_dir / f"rows_{sport}.jsonl").read_text().splitlines()[1:]:
            g = json.loads(line)
            rows = [r for r in g["rows"] if (sport, r["kind"]) in ROUTED]
            if not rows:
                continue
            tip = parse_ts(tips[(sport, g["suffix"])]).timestamp()
            for band, h in HOURS_BEFORE_TIP.items():
                jobs.append((tip - h * 3600, sport, g["suffix"], band, h, tip, rows))
    out, day = [], None
    for ts, sport, suffix, band, h, tip, rows in sorted(jobs, key=lambda j: j[0]):
        if iso(ts)[:10] != day:
            day = iso(ts)[:10]
            Q.clear_cache()
        books = {q.ticker: q for q in Q.quotes_at([r["ticker"] for r in rows], iso(ts), max_age_s=Q.DEFAULT_MAX_AGE_S, root=archive)}
        for r in rows:
            q = books.get(r["ticker"])
            if q is None or q.yes_bid is None or q.yes_ask is None or not 0 < q.yes_bid < q.yes_ask < 1:
                skips[f"{sport}|{band}|no_two_sided_book"] += 1
                continue
            series = r["ticker"].split("-")[0]
            family, market_type = C.registry_names(series)
            mid = (q.yes_bid + q.yes_ask) / 2
            used = r.get("anchored_used") and r.get("anchored") is not None
            anchored = (r["anchored"] if band == "T3" else mid) if used else None   # earlier bands: the mid stands in for the anchor
            out.append({"sport": sport.upper(), "kind": r["kind"], "series_ticker": family, "market_type": market_type, "market_ticker": r["ticker"],
                        "event_ticker": r["ticker"].rsplit("-", 1)[0], "yes_bid": q.yes_bid, "yes_ask": q.yes_ask, "mid": mid, "y": r["y"],
                        "p_yes": r["raw"], "anchored": anchored, "band": band, "run_id": band, "ts_utc": iso(ts), "start": iso(tip),
                        "tier": tier_for_hours(h), "game": f"{sport}:{suffix}"})
    return rr.dedupe(out), dict(skips)


def game_order(rows: list) -> list:
    return [g for _, g in sorted({(r["start"], r["game"]) for r in rows})]


def fit(rows: list, splits: lm.DeltaSplits) -> tuple:
    """Per cell (sport|market_type|band) x gap bin: arm = best positive fit mean on the earliest 70% of games (>=60 rows, >=20 games);
    kept = held-out games >= 10 and held-out net after fee > 0 (the FilterSplits rule)."""
    cells = defaultdict(list)
    for r in rows:
        if r["start"] < CUT and r["anchored"] is not None:
            cells[(f"{r['sport']}|{r['market_type']}|{r['band']}", splits.bin_of(r["p_yes"] - r["anchored"]))].append(r)
    early = {s: game_order([r for r in rows if r["sport"] == s and r["start"] < CUT]) for s in ("NFL", "NHL")}
    fit_games = {g for gs in early.values() for g in gs[:int(len(gs) * 0.7)]}
    table, kept = [], []
    for (scope, b), rs in sorted(cells.items()):
        tr, te = [r for r in rs if r["game"] in fit_games], [r for r in rs if r["game"] not in fit_games]
        rec = {"scope": scope, "bin": b, "fit_rows": len(tr), "fit_games": len({r["game"] for r in tr}), "test_rows": len(te),
               "test_games": len({r["game"] for r in te}), "arm": None, "fit_net": None, "test_net": None, "kept": False}
        if rec["fit_rows"] >= rr.MIN_FIT_ROWS and rec["fit_games"] >= rr.MIN_FIT_GAMES:
            means = {}
            for arm in ("RIDE", "FADE", "MODEL_FADE"):
                v = [x for x in (rr.arm_nets(r)[arm] for r in tr) if x is not None]
                if len(v) >= rr.MIN_FIT_ROWS:
                    means[arm] = sum(v) / len(v)
            if means and max(means.values()) > 0:
                arm = max(means, key=means.get)
                v = [(r["game"], x) for r in te for x in [rr.arm_nets(r)[arm]] if x is not None]
                rec.update(arm=arm, fit_net=means[arm], test_net=sum(x for _, x in v) / len(v) if v else None,
                           test_games=len({g for g, _ in v}))
                rec["kept"] = rec["test_games"] >= rr.MIN_TEST_GAMES and rec["test_net"] > 0
                if rec["kept"]:
                    kept.append({"scope": scope, "bin": b, "arm": arm})
        table.append(rec)
    return table, kept, fit_games


def replay(rows: list, splits: lm.DeltaSplits, fit_games: set) -> tuple:
    ev = Evidence(ride=ride.load(), leaf_map=lm.default_map())
    counts, leaves = defaultdict(lambda: defaultdict(int)), {}
    for r in rows:
        s = C.situation_from_row({**r, "p_yes": None}, r["tier"])
        leg = L.parse_ticker(r["market_ticker"])
        ap = r["anchored"]
        base = route(C.replace(s, model_p=ap if ap is not None else r["p_yes"]), ev)
        g = C.gap_route(s, ev, leg, route_p=ap, engine_p=r["p_yes"], anchored_p=ap, splits=splits)
        cell = counts[f"{r['sport']}|{r['market_type']}|{r['band']}"]
        cell["rows"] += 1
        d = base.leaf
        cell["leaf_unmapped" if d is None or not d.known else "leaf_thin" if d.thin else "leaf_usable"] += 1
        cell["gap_outside_agree"] += bool(g and g["gap"] is not None and g["bin"] != "agree")
        cell["changed"] += bool(g and g["changed"])
        if r["start"] >= CUT:
            continue
        sides = {"serving": base.side, "challenger": base.side}
        if g and g["changed"]:
            sides["challenger"] = g["route"]["side"]
        lid = d.leaf_id if d else f"{r['sport']}|{r['market_type']}|{r['band']}|no_leaf_path"
        period = "fit" if r["game"] in fit_games else "heldout"
        leaf = leaves.setdefault((lid, period), {"leaf": lid, "period": period, "rows": 0, "games": set(), "changed": 0,
                                                 "serving_bets": 0, "serving_net": 0.0, "challenger_bets": 0, "challenger_net": 0.0})
        leaf["rows"] += 1
        leaf["games"].add(r["game"])
        leaf["changed"] += sides["serving"] != sides["challenger"]
        for name, side in sides.items():
            if side:
                net = NR.backfill_row(r, name, str(side).lower())["taker_net"]
                if net is not None:
                    leaf[f"{name}_bets"] += 1
                    leaf[f"{name}_net"] += net
    return {k: dict(v) for k, v in sorted(counts.items())}, [{**v, "games": len(v["games"])} for _, v in sorted(leaves.items())]


def main(argv) -> int:
    rows, skips = load_rows(Path(argv[1]), argv[2])
    splits0 = C.gap_splits()
    table, kept, fit_games = fit(rows, splits0)
    splits = lm.DeltaSplits({**splits0.doc, "splits": kept})
    counts, leaves = replay(rows, splits, fit_games)
    games = {s: {"all": len({r["game"] for r in rows if r["sport"] == s}), "before_cut": len({r["game"] for r in rows if r["sport"] == s and r["start"] < CUT}),
                 "fit": len([g for g in fit_games if g.startswith(s.lower())])} for s in ("NFL", "NHL")}
    print(json.dumps({"cut": CUT, "games": games, "rows": len(rows), "skips": skips, "cells": table, "splits": kept, "counts": counts, "leaves": leaves}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
