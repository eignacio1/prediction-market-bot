"""W179.4 step 5: hold each season out, fit the low-total multiplier on the others, score it, then show one slate.
  PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/nfl_price_179/fit_s2.py <nflverse games.parquet>
Writes S2_FIT.md beside itself."""
from __future__ import annotations

import sys
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shape_test as ST  # noqa: E402
from _fence import safe_out  # noqa: E402

from prediction_market_bot.nfl_engine import board_v2 as B2  # noqa: E402
from prediction_market_bot.nfl_engine import shape_v4 as V4  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    every = ST.load(sys.argv[1])
    g = every[(every.season >= ST.FIRST) & (every.total_line < V4.LOW_TOTAL)].reset_index(drop=True)
    m, t, w = ST.support()
    base = [B2._tilt(w, m, t, float(r.spread_line), float(r.total_line))[0] for r in g.itertuples()]
    z2 = np.array([(r.home_score + r.away_score - p @ t) ** 2 / (p @ (t - p @ t) ** 2) for r, p in zip(g.itertuples(), base)])
    rows = []
    for season in sorted(g.season.unique()):
        held = (g.season == season).to_numpy()
        k = max(1.0, sqrt(float(z2[~held].mean())))
        before_t, after_t, before_m, after_m = [], [], [], []
        for i in np.flatnonzero(held):
            r = g.iloc[i]
            p = base[i]
            q = V4.widen_total(p, m, t, float(r.spread_line), float(r.total_line), k)
            yt, ym = float(r.home_score + r.away_score), float(r.home_score - r.away_score)
            before_t.append(ST.rps(t, p, yt, 0, 140)); after_t.append(ST.rps(t, q, yt, 0, 140))
            before_m.append(ST.rps(m, p, ym, -80, 80)); after_m.append(ST.rps(m, q, ym, -80, 80))
        rows.append({"season": int(season), "n": int(held.sum()), "D": float(z2[held].mean()), "k": k,
                     "t0": float(np.sum(before_t)), "t1": float(np.sum(after_t)),
                     "m0": float(np.sum(before_m)), "m1": float(np.sum(after_m))})
    f = pd.DataFrame(rows)
    n = f.n.sum()
    better = int((f.t1 < f.t0).sum())
    keep = bool(f.t1.sum() < f.t0.sum() and better >= 6)
    lines = [f"# The low-total fix, each season held out ({n} games with a total under {V4.LOW_TOTAL:g})", "",
             "RPS is the score of the whole distribution; lower is better.", "",
             "| season held out | games | D that season | multiplier fitted on the others | total RPS before | after |", "|---|---|---|---|---|---|"]
    lines += [f"| {r.season} | {r.n} | {r.D:.2f} | {r.k:.3f} | {r.t0 / r.n:.3f} | {r.t1 / r.n:.3f} |" for r in f.itertuples()]
    lines += ["", f"Total RPS over all held-out games: {f.t0.sum() / n:.4f} before, {f.t1.sum() / n:.4f} after "
                  f"({(f.t1.sum() / f.t0.sum() - 1):+.2%}). Better in {better} of {len(f)} seasons.",
              f"Margin RPS (not the target): {f.m0.sum() / n:.4f} before, {f.m1.sum() / n:.4f} after.",
              f"Rule in SPEC.md (better overall and in at least 6 seasons): **{'KEPT' if keep else 'NOT KEPT'}**.",
              f"Multiplier on all {n} games: {sqrt(float(z2.mean())):.3f}; shape_v4 uses {V4.LOW_TOTAL_MULT}."]

    sched = pd.read_csv(Path("src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv"))  # ledger-read-ok: committed schedule
    low = sched[(sched.season == 2026) & (sched.total_line < V4.LOW_TOTAL)]
    if low.empty:
        low = sched[(sched.season == 2025) & (sched.total_line < V4.LOW_TOTAL)]
    season, week = low.season.iloc[-1], low.week.value_counts().idxmax()
    slate = low[(low.season == season) & (low.week == week)].head(2)
    lines += ["", f"## Alternate lines and team totals, {season} week {week} (lines only, no scores)", "",
              "| game | line | chance before | after |", "|---|---|---|---|"]
    shape_lines = []
    for r in slate.itertuples():
        line, total = float(r.spread_line), float(r.total_line)
        p = B2._tilt(w, m, t, line, total)[0]
        q = V4.widen_total(p, m, t, line, total, V4.shape_for(total).total_sd_mult)
        fav, sign = (r.home, 1.0) if line >= 0 else (r.away, -1.0)
        fm = sign * m
        pts = (t + fm) / 2, (t - fm) / 2
        dog = r.away if line >= 0 else r.home
        half = np.floor(total) + 0.5
        picks = [(f"{fav} wins by more than 9.5", fm > 9.5), (f"total over {half - 7:g}", t > half - 7),
                 (f"total over {half + 7:g}", t > half + 7), (f"{fav} team total over 24.5", pts[0] > 24.5),
                 (f"{dog} team total over 10.5", pts[1] > 10.5)]
        game = f"{r.away} at {r.home} ({abs(line):g} {fav}, {total:g})"
        lines += [f"| {game} | {name} | {p[mask].sum():.1%} | {q[mask].sum():.1%} |" for name, mask in picks]
        a, b = V4.moments(p, m, t), V4.moments(q, m, t)
        shape_lines.append(f"- {game}: total sd {a['sd_total']:.1f} to {b['sd_total']:.1f}, margin sd {a['sd_margin']:.1f} to "
                           f"{b['sd_margin']:.1f}, correlation of the two teams' points {a['corr']:+.2f} to {b['corr']:+.2f}.")
    lines += [""] + shape_lines
    safe_out(HERE / "S2_FIT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
