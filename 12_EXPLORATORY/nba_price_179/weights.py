"""W179.1 step 3: margin and total weights, joint, leave one season out (rule: SPEC.md). Usage (repo root): PYTHONPATH=src:scripts python3 <this>"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[1]
PIECES = dict(form="nba_team_form", stakes="nba_season_stakes", value="nba_player_value")
JUDGE, SEED, DRAWS = (2023, 2024, 2025), 20261224, 4000


def table() -> pd.DataFrame:
    t = pd.read_csv(D / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    t["game_id"] = t.game_id.str.lstrip("0")
    for k, f in PIECES.items():
        s = pd.read_csv(D / f / "shift.csv.gz", dtype={"game_id": str})
        s["game_id"] = s.game_id.str.replace(r"\.0$", "", regex=True).str.lstrip("0")
        t = t.merge(s[["game_id", "shift_margin", "shift_total"]].rename(columns={"shift_margin": f"m_{k}", "shift_total": f"t_{k}"}), on="game_id", how="left")
    return t.fillna({f"{s}_{k}": 0.0 for s in "mt" for k in PIECES}).sort_values(["date", "game_id"]).reset_index(drop=True)


def boot(dates, x):
    """(mean, [lo, hi] 90%) of x, resampling dates."""
    v = pd.DataFrame(dict(d=np.asarray(dates), x=np.asarray(x, float))).groupby("d").x.agg(["sum", "count"]).to_numpy(float)
    i = np.random.default_rng(SEED).integers(0, len(v), (DRAWS, len(v)))
    q = v[i].sum(1)
    return float(np.mean(x)), np.quantile(q[:, 0] / q[:, 1], [.05, .95])


def fit(d: pd.DataFrame, cols: list, res: str) -> np.ndarray:
    return np.linalg.lstsq(d[cols].to_numpy(float), d[res].to_numpy(float), rcond=None)[0] if cols else np.zeros(0)


def joined(t: pd.DataFrame, cols: list, res: str) -> pd.Series:
    """Each season's shift from weights fitted on the other judge seasons (2025-26: on all three)."""
    out = pd.Series(0.0, index=t.index)
    for s in (2023, 2024, 2025, 2026):
        tr, te = t[(t.season < 2026) & (t.season != s)], t[t.season == s]
        out[te.index] = te[cols].to_numpy(float) @ fit(tr, cols, res)
    return out


def coef_intervals(tr: pd.DataFrame, cols: list, res: str) -> dict:
    """{col: (weight, [lo, hi])} over date resamples."""
    groups = [g.index.to_numpy() for _, g in tr.groupby("date")]
    rng = np.random.default_rng(SEED)
    bs = [fit(tr.loc[np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])], cols, res) for _ in range(1000)]
    q = np.quantile(np.array(bs), [.05, .95], axis=0)
    return {c: (float(b), q[:, i]) for i, (c, b) in enumerate(zip(cols, fit(tr, cols, res)))}


def main() -> None:
    t = table()
    t["res_m"], t["res_t"] = t.margin - t.eng_margin, t.total - t.eng_total
    judge, k = t.season.isin(JUDGE), t.kalshi_margin.notna()
    shipped, shifts = {}, {}
    for side, res in (("m", "res_m"), ("t", "res_t")):
        cols = [f"{side}_{p}" for p in PIECES]
        ci = coef_intervals(t[judge], cols, res)
        for c, (b, q) in ci.items():
            print(f"  all three {c}: weight {b:.3f} 90% [{q[0]:.3f}, {q[1]:.3f}]")
        kept = [c for c, (_, q) in ci.items() if q[0] > 0 or q[1] < 0]
        p = joined(t, kept, res)
        diff = (t[res] - p) ** 2 - t[res] ** 2
        mean, q = boot(t.date[judge], diff[judge])
        ok = bool(kept) and q[1] < 0
        w = dict(zip(kept, fit(t[judge], kept, res))) if ok else {}
        shipped[side] = {pc: round(float(w.get(f"{side}_{pc}", 0.0)), 3) for pc in PIECES}
        shifts[side] = p if ok else p * 0.0
        by = {int(s): round(float(v), 2) for s, v in diff.groupby(t.season).mean().items()}
        print(f"{res} kept {kept}: judge dMSE {mean:.2f} [{q[0]:.2f}, {q[1]:.2f}] {'PASS' if ok else 'FAIL'}; by season {by}; weights {shipped[side]}")
        for other in ([c] for c in cols):
            m2 = boot(t.date[judge], ((t[res] - joined(t, other, res)) ** 2 - t[res] ** 2)[judge])
            print(f"    tried alone {other[0]}: judge dMSE {m2[0]:.2f} [{m2[1][0]:.2f}, {m2[1][1]:.2f}]")
    # the totals sum, judged beside the sides: a team total is (total +/- margin) / 2
    for name, sign in (("home total", 1), ("away total", -1)):
        r = (t.res_t + sign * t.res_m) / 2
        s = (shifts["t"] + sign * shifts["m"]) / 2
        mean, q = boot(t.date[judge], ((r - s) ** 2 - r ** 2)[judge])
        print(f"{name}: judge dMSE {mean:.2f} [{q[0]:.2f}, {q[1]:.2f}]")
    rms = lambda x: float(np.sqrt(np.mean(np.asarray(x, float) ** 2)))
    print(f"ruler (896 games, margin, points RMS to Kalshi): before {rms((t.eng_margin - t.kalshi_margin)[k]):.3f}, after {rms((t.eng_margin + shifts['m'] - t.kalshi_margin)[k]):.3f}")
    print(f"2025-26 printed only: RMSE margin {rms(t.res_m[k]):.3f} -> {rms((t.res_m - shifts['m'])[k]):.3f} (Kalshi {rms((t.margin - t.kalshi_margin)[k]):.3f});"
          f" total {rms(t.res_t[t.season == 2026]):.3f} -> {rms((t.res_t - shifts['t'])[t.season == 2026]):.3f}")


if __name__ == "__main__":
    main()
