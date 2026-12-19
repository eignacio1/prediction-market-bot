"""W166.4 STRETCH (NBA): same-player points x rebounds and points x threes. REPORT ONLY.

Event per player-game: (A >= a) and (B >= b) at each stat's MAIN rung (mid nearest .5). Realised y = yA * yB (the two settled rungs).
Columns, all priced to the SAME market marginals (mA, mB), so only the dependence differs:
  indep   mA * mB                         (the market's marginals, independent)
  joint   the engine's anchored draws, the 2x2 (A hit / B hit) cell masses rescaled (iterative proportional fitting) to the marginals (mA, mB):
          engine DEPENDENCE at the market's LEVEL (the two-stat extension of engine_rung; engine_rung itself tilts one marginal)
Only games in the test split (later dates), with engine draws for the player in both stats. Game-clustered 90% intervals, delta = first - second.
  python3 stretch_joint_nba.py [--out out/result_stretch_w166_4.json]
"""
import argparse, json, os, sys
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR, score_nba as SC  # noqa: E402

PAIRS = [("points", "rebounds"), ("points", "threes")]


def ipf_both(w, ia, ib, ma, mb, iters=50):
    """P(A and B) after rescaling the four cells' mass to the marginals (ma, mb). None if a cell the fit needs is empty."""
    cell = np.array([[float((w * (ia == i) * (ib == j)).sum()) for j in (0, 1)] for i in (0, 1)])
    if (cell <= 1e-12).any():
        return None
    ma, mb = min(max(ma, ppl.CLIP), 1 - ppl.CLIP), min(max(mb, ppl.CLIP), 1 - ppl.CLIP)
    t = cell / cell.sum()
    for _ in range(iters):
        t = t * (np.array([1 - ma, ma]) / t.sum(axis=1))[:, None]
        t = t * (np.array([1 - mb, mb]) / t.sum(axis=0))[None, :]
    return float(t[1, 1])


def build(recs, rows_split_cut):
    import engine_nba as EN
    eng = EN.Engine(); out = []
    for suf, rec in sorted(recs.items()):
        if rec["tip"] < rows_split_cut:
            continue
        lad = {s: {k: v for k, v in BR.ladders_of(rec, s).items() if len(v) >= 2} for s in ppl.SERIES["nba"]["props"]}
        by = {}
        for s, stat in SC.SERIES_STAT.items():
            for (side, player, st), rungs in lad.get(s, {}).items():
                by[(side, player, stat)] = ppl.pick_main(rungs)
        for A, B in PAIRS:
            keys = [(k[0], k[1]) for k in by if k[2] == A and (k[0], k[1], B) in by]
            if not keys:
                continue
            g, w, st = eng.columns(suf, BR._quotes(rec["main"]), rec["decision"])["engine"]
            if g is None or w is None:
                continue
            for side, player in keys:
                xa, xb = g.players.get((side, player, A)), g.players.get((side, player, B))
                if xa is None or xb is None:
                    continue
                ra, rb = by[(side, player, A)], by[(side, player, B)]
                j = ipf_both(np.asarray(w), (np.asarray(xa) >= ra["line"]).astype(int), (np.asarray(xb) >= rb["line"]).astype(int), ra["mid"], rb["mid"])
                if j is None:
                    continue
                out.append(dict(game=suf, pair=f"{A}x{B}", y=ra["y"] * rb["y"], indep=ra["mid"] * rb["mid"], joint=j))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(HERE, "out", "result_stretch_w166_4.json")); a = ap.parse_args()
    recs = SC.load_records(); rows, cov, cut = SC.build_rows(recs)
    rs = build(recs, cut)
    out = dict(cut_tip=cut, rows=len(rs))
    for pair in sorted({r["pair"] for r in rs}) + ["all"]:
        sub = [r for r in rs if pair == "all" or r["pair"] == pair]
        t = ppl.table(sub, ["indep", "joint"], [("joint", "indep")])
        t["realised_rate"] = float(np.mean([r["y"] for r in sub])); t["indep_mean"] = float(np.mean([r["indep"] for r in sub])); t["joint_mean"] = float(np.mean([r["joint"] for r in sub]))
        out[pair] = t
    json.dump(out, open(BR.safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
