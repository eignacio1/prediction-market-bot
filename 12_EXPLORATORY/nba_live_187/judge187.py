"""W187.1 step 3: today's draw (trim as is) against the new one (trim centred; threes with three_floor), run once. SPEC.md has
the construction. python judge187.py <NBA_EVENTS raw> (reads _raw/walk_*.pkl, _raw/season2027/). Writes JUDGE.txt."""
from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "nba_form_186"), str(HERE)]
from _fence import safe_out  # noqa: E402
import walk  # noqa: E402
from prediction_market_bot.nba_engine import joint as J  # noqa: E402

S = J.STATS
MARKS = (20, 25, 30)
ARMS = {"today": dict(blow_center=False, three_floor=False), "new": dict(blow_center=True, three_floor=True)}


def price(d, s: str):
    """The TRIES price with no injury report: shrunk rate x expected minutes x opponent, times form and the second opponent."""
    base = np.maximum(getattr(d, f"rate_{s}") * d.min_if, 0.05)
    return base * getattr(d, f"x1_{s}") * np.clip(1 + getattr(d, f"form_{s}") + getattr(d, f"opp2_{s}"), 0.85, 1.15)


def sides(raw: Path, season: int) -> pd.DataFrame:
    """One row a player: game, team, home flag, team points; and the proxy spread and league mean total, earlier dates only."""
    b = pd.read_parquet(raw / "player_box" / f"player_box_{season}.parquet", columns=["game_id", "person_id", "team_id", "points"])
    s = pd.read_parquet(raw / "schedule" / f"schedule_{season}.parquet", columns=["game_id", "game_date", "home_team_id"])
    b["game_id"], s["game_id"] = b.game_id.astype(str), s.game_id.astype(str)
    b["points"] = pd.to_numeric(b.points, errors="coerce").fillna(0.0)
    t = b.groupby(["game_id", "team_id"]).points.sum().rename("team_pts").reset_index().merge(s, on="game_id")
    t["total"] = t.groupby("game_id").team_pts.transform("sum")
    t["margin"] = 2 * t.team_pts - t.total
    t["date"] = t.game_date.astype(str).str[:10]
    t = t.sort_values(["date", "game_id", "team_id"]).reset_index(drop=True)
    by_day = t.groupby("date").total.agg(["sum", "size"]).cumsum().shift()
    t["league_total"] = t.date.map(by_day["sum"] / by_day["size"]).fillna(228.0)
    g = t.groupby("team_id").margin
    t["rating"] = (g.cumsum() - t.margin) / (g.cumcount() + 10)
    other = t.groupby("game_id").rating.transform("sum") - t.rating
    t["spread"] = t.rating - other + np.where(t.team_id == t.home_team_id, 2.5, -2.5)
    return b[["game_id", "person_id", "team_id"]].merge(
        t[["game_id", "team_id", "team_pts", "league_total", "spread"]], on=["game_id", "team_id"])


def draws(d: pd.DataFrame, n: int = 4000) -> pd.DataFrame:
    """simulate_team per team-game, both arms from the same seed: mean of each stat and the chance of N+ points."""
    base = J.params_for("base")
    out = []
    for i, (_, g) in enumerate(d.groupby(["game_id", "team_id"], sort=True)):
        mean = (g.league_total.iat[0] + g.spread.iat[0]) / 2
        roster = J.JointRoster(tuple(g.person_id), list(g.min_if), {s: list(g[f"price_{s}"]) for s in S}, float(mean))
        row = {"index": g.index}
        for arm, sw in ARMS.items():
            rng = np.random.default_rng([187, i])
            margin = rng.normal(g.spread.iat[0], 13.5, n)
            total = rng.normal(g.league_total.iat[0], 17.0, n)
            pts = np.maximum(np.rint((total + margin) / 2), 60).astype(int)
            dr = J.simulate_team(pts, np.abs(margin), roster, rng, replace(base, **sw))
            row.update({f"{arm}_{s}": dr.stat[s].mean(axis=0) for s in S})
            row.update({f"{arm}_p{m}": (dr.stat["points"] >= m).mean(axis=0) for m in MARKS})
            row[f"{arm}_min"] = dr.minutes.mean(axis=0)
        out.append(pd.DataFrame(row))
    return d.join(pd.concat(out).set_index("index"))


def clustered(diff: np.ndarray, game: np.ndarray) -> tuple:
    n, mu = len(diff), float(diff.mean())
    by = pd.Series(diff - mu).groupby(game).sum().to_numpy()
    half = 1.645 * float(np.sqrt((by ** 2).sum() * len(by) / (len(by) - 1))) / n
    return mu, mu - half, mu + half


def load(walked: pd.DataFrame, raw: Path, season: int) -> pd.DataFrame:
    d = walked[walked.season == season].copy()
    d["game_id"] = d.game_id.astype(str)
    d = d.merge(sides(raw, season), on=["game_id", "person_id"], how="inner", validate="one_to_one").reset_index(drop=True)
    for s in S:
        d[f"price_{s}"] = price(d, s)
    d["star"] = (d.games >= 8) & (d.usg >= 24) & (d.u_min >= 24)
    return d


def table(d: pd.DataFrame, title: str, out: list) -> None:
    out.append(f"\n== {title}: {len(d)} player-games, {d.game_id.nunique()} games, stars {int(d.star.sum())}")
    out.append(f"  {'group':7}{'stat':9}{'today':>9}{'new':>9}{'change':>9}{'90% by game':>20}   said - happened: today / new / price")
    for name, m in (("all", np.ones(len(d), bool)), ("stars", d.star.to_numpy())):
        x = d[m]
        for s in S:
            y = x[f"y_{s}"].to_numpy()
            a, b = (x[f"today_{s}"] - y) ** 2, (x[f"new_{s}"] - y) ** 2
            mu, lo, hi = clustered((b - a).to_numpy(), x.game_id.to_numpy())
            out.append(f"  {name:7}{s:9}{a.mean():>9.3f}{b.mean():>9.3f}{mu:>+9.3f}  [{lo:+7.3f}, {hi:+7.3f}]   "
                       + " / ".join(f"{(x[f'{c}_{s}'] - y).mean():+.2f}" for c in ("today", "new", "price")))
    x = d[d.star]
    out.append(f"  stars' minutes drawn - priced: today {(x.today_min - x.min_if).mean():+.2f}, new {(x.new_min - x.min_if).mean():+.2f}"
               f"; priced - played {(x.min_if - x['min']).mean():+.2f}")
    for n in MARKS:
        out.append(f"  stars {n}+ points (percent): happened {100 * (x.y_points >= n).mean():.1f}, today "
                   f"{100 * x[f'today_p{n}'].mean():.1f}, new {100 * x[f'new_p{n}'].mean():.1f}")


if __name__ == "__main__":
    raw = Path(sys.argv[1])
    new_raw = HERE / "_raw" / "season2027"
    now = load(walk.build(new_raw, (2027,)), new_raw, 2027)
    old = pd.read_pickle(HERE / "_raw" / "walk_2024_2025_2026.pkl")
    out = []
    table(draws(now), "THE JUDGE, 2026-27 to 12-27", out)
    for season in (2024, 2025):
        table(draws(load(old, raw, season)), f"beside, season ending {season} (fit)", out)
    safe_out(HERE / "JUDGE.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
