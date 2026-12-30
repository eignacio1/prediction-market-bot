"""W186.3 step 5: the declared rule against PM_NBA_TRIES alone, run once. SPEC.md has the construction.
python judge.py <rows180.pkl> (reads _raw/walk_*.pkl, 182.1's quotes). Writes JUDGE.txt."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent / "nba_props_tree_182"), str(HERE.parent), str(ROOT / "src")]
import build as Q  # noqa: E402
import diag  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import player_form as FORM  # noqa: E402
from prediction_market_bot.nba_engine import props_v2 as V  # noqa: E402
from prediction_market_bot.nba_engine import shot_volume as SV  # noqa: E402

S = diag.STATS
C = json.loads((ROOT / "data" / "reference" / "nba_props_v2_2025_26.json").read_text())
MARKS = (20, 25, 30)


def trim(m):
    return 1 - diag.BLOW_K * diag.BLOW_MEAN * np.clip((m - 20) / 12, -1, 1)


def load(rows180: Path, no_report: bool = False) -> pd.DataFrame:
    """One row a player-game: the price's inputs with the walk's season, usage, form and opponent terms."""
    w = pd.concat([pd.read_pickle(p) for p in sorted((HERE / "_raw").glob("walk_2024_*.pkl"))])
    a = pd.read_pickle(rows180)
    cols = ["game", "player", "sd_min", "min_if"] + [f"{p}_{s}" for p in ("rate", "xopp", "inc", "v2") for s in S]
    a = a[cols].rename(columns={"game": "game_id", "player": "person_id", "min_if": "min_rep",
                                **{f"rate_{s}": f"r_{s}" for s in S}})
    d = w.merge(a, on=["game_id", "person_id"], how="inner", validate="one_to_one")
    if no_report:
        d["min_rep"] = d.min_if
    d["settled"] = (d.games >= FORM.GAMES) & (d.usg >= SV.STAR_USG) & (d.u_min >= SV.STAR_MIN)
    gap = d.l5_pts - d.savg_points
    d["stretch"] = np.where(d.games < diag.GAMES, "early", np.where(gap <= -diag.EDGE, "cold",
                            np.where(gap >= diag.EDGE, "hot", "level")))
    d["min_rule"] = d.min_rep + np.where(d.settled, FORM.BACK * np.maximum(d.s_min - d.min_rep, 0), 0)
    for s in S:
        form, held = d[f"form_{s}"], np.where(d.settled, np.maximum(d[f"form_{s}"], 0), d[f"form_{s}"])
        for name, m, f in (("tries", d.min_rep, form), ("rule", d.min_rule, held)):
            price = np.maximum(d[f"r_{s}"] * m * np.exp(C["b_b"][s] * d[f"xopp_{s}"]) + d[f"inc_{s}"], V.MU_FLOOR)
            d[f"{name}_{s}"] = np.maximum(price * np.clip(1 + f + d[f"opp2_{s}"], SV.LO, SV.HI), V.MU_FLOOR)
        d[f"tries_board_{s}"] = d[f"tries_{s}"] * trim(d.min_rep)
        d[f"rule_board_{s}"] = d[f"rule_{s}"]                       # the trim centred: the minutes the prop is priced on
        d[f"rule_trim_{s}"] = d[f"rule_{s}"] * trim(d.min_rule)
    return d


def shifts() -> dict:
    """M2 beside the rule: TRIES' bias by (settled, stretch) on the fit seasons."""
    d = diag.labels(pd.read_pickle(HERE / "_raw" / "walk_2022_2023.pkl"))
    out = {}
    for s in S:
        m = np.maximum(d[f"rate_{s}"] * d.min_if, V.MU_FLOOR) * d[f"x1_{s}"] * np.clip(1 + d[f"form_{s}"] + d[f"opp2_{s}"], SV.LO, SV.HI)
        out[s] = (m - d[f"y_{s}"]).groupby([d.star == "star", d.stretch]).mean().to_dict()
    return out


def clustered(diff: np.ndarray, game: np.ndarray) -> tuple:
    """Mean paired difference and its 90% interval, games as clusters."""
    n, mu = len(diff), float(diff.mean())
    by = pd.Series(diff - mu).groupby(game).sum().to_numpy()
    half = 1.645 * float(np.sqrt((by ** 2).sum() * len(by) / (len(by) - 1))) / n
    return mu, mu - half, mu + half


def groups(d):
    cold = d.stretch == "cold"
    return (("all", np.ones(len(d), bool)), ("stars", d.settled.to_numpy()), ("stars cold", (d.settled & cold).to_numpy()),
            ("stars hot", (d.settled & (d.stretch == "hot")).to_numpy()), ("stars level", (d.settled & (d.stretch == "level")).to_numpy()))


def squared(d, new: str, old: str, out: list, extra: tuple = ()) -> None:
    out.append(f"  {'group':12}{'stat':9}{'n':>7}{old:>12}{new:>12}{'diff':>9}{'90% interval':>22}" + "".join(f"{e:>12}" for e in extra))
    for name, m in groups(d):
        x = d[m]
        for s in S:
            y = x[f"y_{s}"].to_numpy()
            a, b = (x[f"{old}_{s}"].to_numpy() - y) ** 2, (x[f"{new}_{s}"].to_numpy() - y) ** 2
            mu, lo, hi = clustered(b - a, x.game_id.to_numpy())
            line = f"  {name:12}{s:9}{len(x):>7}{a.mean():>12.3f}{b.mean():>12.3f}{mu:>+9.3f}   [{lo:+8.3f}, {hi:+8.3f}]"
            out.append(line + "".join(f"{((x[f'{e}_{s}'] - x[f'y_{s}']) ** 2).mean():>12.3f}" for e in extra))


def chance(mu, rs, sd, minutes, n: int) -> np.ndarray:
    return np.array([V.at_least(a, V.size(rs, b, c), n) for a, b, c in zip(mu, sd, minutes)])


def tails(d, out: list) -> None:
    out.append("\n== settled players: chance of N+ points, mean said against how often it happened (percent)")
    ways = (("v2 price", "v2", d.min_rep), ("tries", "tries", d.min_rep), ("rule", "rule", d.min_rule),
            ("tries board", "tries_board", d.min_rep), ("rule board", "rule_board", d.min_rule))
    out.append(f"  {'group':12}{'mark':>5}{'n':>7}{'happened':>10}" + "".join(f"{w[0]:>13}" for w in ways))
    for name, m in groups(d)[1:]:
        for n in MARKS:
            line = f"  {name:12}{n:>4}+{int(m.sum()):>7}{100 * (d.y_points[m] >= n).mean():>10.1f}"
            for _, col, mins in ways:
                line += f"{100 * chance(d[f'{col}_points'][m], C['r']['points'], d.sd_min[m], mins[m], n).mean():>13.1f}"
            out.append(line)


def kalshi(d, out: list) -> None:
    q = Q.read()
    q = q[q.mid60.notna() & q.played & q.over.notna()]
    x = q.merge(d[d.season == 2026], left_on=["game", "player"], right_on=["game_id", "person_id"], how="inner", suffixes=("_q", ""))
    out.append(f"\n== 2025-26 quotes 60 minutes before tip (already seen): {len(x)} matched of {len(q)}")
    ways = (("v2 price", "v2", "min_rep"), ("tries", "tries", "min_rep"), ("rule", "rule", "min_rule"),
            ("tries board", "tries_board", "min_rep"), ("rule board", "rule_board", "min_rule"))
    probs = {name: np.array([V.at_least(mu, V.size(C["r"][s], sd, m), int(k + 0.5)) for mu, s, sd, m, k in
                             zip([x[f"{col}_{s}"].iat[i] for i, s in enumerate(x.stat)], x.stat, x.sd_min, x[mins], x.strike)])
             for name, col, mins in ways}
    out.append(f"  {'group':12}{'n':>7}{'':>3}mean |ours - Kalshi mid| in cents (squared miss against the result x1000)   Kalshi's own")
    for name, m in (("all", np.ones(len(x), bool)), ("stars", x.settled.to_numpy()),
                    ("stars cold", (x.settled & (x.stretch == "cold")).to_numpy())):
        line = f"  {name:12}{int(m.sum()):>7}   "
        for way, p in probs.items():
            line += f"{way}: {100 * np.abs(p - x.mid60)[m].mean():.2f} ({1000 * ((p - x.over) ** 2)[m].mean():.1f})  "
        out.append(line + f"| {1000 * ((x.mid60 - x.over) ** 2)[m].mean():.1f}")


def main(rows180: Path) -> None:
    d = load(rows180)
    lv = shifts()
    for s in S:
        d[f"shift_{s}"] = d[f"tries_{s}"] - [lv[s].get((bool(a), b), 0.0) for a, b in zip(d.settled, d.stretch)]
    j = d[d.season.isin((2024, 2025))].reset_index(drop=True)
    out = [f"matched player-games {len(d)}: {d.season.value_counts().sort_index().to_dict()}",
           f"judge (2023-24 + 2024-25): {len(j)} rows, settled {int(j.settled.sum())}, settled cold {int((j.settled & (j.stretch == 'cold')).sum())}"]
    out.append("\n== JUDGE, prop price: squared miss, rule against tries (beside: season average, level shift)")
    squared(j, "rule", "tries", out, ("savg", "shift"))
    out.append("\n== JUDGE, board: tries with the trim against the rule with the trim centred")
    squared(j, "rule_board", "tries_board", out)
    out.append("\n== step 4, one set of minutes: the rule with the trim against without (diff below zero favours one set)")
    squared(j, "rule_board", "rule_trim", out)
    for yr in (2024, 2025, 2026):
        out.append(f"\n== season ending {yr}{' (already seen)' if yr == 2026 else ''}: prop price")
        squared(d[d.season == yr].reset_index(drop=True), "rule", "tries", out)
    n = load(rows180, no_report=True)
    out.append("\n== beside: no-report minutes, 2023-24 + 2024-25, prop price")
    squared(n[n.season.isin((2024, 2025))].reset_index(drop=True), "rule", "tries", out)
    tails(j, out)
    kalshi(d, out)
    safe_out(HERE / "JUDGE.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
