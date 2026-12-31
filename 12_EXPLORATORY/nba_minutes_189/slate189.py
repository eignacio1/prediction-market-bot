"""W189.4 step 6: 12-28, bundle on, PM_NBA_TEAM_MINUTES off / on. Two reads: the morning build (night189.sh 4) and the box's late
pass with the lineup feed (late189.sh), the only one of the two where a list names who is out. Prints no market price.
usage: python slate189.py  -> SLATE.txt"""
from __future__ import annotations

import collections
import io
import json
import sys
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.board_draws import legs as L, price as P, store  # noqa: E402

RAW = HERE / "_raw"
LATE = ("26DEC28GSWPHX", "26DEC28MINDEN")   # the two games the 12-28 lineup feed names


def load(d):
    with open(d / "rows.jsonl") as f:  # ledger-read-ok: this replay's own bounded output
        return {r["ticker"]: r for r in map(json.loads, f)}


def side(r):
    return ((r.get("candidate_arms") or {}).get("model") or {}).get("side")


def compare(label, root, only=None):
    a, b = load(root / "off"), load(root / "on")
    assert a.keys() == b.keys()
    n, moved, big, arms, flips, shape = (collections.Counter() for _ in range(6))
    worst = []
    for t, x in a.items():
        y, s = b[t], t.split("-")[0]
        if only and not any(g in t for g in only):
            continue
        n[s] += 1
        p, q = x.get("engine_p"), y.get("engine_p")
        if p is not None and q is not None:
            moved[s] += abs(p - q) >= 0.001
            big[s] += abs(p - q) >= 0.01
            worst.append((abs(p - q), t, p, q, side(x), side(y)))
        arms[s] += x.get("arm") != y.get("arm")
        flips[s] += side(x) != side(y)
        u, v = x.get("prop_shape_p"), y.get("prop_shape_p")
        shape[s] += u is not None and v is not None and abs(u - v) >= 1e-9
    print(f"\n== {label}: rows {sum(n.values())}; engine price moved 0.1c+ {sum(moved.values())}, 1c+ {sum(big.values())}; arm changed "
          f"{sum(arms.values())}; model side changed {sum(flips.values())}; routed prop price moved {sum(shape.values())}")
    for s in sorted(n):
        print(f"  {s:22} rows {n[s]:4} moved {moved[s]:4} 1c+ {big[s]:4} arm changed {arms[s]:3} side changed {flips[s]:3} routed moved {shape[s]:4}")
    return b, sorted(worst, reverse=True)


def pairs(rows):
    games = {arm: {g: store.load(str(RAW / "late" / arm / "draws"), "nba:" + g) for g in LATE} for arm in ("off", "on")}
    rungs, priced = collections.defaultdict(list), {}
    for t, r in rows.items():
        v = (r.get("draws") or {}).get("minutes_priced_drawn")
        if t.startswith("KXNBAPTS-") and any(g in t for g in LATE):
            who = t.split("-")[2]
            rungs[who].append(t)
            x = P._player(games["on"][t.split("-")[1]], L.parse_ticker(t, "yes"))
            if x is not None:
                priced[who] = (t.split("-")[1], float(np.mean(x)), v)
    print("\nmen priced 15+ (mean points drawn, off -> on; minutes on the row)")
    gaps = []
    for g in LATE:
        stars = sorted((w for w, o in priced.items() if o[0] == g and o[1] >= 15), key=lambda w: -priced[w][1])
        pick = {w: min(rungs[w], key=lambda t: abs(int(t.rsplit("-", 1)[1]) - priced[w][1])) for w in stars}
        for w in stars:
            x = P._player(games["off"][g], L.parse_ticker(pick[w], "yes"))
            print(f"  {g} {w:16} {float(np.mean(x)):5.2f} -> {priced[w][1]:5.2f}  minutes {priced[w][2]}")
        for u, v in combinations(stars, 2):
            legs = [L.parse_ticker(pick[u], "yes"), L.parse_ticker(pick[v], "yes")]
            p0, p1 = (P.price_joint(games[arm][g], legs)["p_all"] for arm in ("off", "on"))
            if p0 is not None and p1 is not None:
                gaps.append(p1 - p0)
    gaps = np.array(gaps)
    if len(gaps):
        print(f"\ntwo-man points pairs from the game's own joint: {len(gaps)}; moved 0.1c+ {int((np.abs(gaps) >= 0.001).sum())}, 1c+ "
              f"{int((np.abs(gaps) >= 0.01).sum())}; mean change {100 * gaps.mean():+.2f}c, largest {100 * np.abs(gaps).max():.2f}c")


def main():
    compare("morning build (no list names who is out: the rule is not applied)", RAW / "night4")
    rows, worst = compare("late pass, lineup feed, the two games it names", RAW / "late", LATE)
    stamp = next((r["draws"]["inputs_stamp"].get("team_minutes") for t, r in rows.items() if LATE[0] in t and r.get("draws")), None)
    print(f"\nstamp on {LATE[0]} rows [counted men's minutes, everyone else's, listed men not counted]: {stamp}")
    flips = [w for w in worst if w[4] != w[5]]
    print("\nlargest price moves (engine price of the row's own event, off -> on; model side):")
    for d, t, p, q, s, u in worst[:5]:
        print(f"  {t:52} {p:.3f} -> {q:.3f}  {s} -> {u}")
    print(f"\nrows whose model side changed, largest five of {len(flips)}:")
    for d, t, p, q, s, u in flips[:5]:
        print(f"  {t:52} {p:.3f} -> {q:.3f}  {s} -> {u}")
    pairs(rows)


if __name__ == "__main__":
    buf = io.StringIO()
    with redirect_stdout(buf):
        main()
    safe_out(HERE / "SLATE.txt").write_text(buf.getvalue())
    print(buf.getvalue())
