"""W180.1 steps 3-4: player worth (and the same ridge on team names), walked forward, judged once. Rule: SPEC.md.
Run from the repo root after walk.py: team.py. Writes TEAM.json and team_games.csv.gz."""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent / "nba_price_179"))
import gap as G  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

JUDGE, SEED, DRAWS = (2023, 2024, 2025), 20261224, 10000
BASE = ["form", "stakes", "home_b2b", "away_b2b"]
SHIPPED = dict(form=0.842, stakes=0.831, home_b2b=-2.293, away_b2b=2.473)   # 179.1
ARMS = ("players", "teams")


def table() -> pd.DataFrame:
    d = pd.read_csv(G.JOIN / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    d["key"], d["date"] = d.game_id.str.lstrip("0"), d.date.astype(str).str[:10]
    for name, folder in (("form", "nba_team_form"), ("stakes", "nba_season_stakes")):
        s = pd.read_csv(G.JOIN / folder / "shift.csv.gz", dtype={"game_id": str})
        d[name] = d.key.map(dict(zip(s.game_id.str.replace(r"\.0$", "", regex=True).str.lstrip("0"), s.shift_margin))).fillna(0.0)
    return G.context(d.sort_values(["date", "key"]).reset_index(drop=True))


def walk(d: pd.DataFrame, minutes: dict) -> tuple:
    """Adds worth_players and worth_teams to ``d``: each value uses only games on earlier dates and tonight's lead-60 minutes."""
    actual = {(gid, team): mins for _s, _date, gid, team, mins in minutes["played"]}
    who = minutes["who"]
    worths = {a: PC.Worth() for a in ARMS}
    out = {a: np.zeros(len(d)) for a in ARMS}
    season, missing = None, 0
    for date, day in d.groupby("date", sort=True):
        s = int(day.season.iloc[0])
        if s != season:
            if season is not None:
                for w in worths.values():
                    w.new_season()
            season = s
        for w in worths.values():
            w.new_date()
        print(s, date, end="\r", file=sys.stderr)
        for r in day.itertuples():
            sides = [who.get((r.key, t, 60)) for t in (r.home, r.away)]
            if any(x is None or x["n_games"] < PC.MIN_GAMES for x in sides):
                continue
            h, a = [{n: v["share"] for n, v in x["players"].items() if v["share"] > 0} for x in sides]
            out["players"][r.Index] = worths["players"].side(h) - worths["players"].side(a)
            out["teams"][r.Index] = worths["teams"].side({r.home: 1.0}) - worths["teams"].side({r.away: 1.0})
        for r in day.itertuples():
            h, a = actual.get((r.key, r.home)), actual.get((r.key, r.away))
            if not h or not a:
                missing += 1
                continue
            res = r.margin - r.eng_margin
            worths["players"].add(h, a, res)
            worths["teams"].add({r.home: 1.0}, {r.away: 1.0}, res)
    for a in ARMS:
        d[f"worth_{a}"] = out[a]
    return worths, missing


def lstsq(tr: pd.DataFrame, cols: list) -> np.ndarray:
    return np.linalg.lstsq(tr[cols].to_numpy(float), (tr.margin - tr.eng_margin).to_numpy(float), rcond=None)[0]


def loso(d: pd.DataFrame, cols: list) -> pd.Series:
    """Judge-season squared margin errors, weights from the other two judge seasons."""
    out = []
    for s in JUDGE:
        tr, te = d[d.season.isin(JUDGE) & (d.season != s)], d[d.season == s]
        e = (te.margin - te.eng_margin).to_numpy(float) - te[cols].to_numpy(float) @ lstsq(tr, cols)
        out.append(pd.Series(e ** 2, index=te.index))
    return pd.concat(out)


def by_date(dates, x) -> np.ndarray:
    """Bootstrap means of x, resampling dates."""
    v = pd.DataFrame(dict(d=np.asarray(dates), x=np.asarray(x, float))).groupby("d").x.agg(["sum", "count"]).to_numpy(float)
    i = np.random.default_rng(SEED).integers(0, len(v), (DRAWS, len(v)))
    q = v[i].sum(1)
    return q[:, 0] / q[:, 1]


def rms(x) -> float:
    return float(np.sqrt(np.mean(np.asarray(x, float) ** 2)))


def main() -> None:
    d = table()
    minutes = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    worths, missing = walk(d, minutes)
    out = dict(games=len(d), games_without_box=missing)
    base = loso(d, BASE)
    diffs = {a: loso(d, BASE + [f"worth_{a}"]) - base for a in ARMS}
    boots = {a: by_date(d.date[x.index], x) for a, x in diffs.items()}
    for a in ARMS:   # detectable size first
        out[f"mde_{a}"] = round(float(2.8 * boots[a].std()), 3)
        print(f"{a}: detectable size (80% power, 5%) {out[f'mde_{a}']}")
    p = {a: float(min(1.0, 2 * min((boots[a] >= 0).mean(), (boots[a] <= 0).mean()))) for a in ARMS}
    adj = dict(zip(ARMS, holm([p[a] for a in ARMS])))
    k = (d.season == 2026) & d.kalshi_margin.notna() & (d.date < "2026-11-01")
    shipped = d.eng_margin + sum(d[c] * w for c, w in SHIPPED.items())
    out["ruler_games"] = int(k.sum())
    out["ruler_179_1"] = round(rms((shipped - d.kalshi_margin)[k]), 3)
    out["result_rmse_2026_179_1"] = round(rms((d.margin - shipped)[d.season == 2026]), 3)
    judge = d[d.season.isin(JUDGE)]
    for a in ARMS:
        cols = BASE + [f"worth_{a}"]
        w = lstsq(judge, cols)
        new = d.eng_margin + d[cols].to_numpy(float) @ w
        x = diffs[a]
        out[a] = dict(dmse=round(float(x.mean()), 3), ci95=[round(float(v), 3) for v in np.quantile(boots[a], [.025, .975])],
                      p=round(p[a], 4), p_holm=round(float(adj[a]["p_adj"]), 4),
                      by_season={int(s): round(float(x[d.season[x.index] == s].mean()), 3) for s in JUDGE},
                      weights={c: round(float(v), 3) for c, v in zip(cols, w)},
                      ruler=round(rms((new - d.kalshi_margin)[k]), 3),
                      result_rmse_2026=round(rms((d.margin - new)[d.season == 2026]), 3))
        d[f"new_{a}"] = new
    x = loso(d, BASE + ["worth_players"]) - loso(d, BASE + ["worth_teams"])
    out["players_minus_teams"] = dict(dmse=round(float(x.mean()), 3),
                                      ci95=[round(float(v), 3) for v in np.quantile(by_date(d.date[x.index], x), [.025, .975])])
    d["shipped_179_1"] = shipped
    d[["key", "season", "date", "home", "away", "margin", "eng_margin", "kalshi_margin", "shipped_179_1",
       "worth_players", "worth_teams", "new_players", "new_teams"]].to_csv(safe_out(HERE / "team_games.csv.gz"), index=False)
    pl = worths["players"]
    beta = pl.beta()
    order = np.argsort(beta)
    out["top_players"] = [[pl.keys[i], round(float(beta[i]), 2)] for i in order[::-1][:10]]
    safe_out(HERE / "TEAM.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
