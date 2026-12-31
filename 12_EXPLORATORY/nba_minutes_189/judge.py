"""W189.4 step 5: 2025-26, opened once; 2026-27 to 12-27 is a check. python judge.py [--smoke] -> JUDGE.txt, RULE.json's "blind".
--smoke runs the same code on the fit season 2024-25 and writes nothing."""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from cause import load  # noqa: E402
from fit import FIT, S, apply, arm, by_game, errors, learn, scores  # noqa: E402
from prediction_market_bot.nba_engine import joint as J  # noqa: E402

MARKS = (20, 25, 30)
VARIANTS = (("B idle out", "idle", True), ("A idle out", "idle", False), ("B", "plain", True))
COMBOS = (("neither", False, False), ("solve", True, False), ("trim", False, True), ("solve + trim", True, True))


def context(d: pd.DataFrame) -> pd.DataFrame:
    """league_total and spread per team-game from earlier dates only (judge187.sides' construction)."""
    t = d.groupby(["gid", "team"], sort=False).agg(date=("date", "first"), pts=("team_pts", "first"), home=("home", "first")).reset_index()
    t["total"] = t.groupby("gid").pts.transform("sum")
    t["margin"] = 2 * t.pts - t.total
    t = t.sort_values(["date", "gid", "team"]).reset_index(drop=True)
    day = t.groupby("date").total.agg(["sum", "size"]).cumsum().shift()
    t["league_total"] = t.date.map(day["sum"] / day["size"]).fillna(228.0)
    g = t.groupby("team").margin
    t["rating"] = (g.cumsum() - t.margin) / (g.cumcount() + 10)
    other = t.groupby("gid").rating.transform("sum") - t.rating
    t["spread"] = t.rating - other + np.where(t.home.astype(bool), 2.5, -2.5)
    return d.merge(t[["gid", "team", "league_total", "spread"]], on=["gid", "team"], how="left").reset_index(drop=True)


def draws(x: pd.DataFrame, mins: str, means: str, solve: bool, trim: bool, n: int = 2000) -> pd.DataFrame:
    """simulate_team per team-game, every arm from the same seed: drawn mean of each stat, minutes, and P(points >= N)."""
    p = replace(J.params_for("base"), solve_points=solve, blow_center=trim)
    out = {c: np.empty(len(x)) for c in (*S, "minutes", *(f"p{m}" for m in MARKS))}
    cols = {s: x[f"{means}{s}"].to_numpy() for s in S}
    mpg, lt, sp = x[mins].to_numpy(), x.league_total.to_numpy(), x.spread.to_numpy()
    groups = x.groupby(["gid", "team"], sort=True).indices
    for k, key in enumerate(sorted(groups)):
        i = groups[key]
        roster = J.JointRoster(tuple(x.name.to_numpy()[i]), mpg[i].tolist(), {s: cols[s][i].tolist() for s in S},
                               float((lt[i[0]] + sp[i[0]]) / 2))
        rng = np.random.default_rng([189, k])
        margin = rng.normal(sp[i[0]], 13.5, n)
        total = rng.normal(lt[i[0]], 17.0, n)
        pts = np.maximum(np.rint((total + margin) / 2), 60).astype(int)
        dr = J.simulate_team(pts, np.abs(margin), roster, rng, p)
        for s in S:
            out[s][i] = dr.stat[s].mean(axis=0)
        out["minutes"][i] = dr.minutes.mean(axis=0)
        for m in MARKS:
            out[f"p{m}"][i] = (dr.stat["points"] >= m).mean(axis=0)
    return pd.DataFrame(out)


def through_draw(d: pd.DataFrame, rule: dict, out: list) -> None:
    y = apply(arm(d, "main"), rule, True)
    y = context(y)
    keep = y.played.to_numpy()
    star = keep & y.star.astype(bool).to_numpy()
    runs = {}
    for label, solve, trim in COMBOS:
        runs[f"today, {label}"] = draws(y, "m0", "mu0_", solve, trim)
        runs[f"rule, {label}"] = draws(y, "min1", "p_", solve, trim)
    real = {s: y[f"y_{s}"].to_numpy() for s in S} | {"minutes": y.m_real.to_numpy()}
    for who, m in (("all", keep), ("stars", star)):
        gid = y.gid.astype(str).to_numpy()[m]
        out.append(f"\n  through the draw, {who} ({int(m.sum())}): squared error; change from today (no rule, neither) [90% by game]; drawn - happened")
        for label, r in runs.items():
            line = f"    {label:20}"
            for k in ("points", "rebounds", "assists", "threes", "minutes"):
                e = (r[k].to_numpy() - real[k]) ** 2
                mu, lo, hi = by_game((e - (runs["today, neither"][k].to_numpy() - real[k]) ** 2)[m], gid)
                line += f"  {k} {e[m].mean():7.3f} {mu:+.3f} [{lo:+.3f},{hi:+.3f}] {(r[k].to_numpy() - real[k])[m].mean():+.2f}"
            out.append(line)
    for who, m in (("all", keep), ("stars", star)):
        gid = y.gid.astype(str).to_numpy()[m]
        for label, *_ in COMBOS:
            d = (runs[f"rule, {label}"].points.to_numpy() - real["points"]) ** 2 - (runs[f"today, {label}"].points.to_numpy() - real["points"]) ** 2
            mu, lo, hi = by_game(d[m], gid)
            out.append(f"    rule minus today, same switches ({label}), points, {who}: {mu:+.3f} [{lo:+.3f},{hi:+.3f}]")
    out.append("\n  stars, points (percent)  " + "  ".join(f"{n}+" for n in MARKS))
    out.append("    happened      " + "  ".join(f"{100 * (real['points'][star] >= n).mean():5.1f}" for n in MARKS))
    for label, r in runs.items():
        out.append(f"    {label:20}" + "  ".join(f"{100 * r[f'p{n}'].to_numpy()[star].mean():5.1f}" for n in MARKS))


if __name__ == "__main__":
    smoke = "--smoke" in sys.argv
    fit = load(FIT)
    rules = {"plain": learn(arm(fit, "main")), "idle": learn(arm(fit, "main"), True)}
    shipped = json.loads((HERE / "RULE.json").read_text())  # ledger-read-ok: fit.py's own table
    assert {int(k): v for k, v in shipped["named"].items()} == rules["idle"]["named"] and shipped["give"] == rules["idle"]["give"]
    out: list = []
    for season, title in ((2025, "smoke, 2024-25"),) if smoke else ((2026, "THE JUDGE, 2025-26"), (2027, "check, 2026-27 to 12-27")):
        d = load((season,))
        scores(d, rules, title, out, VARIANTS, ("main", "listed"))
        through_draw(d, rules["idle"], out)
        if season == 2026:
            x = arm(d, "listed")
            before, after = errors(x, False), errors(apply(x, rules["idle"], True), True)
            mu, lo, hi = by_game(after["points"] - before["points"], x[x.played].gid.astype(str).to_numpy())
            blind = bool(hi <= 0)
            out.append(f"\nblind: nobody removed, points all {mu:+.3f} [{lo:+.3f},{hi:+.3f}] -> {blind}")
            safe_out(HERE / "RULE.json").write_text(json.dumps({**shipped, "blind": blind}, indent=1) + "\n")
    if not smoke:
        safe_out(HERE / "JUDGE.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
