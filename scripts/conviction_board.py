#!/usr/bin/env python3
"""The conviction board (EL-01): do our strongest opinions pay better than our weak ones, and on which part of the board?

  python scripts/conviction_board.py --history   # results already in the repo (MLB 2026 game lines, NBA 2026 winners), ranked on the gap,
                                                 # then NBA game contracts ranked on the reason score (W177.2, out of sample)
  python scripts/conviction_board.py --box       # settled shadow rows on the box; a row a frozen test could own is dropped before it is read (sealed.py)
  add --json PATH to keep the numbers.

Read-only. EXPLORATORY: a look back at the ask with the fee paid, no fills, no order, nothing routed. Core: research_desk/conviction.py.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
import io
import json
import os
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (REPO / "src", REPO / "scripts"):
    sys.path.insert(0, str(_p))

from prediction_market_bot.research_desk import conviction as cv  # noqa: E402

LAB = REPO / "12_EXPLORATORY"
MLB_KIND = {"winner": "winner", "spread_home": "run line", "spread_away": "run line", "team_home": "team total", "team_away": "team total"}


def _csv_gz(path: Path):
    with gzip.open(path, "rt") as fh:
        yield from csv.DictReader(fh)


def history(hours: str = "6") -> list:
    out = []
    for r in _csv_gz(LAB / "tree_refit_mlb" / "quotes.csv.gz"):
        if r["hrs"] == hours:
            out.append(cv.Candidate(r["date"], "MLB", MLB_KIND.get(r["kind"], "total"), r["game_pk"], r["ticker"], float(r["p_raw"]),
                                    float(r["bid"]), float(r["ask"]), float(r["y"])))
    for r in _csv_gz(LAB / "nba_arch_w109" / "applied_path_out_rows.csv.gz"):
        out.append(cv.Candidate(r["date"], "NBA", "winner", r["game_id"], "KXNBAGAME-" + r["game_id"], float(r["p_t3"]), float(r["bid"]), float(r["ask"]),
                                float(r["y"])))
    return out


def reason_history(band: str = "T3") -> list:
    """NBA game contracts with their out-of-sample reason score (12_EXPLORATORY/reason_score/oof_scores.csv.gz)."""
    path = LAB / "reason_score" / "oof_scores.csv.gz"
    out = []
    for r in _csv_gz(path) if path.exists() else ():
        if r["band"] == band:
            out.append(cv.Candidate(r["date"], "NBA", r["family"], r["game"], r["ticker"], (float(r["bid"]) + float(r["ask"])) / 2,
                                    float(r["bid"]), float(r["ask"]), float(r["y"]), float(r["score"])))
    return out


def report_score(cands: list, out: io.StringIO) -> dict:
    s = cv.slices(cv.score_board(cands))
    print(f"### Ranked by the reason score (NBA game contracts 60 min before tip, {len({c.game for c in cands})} games, out of sample)\n\n{HEAD}", file=out)
    for k, v in s.items():
        print(_line(k, v), file=out)
    print("\nThis score failed its held-out test (W177.2): the rank is shown to be read, not to be followed.\n", file=out)
    return s


def box(shadow: Path, nhl: Path, counts: Counter) -> list:
    """The first pre-start decision of each contract, one line held at a time."""
    from prediction_market_bot.decision_trees.evidence import weekly as W
    from prediction_market_bot.research_desk import replay as rp
    from prediction_market_bot.timeparse import parse_ts
    first: dict = {}
    files = [(p, False) for p in sorted(glob.glob(str(shadow / "settled" / "*.jsonl")))] + [(p, True) for p in sorted(glob.glob(str(nhl / "NHL_*.jsonl")))]
    for path, join in files:
        res = {}
        if join:
            for r in W._jl(str(nhl / "settled" / os.path.basename(path))) if (nhl / "settled" / os.path.basename(path)).exists() else ():
                res[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
        for r in W._jl(path):
            counts["rows read"] += 1
            try:
                start, ts = parse_ts(r["start_time_utc"]), parse_ts(r["ts_utc"])
                if not rp.unsealed(None, r["market_type"], start):
                    counts["held back: a frozen test could own it"] += 1
                    continue
                y = res.get((r.get("market_ticker"), r.get("run_id"))) if join else r.get("y")
                if y is None or ts >= start or r.get("excluded_from_judged_n") or r.get("season_phase") == "preseason":
                    counts["no result, preseason or after the start"] += 1
                    continue
                t = r["market_ticker"]
                if t in first and first[t][0] <= ts:
                    continue
                sport = str(r["sport"]).upper()
                fam = str(r["market_type"]).lower().replace(sport.lower() + "_", "", 1).replace("_", " ")
                counts["priced by " + str(r.get("model_id")).split("@")[0]] += 1
                game = t.split("-")[1]   # KXNBATOTAL-26NOV05AAABBB-200 -> 26NOV05AAABBB; game_key is a dated string whose first dash cut it to the month
                first[t] = (ts, cv.Candidate(start.strftime("%Y-%m-%d"), sport, fam, game, t, float(r["p_yes"]), float(r["yes_bid"]),
                                             float(r["yes_ask"]), float(y)))
            except (KeyError, TypeError, ValueError, IndexError):
                counts["row missing a field"] += 1
    return [c for _, c in first.values()]


def _c(v) -> str:
    return "n/a" if v is None or v != v else f"{100 * v:+.1f}c"


def _line(name: str, s: dict) -> str:
    if s["games"] < cv.MIN_GAMES:
        return f"| {name} | {s['n']} | {s['games']} | too few | | | | |"
    return (f"| {name} | {s['n']} | {s['games']} | {100 * s['hit']:.0f}% | {100 * s['price']:.0f}c | {_c(s['said'])} | {_c(s['net'])} [{_c(s['lo'])}, {_c(s['hi'])}] "
            f"| {100 * s['per_dollar']:+.0f}% |")


HEAD = "| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |\n|---|---|---|---|---|---|---|---|"


def report(cands: list, out: io.StringIO) -> dict:
    res = {"candidates": len(cands), "nights": len({c.night for c in cands})}
    p = lambda *a: print(*a, file=out)  # noqa: E731
    p(f"{len(cands)} contracts, {res['nights']} nights, {len({(c.sport, c.game) for c in cands})} games. One best bet a game competes for the list.\n")
    allb = cv.everything(cands)
    for label, trusted in (("raw gap", False), ("gap marked down by track record", True)):
        ranked, trust = cv.board(cands, trusted), cv.final_trust(cands)
        s = cv.slices(ranked)
        s["everything with a gap"] = cv.stat(allb)
        p(f"### Ranked by {label}\n\n{HEAD}")
        for k, v in s.items():
            p(_line(k, v))
        full = Counter(k.c.night for _, k in ranked)
        p(f"\nNights with a full list of {cv.LIST_SIZE}: {sum(v >= cv.LIST_SIZE for v in full.values())} of {res['nights']}. Nights with nothing on it: {res['nights'] - len(full)}.\n")
        res[label] = s
    p("### Track record: how much of our gap came true (1 = all of it, 0 = none, below 0 = the opposite happened)\n\n| | games | share [90%] |\n|---|---|---|")
    for key, (g, raw, lo, hi) in sorted(trust.items()):
        p(f"| {key[0]} {key[1]} | {g} | {raw:+.2f} [{lo:+.2f}, {hi:+.2f}] |")
    p("")
    res["track record"] = {" ".join(k): {"games": g, "share": raw, "lo": lo, "hi": hi} for k, (g, raw, lo, hi) in trust.items()}
    ranked = [k for _, k in cv.board(cands, False)]
    for title, picks, key in (("By market (every contract with a gap)", allb, cv.by_market), ("By what we paid (every contract with a gap)", allb, cv.by_price),
                              ("By how big we said the gap was (one bet a game)", ranked, cv.by_gap)):
        m = cv.matrix(picks, key, lambda k: "")
        p(f"### {title}\n\n{HEAD}")
        for (k, _), v in sorted(m.items()):
            p(_line(k, v))
        p("")
        res[title] = {k: v for (k, _), v in m.items()}
    m = cv.matrix(allb, cv.by_market, cv.by_price)
    names = [b[2] for b in cv.PRICE_BANDS]
    p("### Are we too timid? YES side, one row a contract: the market's price, ours, and how often it happened\n\n| | contracts | games | market | we said | happened |\n|---|---|---|---|---|---|")
    for sp in sorted({c.sport for c in cands}):
        for lo, hi, nm in cv.PRICE_BANDS:
            d = [c for c in cands if c.sport == sp and cv.valid(c) and lo <= (c.bid + c.ask) / 2 < hi]
            g = len({c.game for c in d})
            if g >= cv.MIN_GAMES:
                p(f"| {sp} {nm.split(' (')[0]} | {len(d)} | {g} | {sum((c.bid + c.ask) / 2 for c in d) / len(d):.0%} | {sum(c.p_yes for c in d) / len(d):.0%} | {sum(c.y for c in d) / len(d):.0%} |")
    p("")
    p("### The matrix: market by price, made per contract (games)\n\n| | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 1))
    for mk in sorted({a for a, _ in m}):
        cell = [m.get((mk, b)) for b in names]
        p(f"| {mk} | " + " | ".join("-" if not s else f"({s['games']})" if s["games"] < cv.MIN_GAMES else f"{_c(s['net'])} ({s['games']})" for s in cell) + " |")
    res["matrix"] = {f"{a} | {b}": v for (a, b), v in m.items()}
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--history", action="store_true")
    g.add_argument("--box", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    counts: Counter = Counter()
    cands = history() if a.history else box(REPO / "exp_output" / "PREGAME_SHADOW", REPO / "data" / "shadow" / "nhl", counts)
    out = io.StringIO()
    print("# Conviction board (EXPLORATORY, look back at the ask, no fills)\n", file=out)
    for k, v in counts.most_common():
        print(f"- {k}: {v}", file=out)
    if not cands:
        print("no usable rows", file=out)
        print(out.getvalue())
        return 1
    res = report(cands, out)
    scored = reason_history() if a.history else []
    if scored:
        res["reason score"] = report_score(scored, out)
    print(out.getvalue())
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
