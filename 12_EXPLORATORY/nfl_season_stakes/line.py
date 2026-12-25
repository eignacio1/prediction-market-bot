"""W178.6 step 4 (descriptive): how far the sportsbook line had moved from what earlier lines implied, and what was left.
Run after fit.py: PYTHONPATH=src:12_EXPLORATORY/nfl_season_stakes python3 12_EXPLORATORY/nfl_season_stakes/line.py"""
import numpy as np
import pandas as pd

from fit import B, HERE, SEASONS, SEED, SS, cluster_bootstrap, safe_out, schedule

RIDGE = 1.0


def fit_ratings(g: pd.DataFrame, column: str, sign: float):
    """spread: home - away + field. total: home + away + field. Ridge on the team terms."""
    teams = sorted(SS.DIV)
    x = np.zeros((len(g), len(teams) + 1))
    for i, r in enumerate(g.itertuples()):
        x[i, teams.index(SS.code(r.home_team))] += 1.0
        x[i, teams.index(SS.code(r.away_team))] += sign
        x[i, -1] = 1.0
    pen = np.eye(len(teams) + 1) * RIDGE
    pen[-1, -1] = 0.0
    y = g[column].to_numpy(float)
    base = 0.0 if sign < 0 else y.mean()
    w = np.linalg.solve(x.T @ x + pen, x.T @ (y - base))
    return lambda h, a: base + w[teams.index(h)] + sign * w[teams.index(a)] + w[-1]


def main() -> None:
    sched, ts = schedule(), pd.read_csv(HERE / "team_states.csv")
    rows = []
    for season in SEASONS:
        reg = sched[(sched.season == season) & (sched.game_type == "REG")]
        last = int(reg.week.max())
        for week in (last - 1, last):
            before = reg[reg.week < week]
            spread, total = fit_ratings(before, "spread_line", -1.0), fit_ratings(before, "total_line", 1.0)
            st = {r.team: r.state for r in ts[(ts.season == season) & (ts.week == week)].itertuples()}
            for r in reg[reg.week == week].itertuples():
                h, a = SS.code(r.home_team), SS.code(r.away_team)
                pred_s, pred_t = spread(h, a), total(h, a)
                for team, opp, sgn in ((h, a, 1.0), (a, h, -1.0)):
                    rows.append({"slot": "last" if week == last else "penultimate", "state": st[team], "game_id": r.game_id,
                                 "move": sgn * (r.spread_line - pred_s), "left": sgn * (r.result - r.spread_line),
                                 "total_move": r.total_line - pred_t, "total_left": r.total - r.total_line})
    d = pd.DataFrame(rows).dropna()
    out = ["W178.6 step 4: team-side points. move = closing line minus the line earlier closing lines implied; left = final result minus closing line.",
           "95% intervals, games resampled. Descriptive: no verdict is read from this table."]
    for (slot, state), g in d.groupby(["slot", "state"]):
        cells = []
        for col in ("move", "left", "total_move", "total_left"):
            m, lo, hi = cluster_bootstrap({k: list(v) for k, v in g.groupby("game_id")[col]}, b=B, seed=SEED)
            cells.append(f"{col} {m:+.1f} [{lo:+.1f}, {hi:+.1f}]")
        out.append(f"{slot:12s} {state:11s} n={len(g):3d}  " + "  ".join(cells))
    safe_out(HERE / "LINE.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
