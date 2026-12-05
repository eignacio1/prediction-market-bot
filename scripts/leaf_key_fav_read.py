#!/usr/bin/env python3
"""READ-ONLY (W146.6 / DEPTH D3): the favoured-side leaf key challenger, LEAF-KEY-FAV-FWD.

Spec (frozen at its freeze record, never edited): 12_EXPLORATORY/leaf_key_fav/PREREG.md. Switches nothing.
  1. Descriptive look-back, pre-2026-11-12T00:25Z rows only (excluded from every verdict): how v1's leaves split under the favoured-side
     key, the moneyline check, and the per-arm table of the NFL spread cell under both keys.
  2. Forward: settled rows with start_time_utc >= FORWARD_FREEZE. Counts per leaf; a (leaf, arm) is summarized only at its judged n and
     only if it is not already in the looks file. Nothing below n is printed.
Streams one ledger file at a time (a leaf lives in one file) and keeps only the 13 fields it reads; writes the full result to
exp_output/LEAF_KEY_FAV/result.json and prints a bounded summary (the box cuts output at 60 KB). Prints its own peak RSS. Python 3.9-safe.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import resource
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import leaf_key_fav as lkf  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

LOOKS = REPO / "12_EXPLORATORY" / "leaf_key_fav" / "LOOKS.json"
OUT = REPO / "exp_output" / "LEAF_KEY_FAV" / "result.json"
NEIGHBOUR_CELL = ("NFL", "NFL_SPREAD")  # the earned leaf's family; its arm tables are kept under both keys
EARNED_V1 = "NFL|NFL_SPREAD|T3|4|down"
MAX_PRINT = 40_000


def _names(directory: Path, pattern: str):
    return sorted({str(p) for p in io_jsonl.ledger_files(directory, pattern)} | set(io_jsonl.jsonl_files(directory, pattern)))


def _group(name: str) -> str:
    return re.sub(r"_T\d\.jsonl(\.gz)?$", "", name)


def raw_groups(base: Path, nhl: Path):
    """Yield (group label, [lazy row iterators]) one (sport, market type) at a time. A ticker's move needs its previous row, which can sit
    in another band's file (a market moves T3 -> T2 -> T1 as the start nears) and v1's add_moves ran over every file at once, so the three
    band files of a market type are read together; no group is larger than one market type.

    PREGAME_SHADOW: the settled ledger can hold ONE row per ticker (the Mac evidence copy does; the box's holds every snapshot), so y comes
    from settled/<file> by market_ticker (a ticker settles once) and rows are the union of the settled file and the raw ledger <file>;
    `retro_route.dedupe` keys on (ticker, run_id), so a row in both counts once. NHL rows join to nhl/settled on (market_ticker, run_id),
    as retro_route/run.py and leaf_map_forward_read.py do."""
    groups = defaultdict(list)
    for f in _names(base / "settled", "*.jsonl"):
        groups["P|" + _group(os.path.basename(f))].append(f)
    for f in _names(nhl, "NHL_*.jsonl"):
        groups["N|" + _group(os.path.basename(f))].append(f)
    for label in sorted(groups):
        yield label, [_pregame_rows(base, f) if label[0] == "P" else _nhl_rows(nhl, f) for f in groups[label]]


def _pregame_rows(base: Path, settled_path: str):
    ys = {}
    for q in io_jsonl.iter_ledger_rows(settled_path):
        if isinstance(q, dict) and q.get("y") is not None:
            ys[q.get("market_ticker")] = q["y"]
    for r in io_jsonl.iter_ledger_rows(settled_path):
        if isinstance(r, dict):
            yield r
    try:
        for r in io_jsonl.iter_ledger_rows(str(base / os.path.basename(settled_path))):
            if isinstance(r, dict) and r.get("y") is None and ys.get(r.get("market_ticker")) is not None:
                r["y"] = ys[r["market_ticker"]]
                yield r
    except FileNotFoundError:
        return


def _nhl_rows(nhl: Path, path: str):
    out = {}
    try:
        for q in io_jsonl.iter_ledger_rows(str(nhl / "settled" / os.path.basename(path))):
            out[(q.get("market_ticker"), q.get("run_id"))] = q.get("outcome")
    except FileNotFoundError:
        return
    for r in io_jsonl.iter_ledger_rows(path):
        if isinstance(r, dict):
            y = out.get((r.get("market_ticker"), r.get("run_id")))
            if y is not None:
                r["y"] = float(y)
                yield r


_INTERN = ("sport", "market_type", "band", "market_ticker", "run_id", "event_ticker", "start_time_utc")
_WINDOW = {}


def window_of(start: str) -> str:
    w = _WINDOW.get(start)
    if w is None:
        t = parse_ts(start)
        w = "bad" if t is None else "pre" if t < lkf.CORPUS_CUT else "fwd" if t >= lkf.FORWARD_FREEZE else "between"
        _WINDOW[start] = w
    return w


def compact_group(iterators, skipped):
    """One group's rows as {window: {event_ticker: [tuple of lmf.KEEP fields]}}: tuples with interned strings (a dict per row does not fit
    the memory bound). Rows between CORPUS_CUT and FORWARD_FREEZE belong to LEAF-MAP-FWD and are dropped unread."""
    out = {"pre": defaultdict(list), "fwd": defaultdict(list)}
    for it in iterators:
        for r in it:
            s = lmf.slim(r)
            if s is None:
                skipped["missing_field"] += 1
                continue
            w = window_of(s["start_time_utc"])
            if w not in out:
                skipped["between_cut_and_freeze" if w == "between" else "bad_start"] += 1
                continue
            for k in _INTERN:
                s[k] = sys.intern(s[k])
            out[w][s["event_ticker"]].append(tuple(s[k] for k in lmf.KEEP))
    return out


def events(window_rows):
    """Per event: dedupe + moves exactly as retro_route does (both are within an event, and a ticker belongs to one event)."""
    for ev in list(window_rows):
        rows = [dict(zip(lmf.KEEP, t)) for t in window_rows.pop(ev)]
        out = rr.dedupe(rows)
        rr.add_moves(out)
        yield out


class Lookback:
    def __init__(self):
        self.split = defaultdict(lambda: defaultdict(lambda: {"rows": 0, "games": set(), "yes_fav": 0, "no_fav": 0}))
        self.v1 = defaultdict(lambda: {"rows": 0, "games": set(), "yes_fav": 0, "no_fav": 0})
        self.ml = lkf.MoneylineCheck()
        self.arms_v1 = defaultdict(lambda: defaultdict(dict))   # (v1 leaf id) -> arm -> game -> [sum, n]   (NEIGHBOUR_CELL only)
        self.arms_fav = defaultdict(lambda: defaultdict(dict))  # (fav leaf id, side) -> arm -> game -> [sum, n]
        self.rows = 0
        self.games = set()

    def fold(self, rows):
        for r in rows:
            g = sys.intern(rr.game_id(r))
            self.rows += 1
            self.games.add(g)
            v1, fav = lkf.leaf_id_v1(r), lkf.leaf_id_fav(r)
            yes = rr.fav_side(r) == "YES"
            for d in (self.v1[v1], self.split[v1][fav]):
                d["rows"] += 1
                d["games"].add(g)
                d["yes_fav" if yes else "no_fav"] += 1
            self.ml.add(r)
            if (r["sport"], r["market_type"]) == NEIGHBOUR_CELL:
                for arm, x in lkf.all_arm_nets(r).items():
                    if x is not None:
                        lkf.add_net(self.arms_v1[v1][arm], g, x)
                        lkf.add_net(self.arms_fav[(fav, "YES" if yes else "NO")][arm], g, x)

    def report(self):
        ml = self.ml.report()
        table = []
        for v1, kids in sorted(self.split.items()):
            tot = self.v1[v1]
            minority = min(tot["yes_fav"], tot["no_fav"])
            table.append({"v1_leaf": v1, "rows": tot["rows"], "games": len(tot["games"]), "yes_fav_rows": tot["yes_fav"],
                          "no_fav_rows": tot["no_fav"], "minority_side_share": round(minority / tot["rows"], 3),
                          "children": {k.split("|")[-1]: {"leaf": k, "rows": d["rows"], "games": len(d["games"]),
                                                                              "yes_fav_rows": d["yes_fav"], "no_fav_rows": d["no_fav"]}
                                       for k, d in sorted(kids.items())}})
        cell = {"v1": {k: {a: lkf.summarize(v) for a, v in sorted(arms.items())} for k, arms in sorted(self.arms_v1.items())},
                "fav_by_side": {"%s|%s" % k: {a: lkf.summarize(v) for a, v in sorted(arms.items())}
                                for k, arms in sorted(self.arms_fav.items())}}
        mixed = [t for t in table if t["minority_side_share"] >= 0.10]
        return {"rows": self.rows, "games": len(self.games), "moneyline_check": ml, "split_table": table,
                "v1_leaves": len(table), "v1_leaves_mixing_sides_ge_10pct": len(mixed),
                "v1_leaves_that_split_in_two_or_more_fav_leaves": sum(1 for t in table if len(t["children"]) > 1),
                "nfl_spread_cell_arm_tables": cell}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--nhl", default=str(REPO / "data" / "shadow" / "nhl"))
    ap.add_argument("--looks", default=str(LOOKS))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)

    looks = json.load(open(a.looks))["looks"] if os.path.exists(a.looks) else {}  # ledger-read-ok: the looks file, small
    skipped = defaultdict(int)
    lb = Lookback()
    fwd_rows = 0
    fwd_acc, fwd_game_sets = {}, defaultdict(set)
    files = groups = 0
    for _, its in raw_groups(Path(a.shadow), Path(a.nhl)):
        groups += 1
        files += len(its)
        g = compact_group(its, skipped)
        for rows in events(g["pre"]):
            lb.fold(rows)
        for rows in events(g["fwd"]):
            fwd_rows += len(rows)
            lkf.forward_accumulate(rows, fwd_acc, fwd_game_sets)
        del g
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    new = lkf.first_looks(fwd_acc, looks, now)
    fwd_counts = {leaf: len(g) for leaf, g in fwd_game_sets.items()}
    pairs = {"%s|%s" % k: len(v) for k, v in fwd_acc.items()}
    reached = sorted(k for k, n in pairs.items() if n >= lkf.N_LEAF_ARM)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mb = peak / (1024.0 * 1024.0) if sys.platform == "darwin" else peak / 1024.0
    rep = lb.report()
    result = {"read_at": now, "freeze": lkf.FORWARD_FREEZE.isoformat(), "corpus_cut": lkf.CORPUS_CUT.isoformat(), "files": files, "market_type_groups": groups,
              "skipped": dict(skipped), "peak_rss_mb": round(peak_mb, 1),
              "lookback_pre_cut_descriptive_not_a_verdict": rep,
              "forward": {"rows_after_dedupe": fwd_rows, "leaves_with_games": len(fwd_counts), "leaf_games": dict(sorted(fwd_counts.items())),
                          "leaf_arm_pairs_with_a_position": len(pairs), "pairs_at_judged_n": len(reached),
                          "new_looks": new, "recorded_looks_carried": len(looks)}}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)

    ml = rep["moneyline_check"]
    lines = ["LEAF-KEY-FAV-FWD | freeze %s | corpus cut %s | read %s | files %d | peak RSS %.1f MB | skipped %s" % (
        lkf.FORWARD_FREEZE.isoformat(), lkf.CORPUS_CUT.isoformat(), now, files, peak_mb, json.dumps(dict(skipped), sort_keys=True)),
        "LOOK-BACK (pre-cut, descriptive, in-sample for v1, no verdict): %d deduped rows, %d games, %d v1 leaves" % (rep["rows"], rep["games"], rep["v1_leaves"]),
        "  moneyline unchanged: %s | rows %d | NO-favoured rows %d | relabelled rows %d | pairs %s" % (
            ml["unchanged"], ml["moneyline_rows"], ml["no_favoured_rows"], ml["relabelled_rows"], json.dumps(ml["pairs"])),
        "  v1 leaves mixing favoured sides (minority side >= 10%% of rows): %d of %d | leaves that split into >= 2 favoured-side leaves: %d" % (
            rep["v1_leaves_mixing_sides_ge_10pct"], rep["v1_leaves"], rep["v1_leaves_that_split_in_two_or_more_fav_leaves"]),
        "FORWARD (counts only below judged n %d position-games per leaf-arm): rows %d | leaves with games %d | leaf-arm pairs %d | at judged n %d | "
        "recorded looks carried %d | first looks this run %d" % (lkf.N_LEAF_ARM, fwd_rows, len(fwd_counts), len(pairs), len(reached), len(looks), len(new))]
    ev = next((t for t in rep["split_table"] if t["v1_leaf"] == EARNED_V1), None)
    if ev:
        lines.append("EARNED v1 LEAF %s: rows %d games %d | YES-favoured rows %d, NO-favoured rows %d" % (
            EARNED_V1, ev["rows"], ev["games"], ev["yes_fav_rows"], ev["no_fav_rows"]))
        for k, c in ev["children"].items():
            lines.append("  -> %s rows %d games %d (YES-fav %d, NO-fav %d)" % (c["leaf"], c["rows"], c["games"], c["yes_fav_rows"], c["no_fav_rows"]))
    lines.append("NFL SPREAD T3 cell, RIDE and MOMENTUM net per contract after fee, pre-cut, 90%% game-clustered interval (descriptive):")
    cell = rep["nfl_spread_cell_arm_tables"]
    for k, arms in cell["v1"].items():
        if "|T3|" in k:
            lines.append("  v1  %-28s %s" % (k, "  ".join("%s %+.3f [%+.3f,%+.3f] g%d" % (x[:4], arms[x]["mean"], arms[x]["lo90"], arms[x]["hi90"], arms[x]["games"]) for x in ("RIDE", "MOMENTUM") if x in arms)))
    for k, arms in cell["fav_by_side"].items():
        if "|T3|" in k:
            lines.append("  fav %-34s %s" % (k, "  ".join("%s %+.3f [%+.3f,%+.3f] g%d" % (x[:4], arms[x]["mean"], arms[x]["lo90"], arms[x]["hi90"], arms[x]["games"]) for x in ("RIDE", "MOMENTUM") if x in arms)))
    if new:
        lines.append("FIRST LOOKS THIS RUN (the operator window copies new_looks into LOOKS.json the same session):")
        for t, v in sorted(new.items()):
            lines.append("  %s | %+.4f [%+.4f, %+.4f] p %.4f | games %d rows %d | BH %s | %s" % (t, v["mean"], v["lo90"], v["hi90"], v["p_gt0"], v["games"], v["rows"], v["bh"], v["reading"][:40]))
    text = "\n".join(lines)
    print(text[:MAX_PRINT])
    print("full result: %s" % a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
