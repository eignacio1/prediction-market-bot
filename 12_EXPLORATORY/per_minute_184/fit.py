"""W184.4: the ceiling, the form weights and the step-3 terms, all on 2021-22 to 2023-24. Writes FIT.json.
PYTHONPATH=src python fit.py <NBA_EVENTS raw> <180.1 rows180.pkl>"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import shot_volume as SV  # noqa: E402
from prediction_market_bot.nba_engine import shrunk_means as S  # noqa: E402

STATS = SV.STATS
FIT = (2022, 2023, 2024)          # season = its end year
KS = (50, 100, 200, 400)
COL = {"points": "points", "rebounds": "rebounds_total", "assists": "assists", "threes": "three_pointers_made"}
OPP = {"points": "o_points", "rebounds": "o_rebounds", "assists": "o_assists", "threes": "o_threes"}


def minutes(x) -> float:
    a = str(x).split(":")
    try:
        return int(a[0]) + (float(a[1]) / 60 if len(a) > 1 else 0.0)
    except ValueError:
        return 0.0


def box(raw: Path, seasons) -> pd.DataFrame:
    """Player-games (every game type the scored rows hold, minutes > 0) with date, position and the four opportunity columns."""
    out = []
    for s in seasons:
        b = pd.read_parquet(raw / "player_box" / f"player_box_{s}.parquet")
        sch = pd.read_parquet(raw / "schedule" / f"schedule_{s}.parquet", columns=["game_id", "game_date"])
        date = dict(zip(sch.game_id.astype(str).str.lstrip("0"), sch.game_date.astype(str).str[:10]))
        b = b[b.season_type_id.astype(str).isin(["2", "4", "5", "6"])].assign(season=s)     # 5, 6: play-in and cup final, both scored rows
        b["date"] = b.game_id.astype(str).str.lstrip("0").map(date)
        out.append(b)
    b = pd.concat(out, ignore_index=True)
    b["min"] = b.minutes.map(minutes)
    b = b[(b["min"] > 0) & b.date.notna()].copy()
    for c in ("field_goals_attempted", "field_goals_made", "free_throws_attempted", "three_pointers_attempted", *COL.values()):
        b[c] = pd.to_numeric(b[c], errors="coerce").fillna(0.0).astype(float)
    b["miss"] = b.field_goals_attempted - b.field_goals_made
    game_miss = b.groupby("game_id").miss.transform("sum")
    team_fga = b.groupby(["game_id", "team_id"]).field_goals_attempted.transform("sum")
    b["o_points"] = b.field_goals_attempted + 0.44 * b.free_throws_attempted
    b["o_threes"] = b.three_pointers_attempted
    b["o_rebounds"] = game_miss * b["min"] / 48
    b["o_assists"] = (team_fga - b.field_goals_attempted).clip(lower=0) * b["min"] / 48
    return b.sort_values(["season", "date", "game_id", "team_id"]).reset_index(drop=True)


def walk(b: pd.DataFrame) -> pd.DataFrame:
    """Adds, from earlier games only: the v2 shrunk rate per stat, and d5/d10 of opportunity at each K."""
    totals = {}
    for s, g in b.groupby("season"):
        t = g.groupby("person_id").agg(min=("min", "sum"), games=("game_id", "size"), points=("points", "sum"),
                                       rebounds=("rebounds_total", "sum"), assists=("assists", "sum"),
                                       threes=("three_pointers_made", "sum"))
        totals[s] = t.to_dict("index")
    n = len(b)
    rate = {s: np.full(n, np.nan) for s in STATS}
    d = {(s, k, w): np.zeros(n) for s in STATS for k in KS for w in SV.WINDOWS}
    lg_cache = {}
    team_hist = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])     # minutes, then the four totals
    hist = collections.defaultdict(list)
    cols = [b[c].to_numpy() for c in ("season", "team_id", "person_id", "min", *COL.values(), *OPP.values())]
    for i, row in enumerate(zip(*cols)):
        season, team, pid, m = row[:4]
        made, opp = row[4:8], row[8:12]
        prev = totals.get(season - 1, {})
        if season not in lg_cache:
            lg_cache[season] = S.league_band_rates(prev) if prev else {}
        league = lg_cache[season]
        th = team_hist[(season, team, pid)]
        h = hist[(season, pid)]
        if league and h:
            pv = prev.get(pid)
            M = th[0]
            played = pv["min"] / pv["games"] if pv and pv["games"] else (M / max(len(h), 1))
            lg = league.get(S.band(played)) or {k: float(np.mean([v[k] for v in league.values()])) for k in STATS}
            for j, s in enumerate(STATS):
                rate[s][i] = S.shrunk_rate(M, th[1 + j] / M if M > 0 else 0.0, S.K[s], S.prior_rate(pv, s, lg[s]))
        for j, s in enumerate(STATS):
            pairs = [(x[0], x[1][j]) for x in h]
            for k in KS:
                d[(s, k, 5)][i], d[(s, k, 10)][i] = SV.deviations(pairs, k)
        th[0] += m
        for j in range(4):
            th[1 + j] += made[j]
        h.append((m, opp))
    for s in STATS:
        b[f"rate_{s}"] = rate[s]
    return pd.concat([b, pd.DataFrame({f"d{w}_{s}_{k}": v for (s, k, w), v in d.items()})], axis=1)


def solve(y, base, x) -> np.ndarray:
    """Least squares of y - base on base * x, weighted by 1/base (count data)."""
    w = 1 / np.sqrt(np.maximum(base, 0.2))
    return np.linalg.lstsq((base[:, None] * x) * w[:, None], (y - base) * w, rcond=None)[0]


def form_fit(d: pd.DataFrame, s: str, k: int, seasons) -> np.ndarray:
    t = d[d.season.isin(seasons) & d[f"rate_{s}"].notna()]
    base = np.maximum((t[f"rate_{s}"] * t["min"]).to_numpy(), 0.05)
    return solve(t[COL[s]].to_numpy(), base, t[[f"d5_{s}_{k}", f"d10_{s}_{k}"]].to_numpy())


def form_mean(t: pd.DataFrame, s: str, k: int, ab) -> tuple:
    base = np.maximum((t[f"rate_{s}"] * t["min"]).to_numpy(), 0.05)
    f = np.clip(1 + ab[0] * t[f"d5_{s}_{k}"].to_numpy() + ab[1] * t[f"d10_{s}_{k}"].to_numpy(), SV.LO, SV.HI)
    return base, base * f


def clustered(diff: np.ndarray, game) -> dict:
    """Mean of a per-row difference with a standard error clustered by game, and its 95% interval."""
    s = pd.Series(diff).groupby(np.asarray(game)).agg(["sum", "size"])
    mean = float(diff.mean())
    se = float(np.sqrt(((s["sum"] - mean * s["size"]) ** 2).sum()) / len(diff))
    return {"mean": round(mean, 4), "lo": round(mean - 1.96 * se, 4), "hi": round(mean + 1.96 * se, 4), "n": int(len(diff)),
            "games": int(len(s))}


def ceiling(d: pd.DataFrame, rows: pd.DataFrame) -> dict:
    """2023-24 scored rows: squared miss of v2 rate x expected minutes, then with real minutes, then with real opportunity too."""
    j = rows[rows.season == 2024].copy()
    j["g"] = j.game.astype(str).str.lstrip("0")
    t = d[d.season == 2024].copy()
    t["g"] = t.game_id.astype(str).str.lstrip("0")
    m = j[["g", "player", "min_if"] + [f"rate_{s}" for s in STATS]].merge(
        t[["g", "person_id", "min"] + [COL[s] for s in STATS] + [OPP[s] for s in STATS]], left_on=["g", "player"],
        right_on=["g", "person_id"])
    fit = d[d.season.isin((2022, 2023))]
    out = {"rows": int(len(m))}
    for s in STATS:
        r = m[f"rate_{s}"].to_numpy()
        y = m[COL[s]].to_numpy()
        a = float(((y - r * m.min_if) ** 2).mean())
        b = float(((y - r * m["min"]) ** 2).mean())
        # conversion per opportunity, this player's own, shrunk to the league's by 100 opportunities
        lg = fit[COL[s]].sum() / fit[OPP[s]].sum()
        t2 = t.sort_values(["date"])
        k = t2.groupby("person_id")
        made = k[COL[s]].cumsum() - t2[COL[s]]
        tried = k[OPP[s]].cumsum() - t2[OPP[s]]
        conv = pd.Series((made + 100 * lg) / (tried + 100), index=t2.index)
        cv = dict(zip(zip(t2.g, t2.person_id), conv))
        c_hat = np.array([cv[(g, p)] for g, p in zip(m.g, m.person_id)])
        c = float(((y - c_hat * m[OPP[s]]) ** 2).mean())
        out[s] = {"miss_sq": round(a, 3), "minutes_share": round((a - b) / a, 3), "tries_share": round((b - c) / a, 3),
                  "makes_share": round(c / a, 3)}
    return out


def main(raw: Path, rows_path: Path) -> None:
    b = box(raw, (2021,) + FIT)
    d = walk(b)
    rows = pd.read_pickle(rows_path)
    out = {"ceiling_2023_24": ceiling(d, rows), "form": {}, "coef": {}}
    held = d[d.season == 2024]
    for s in STATS:
        tried = {}
        for k in KS:
            t = held[held[f"rate_{s}"].notna()]
            base, mean = form_mean(t, s, k, form_fit(d, s, k, (2022, 2023)))
            y = t[COL[s]].to_numpy()
            tried[k] = clustered((y - mean) ** 2 - (y - base) ** 2, t.game_id)
        k = min(tried, key=lambda k: tried[k]["mean"])
        ab = form_fit(d, s, k, FIT)
        out["form"][s] = {"held_2023_24_by_k": tried, "k": k, "kept": tried[k]["mean"] < 0}
        if tried[k]["mean"] < 0:
            out["coef"][s] = {"k": k, "a": round(float(ab[0]), 4), "b": round(float(ab[1]), 4)}
    safe_out(HERE / "FIT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
