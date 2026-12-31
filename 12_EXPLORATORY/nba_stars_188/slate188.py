"""W188.4 step 6: read the two arms night188.sh 4 wrote (12-28, bundle on, PM_NBA_SOLVE_POINTS off / on). Prints no market price.
usage: python slate188.py  -> SLATE.txt"""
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

N = HERE / "_raw" / "night4"


def load(arm):
    with open(N / arm / "rows.jsonl") as f:  # ledger-read-ok: this replay's own bounded output
        return {r["ticker"]: r for r in map(json.loads, f)}


def draws(arm):
    out = {}
    for f in (N / arm / "draws").rglob("*.npz"):
        for key in [f.stem]:
            out[key] = f
    return out


def main():
    a, b = load("off"), load("on")
    assert a.keys() == b.keys()
    side = lambda r: ((r.get("candidate_arms") or {}).get("model") or {}).get("side")  # noqa: E731
    n, moved, big, arms, flips, shape = (collections.Counter() for _ in range(6))
    for t, x in a.items():
        y, s = b[t], t.split("-")[0]
        n[s] += 1
        p, q = x.get("engine_p"), y.get("engine_p")
        if p is not None and q is not None:
            moved[s] += abs(p - q) >= 0.001
            big[s] += abs(p - q) >= 0.01
        arms[s] += x.get("arm") != y.get("arm")
        flips[s] += side(x) != side(y)
        u, v = x.get("prop_shape_p"), y.get("prop_shape_p")
        shape[s] += u is not None and v is not None and abs(u - v) >= 1e-9
    print(f"rows {len(a)}; engine price moved 0.1c+ {sum(moved.values())}, 1c+ {sum(big.values())}; arm changed {sum(arms.values())}; "
          f"model side changed {sum(flips.values())}; routed prop price moved {sum(shape.values())}")
    for s in sorted(n):
        print(f"  {s:22} rows {n[s]:4} moved {moved[s]:4} 1c+ {big[s]:4} arm changed {arms[s]:3} side changed {flips[s]:3}")

    print("\nrebounds / assists rows moved (should be none):",
          sum(moved[s] for s in moved if s.startswith(("KXNBAREB", "KXNBAAST"))))


def drawn_table():
    """Each man's drawn mean points in both stores, against the price stamped on the 'on' rows."""
    b = load("on")
    price = {}
    for t, r in b.items():
        v = (r.get("draws") or {}).get("minutes_priced_drawn")
        if t.startswith("KXNBAPTS-") and v is not None and len(v) == 5:
            price[t] = v
    games = {arm: {} for arm in ("off", "on")}
    for t in price:
        leg = L.parse_ticker(t, "yes")
        for arm in games:
            if leg.game_key not in games[arm]:
                games[arm][leg.game_key] = store.load(str(N / arm / "draws"), leg.game_key)
    out, seen = [], set()
    for t, v in price.items():
        leg = L.parse_ticker(t, "yes")
        who = t.split("-")[2]
        if who in seen:
            continue
        x, y = (P._player(games[arm][leg.game_key], leg) for arm in ("off", "on"))
        if x is None or y is None:
            continue
        seen.add(who)
        out.append((who, leg.game_key, v[2], float(np.mean(x)), float(np.mean(y)), int(v[4]), t))
    return out, games


def pairs_and_means():
    out, games = drawn_table()
    print(f"\ndrawn mean points against the price ({len(out)} men with a points market)")
    for flag, name in ((1, "teams with room"), (0, "full teams")):
        for label, floor in (("priced 20+", 20.0), ("all men", 0.0)):
            r = [o for o in out if o[5] == flag and o[2] >= floor]
            if r:
                d0, d1 = (np.array([o[i] - o[2] for o in r]) for i in (3, 4))
                print(f"  {name}, {label:10}: {len(r):3} men  drawn - priced today {d0.mean():+.2f}, new {d1.mean():+.2f}; "
                      f"largest gap new {np.abs(d1).max():.2f}")
    print("  priced 22+, one line each (priced / today / new, * = full team):")
    for o in sorted(out, key=lambda o: -o[2]):
        if o[2] >= 22:
            print(f"    {o[0]:16} {o[2]:5.2f} / {o[3]:5.2f} / {o[4]:5.2f}{'' if o[5] else ' *'}")

    # two-man points pairs from the game's own joint: every pair of men priced 15+ in one game, each at his "N+" rung nearest his priced mean
    b = load("on")
    rungs = collections.defaultdict(list)
    for t in b:
        if t.startswith("KXNBAPTS-"):
            rungs[t.split("-")[2]].append(t)
    moved, total, gaps = 0, 0, []
    for g in {o[1] for o in out}:
        stars = [o for o in out if o[1] == g and o[2] >= 15]
        pick = {o[0]: min(rungs[o[0]], key=lambda t: abs(int(t.rsplit("-", 1)[1]) - o[2])) for o in stars}
        for x, y in combinations(stars, 2):
            legs = [L.parse_ticker(pick[x[0]], "yes"), L.parse_ticker(pick[y[0]], "yes")]
            p0, p1 = (P.price_joint(games[arm][g], legs)["p_all"] for arm in ("off", "on"))
            if p0 is None or p1 is None:
                continue
            total += 1
            moved += abs(p1 - p0) >= 0.001
            gaps.append(p1 - p0)
    gaps = np.array(gaps)
    print(f"\ntwo-man points pairs from the game's own joint (both men priced 15+): {total}; moved 0.1c+ {moved}, 1c+ "
          f"{int((np.abs(gaps) >= 0.01).sum())}; mean change {100 * gaps.mean():+.2f}c, largest {100 * np.abs(gaps).max():.2f}c")
    print("the parlay_pairs price (tested links times market singles) reads no draw: 0 of its pairs move.")

    print("\nJokic by hand")
    for o in out:
        if "NJOKIC" in o[0]:
            leg = L.parse_ticker(o[6], "yes")
            for arm, i in (("off", 3), ("on", 4)):
                x = np.asarray(P._player(games[arm][o[1]], leg))
                print(f"  {arm:3}: priced {o[2]:.2f}, drawn mean {x.mean():.2f}, {'solved' if o[5] else 'full team'}; "
                      + "  ".join(f"{k}+ {100 * (x >= k).mean():.1f}%" for k in (20, 25, 30, 35)))
    a = load("off")
    for t in sorted((t for t in a if t.startswith("KXNBAPTS-") and "NJOKIC" in t), key=lambda t: int(t.rsplit("-", 1)[1])):
        r, s = a[t], b[t]
        print(f"  {t.rsplit('-', 1)[1]:>3}+ engine {r.get('engine_p')} -> {s.get('engine_p')}; routed {r.get('prop_shape_p')} -> {s.get('prop_shape_p')}")


if __name__ == "__main__":
    buf = io.StringIO()
    with redirect_stdout(buf):
        main()
        pairs_and_means()
    safe_out(HERE / "SLATE.txt").write_text(buf.getvalue())
    print(buf.getvalue())
