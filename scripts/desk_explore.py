#!/usr/bin/env python3
"""W167.6: run one DESK thesis as an EXPLORE round (paired replay, BH q = 0.10). Box key `desk_explore_how_read` runs it with --stdout-only.

Opportunities = settled shadow rows routed by router v1 + the frozen leaf map (the same replay as exec_backfill/net_read.py). Rows in a
frozen population are dropped BEFORE routing and again per arm (research_desk.replay). Read-only unless a round file is asked for.
"""
from __future__ import annotations

import argparse
import gc
import glob
import json
import os
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (REPO / "src", REPO / "scripts", REPO / "12_EXPLORATORY" / "exec_backfill"):
    sys.path.insert(0, str(_p))

import data as dd  # noqa: E402
import net_read as nr  # noqa: E402

from prediction_market_bot.research_desk import replay as rp  # noqa: E402
from prediction_market_bot.research_desk import rounds as rd  # noqa: E402
from prediction_market_bot.research_desk import theses as th  # noqa: E402

SHADOW = REPO / "exp_output" / "PREGAME_SHADOW"
NHL = REPO / "data" / "shadow" / "nhl"
TAPE = REPO / "exp_output" / "TRADE_PRINTS"
ROUNDS = REPO / "12_EXPLORATORY" / "research_desk" / "rounds"
TAPE_FROM = datetime(2026, 11, 10, tzinfo=timezone.utc).timestamp()
IMPLEMENTED = {"DESK-HOW": (rp.HOW_BASELINE, rp.HOW_CANDIDATES), "DESK-WHEN": (rp.taker, rd.WHEN_CANDIDATES),
               "DESK-WHAT": (rp.taker, rd.WHAT_CANDIDATES)}
MAX_OUT = 55_000


def _sport_files(shadow: Path, nhl: Path) -> dict:
    g = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(str(shadow), "settled", "*.jsonl"))):
        g[os.path.basename(p).split("_")[0]].append(("shadow", p))
    for p in sorted(glob.glob(os.path.join(str(nhl), "NHL_*.jsonl"))):
        g["NHL"].append(("nhl", p))
    return g


def _open_rows(files: list, nhl: Path, counts: dict) -> list:
    """Unsealed rows only: a row no frozen test could own whatever its arm."""
    from prediction_market_bot.decision_trees.evidence import weekly as W
    from prediction_market_bot.timeparse import parse_ts
    rows = []
    for kind, p in files:
        outcomes = {}
        if kind == "nhl":
            for q in glob.glob(os.path.join(str(nhl), "settled", os.path.basename(p))):
                for r in W._jl(q):
                    outcomes[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
        for r in W._jl(p):
            if kind == "nhl":
                y = outcomes.get((r.get("market_ticker"), r.get("run_id")))
                if y is None:
                    continue
                r["y"] = float(y)
            counts["rows_read"] += 1
            try:
                start = parse_ts(r["start_time_utc"])
                open_ = rp.unsealed(None, r["market_type"], start)
            except (KeyError, ValueError, TypeError):
                counts["no_start_time"] += 1
                continue
            if not open_:
                counts["sealed_not_computed"] += 1
                continue
            rows.append({k: r[k] for k in nr.KEEP if k in r})
    return rows


def first_decisions(opps: list) -> list:
    """W168.3 timing: one opportunity per ticker (its first routed pre-start decision), carrying the ticker's later pre-start quotes."""
    first: dict = {}
    for o in sorted(opps, key=lambda x: x["ts"]):
        if o["ticker"] not in first and o["ts"] < o["start"].timestamp():
            first[o["ticker"]] = o
    return list(first.values())


def replay_rows(rows: list, tape: Path, candidates: dict, baseline, acc: rp.Acc, counts: dict, timing: bool = False) -> None:
    from archive_dense_capture import PRINT_SERIES
    from prediction_market_bot.decision_trees import shadow_route as sr
    from prediction_market_bot.quant import retro_route as rr
    from prediction_market_bot.timeparse import parse_ts
    rows = rr.dedupe(rows)
    rr.add_moves(rows)
    sr._SEEN.clear()
    by_day = defaultdict(list)
    quotes = defaultdict(list)
    routed = []
    if timing:   # every logged pre-start quote of a ticker, routed or not
        for r in sorted(rows, key=lambda x: x["ts_utc"]):
            ts = parse_ts(r["ts_utc"]).timestamp()
            if ts < parse_ts(r["start_time_utc"]).timestamp():
                quotes[r["market_ticker"]].append((ts, float(r["yes_bid"]), float(r["yes_ask"])))
    for r in sorted(rows, key=lambda x: x["ts_utc"]):
        dec = nr.decide(r)
        if not dec or "arm" not in dec:
            counts["no_position"] += 1
            continue
        ts = parse_ts(r["ts_utc"]).timestamp()
        series = str(r["market_ticker"]).split("-")[0]
        routed.append({
            "ticker": r["market_ticker"], "series": series, "side": dec["side"], "arm": dec["arm"], "ts": ts, "yb": float(r["yes_bid"]),
            "ya": float(r["yes_ask"]), "p_yes": r.get("p_yes"), "y": float(r["y"]), "game": rr.game_id(r),
            "family": "%s %s" % (r["sport"], r["market_type"]), "market_type": r["market_type"], "start": parse_ts(r["start_time_utc"])})
    if timing:
        routed = first_decisions(routed)
        for o in routed:
            o["later"] = [q for q in quotes[o["ticker"]] if q[0] > o["ts"]]
    for o in routed:
        by_day[datetime.fromtimestamp(o["ts"], timezone.utc).strftime("%Y-%m-%d")].append(o)
    coverage = dd.load_coverage(tape)
    for day in sorted(by_day):
        opps = by_day[day]
        want = {o["ticker"] for o in opps if o["ticker"] in coverage or (o["ts"] >= TAPE_FROM and o["series"] in PRINT_SERIES)}
        prints, alive = dd.load_prints(tape, want, dd.days_around(day, 0, 1)) if want else ({}, set())
        counts["opportunities"] += len(opps)
        counts["tape_window_opps"] += sum(1 for o in opps if o["ticker"] in want)
        rp.run(opps, candidates, lambda o: prints.get(o["ticker"]),
               lambda o, s: dd.covered(o["ticker"], o["ts"], s, alive, PRINT_SERIES, coverage, TAPE_FROM), acc, baseline)


def run_round(thesis_id: str, shadow: Path = SHADOW, nhl: Path = NHL, tape: Path = TAPE) -> dict:
    t = th.load()[thesis_id]
    if thesis_id not in IMPLEMENTED:
        raise SystemExit("%s has no policies implemented yet (axis %s)" % (thesis_id, t.axis))
    baseline, candidates = IMPLEMENTED[thesis_id]
    os.environ["PM_SHADOW_DIR"] = tempfile.mkdtemp(prefix="desk_noledger_")   # router v1's previous-mid ledger read finds nothing
    acc, counts = rp.Acc(), defaultdict(int)
    for sport, files in sorted(_sport_files(shadow, nhl).items()):
        rows = _open_rows(files, nhl, counts)
        replay_rows(rows, tape, candidates, baseline, acc, counts, timing=thesis_id == "DESK-WHEN")
        del rows
        gc.collect()
        sys.stderr.write("[desk_explore] %s done, peak RSS %.0f MB\n" % (sport, nr._peak_mb()))
    cells = rp.summarise(acc, subsets=thesis_id == "DESK-WHAT")
    tested = [c for c in cells if "survivor" in c]
    return {"label": rp.LABEL, "thesis": thesis_id, "baseline": t.baseline, "candidates": list(candidates), "q": rp.Q,
            "min_games": rp.MIN_GAMES, "run_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "counts": dict(counts),
            "cells_tested": len(tested), "missing_fields": rd.MISSING.get(thesis_id, []), "survivors": ["%s @ %s" % (c["candidate"], c["cell"]) for c in tested if c["survivor"]],
            "seals": [(n, a, m, s.strftime("%Y-%m-%dT%H:%M:%SZ")) for n, a, m, s in rp.sl.SEALS], "cells": cells}


def _fmt(d: dict) -> str:
    if d.get("lo") is None:
        return "%+.4f (no interval)" % d["diff"]
    return "%+.4f [%+.4f, %+.4f]%s" % (d["diff"], d["lo"], d["hi"], " BH" if d.get("bh_reject") else "")


def shortlist(res: dict, top: int = 10) -> list:
    """Tested cells ranked: survivors first, then by the lower bound of the 'sure' paired difference."""
    tested = [c for c in res["cells"] if "survivor" in c]
    return sorted(tested, key=lambda c: (c["survivor"], c["sure"]["lo"], c["sure"]["diff"]), reverse=True)[:top]


def render(res: dict) -> str:
    L = rp.LABEL
    lines = ["# %s — %s round, %s" % (L, res["thesis"], res["run_utc"]), "",
             "%s | replay, theoretical, never a verdict and never execution evidence. Difference = candidate minus '%s', $ per contract." % (L, res["baseline"]),
             "%s | counts: %s" % (L, res["counts"]),
             "%s | BH q=%.2f over %d family x arm cells with >= %d games. Survivors (both fill readings): %s" % (
                 L, res["q"], res["cells_tested"], res["min_games"], ", ".join(res["survivors"]) or "none"),
             "%s | not explored (fields missing): %s" % (L, "; ".join(res["missing_fields"]) or "none"), "",
             "## %s shortlist, ranked (top of %d tested cells)" % (L, res["cells_tested"]), "",
             "| label | rank | candidate | family / arm | games | n | diff (sure) | survivor |", "|---|---|---|---|---|---|---|---|"]
    lines += ["| %s | %d | %s | %s | %d | %d | %s | %s |" % (L, i, c["candidate"], c["cell"].replace("|", " / "), c["games"], c["n"],
              _fmt(c["sure"]), "yes" if c["survivor"] else "no") for i, c in enumerate(shortlist(res), 1)]
    lines += ["", "## %s all cells" % L, "",
             "| label | candidate | family / arm | n | taken | games | unknown | baseline net | candidate net | diff (sure) | diff (maybe) |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in res["cells"]:
        lines.append("| %s | %s | %s | %d | %d | %d | %d | %s | %s | %s | %s |" % (
            L, c["candidate"], c["cell"].replace("|", " / "), c["n"], c["taken"], c["games"], c["dropped_unknown"],
            "%+.4f" % c["baseline_net"] if c["n"] else "-", "%+.4f" % c["sure"]["net"] if c["n"] else "-", _fmt(c["sure"]) if c["n"] else "-", _fmt(c["maybe"]) if c["n"] else "-"))
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("thesis_id")
    ap.add_argument("--shadow-dir", type=Path, default=SHADOW)
    ap.add_argument("--nhl-dir", type=Path, default=NHL)
    ap.add_argument("--tape", type=Path, default=TAPE)
    ap.add_argument("--out-dir", type=Path, default=ROUNDS)
    ap.add_argument("--stdout-only", action="store_true")
    a = ap.parse_args(argv)
    res = run_round(a.thesis_id, a.shadow_dir, a.nhl_dir, a.tape)
    if not res["counts"].get("opportunities"):
        print("%s | no opportunities found (counts %s); no round written" % (rp.LABEL, res["counts"]))
        return 1
    text = render(res)
    if not a.stdout_only:
        a.out_dir.mkdir(parents=True, exist_ok=True)
        stem = a.out_dir / ("%s_%s" % (res["run_utc"][:10].replace("-", ""), res["thesis"]))
        stem.with_suffix(".json").write_text(json.dumps(res, sort_keys=True, default=str) + "\n")
        stem.with_suffix(".md").write_text(text)
    print(text if len(text) <= MAX_OUT else text[:MAX_OUT] + "\n%s | ...[cut]" % rp.LABEL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
