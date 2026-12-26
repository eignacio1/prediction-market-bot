"""Hockey and baseball on real games: does a player follow what his team was expected to score BEFORE the game? Expected = own scoring x what
the opponent allows / league, all from games before that day (no closing lines here, so this proxy is noisy and pulls b toward 0).
NHL fit 2021-23, read 2024-25. MLB fit 2024, read 2025. Run: PYTHONPATH=src python 12_EXPLORATORY/one_game_183/fit_nhl_mlb.py <exp_output>"""
import sys

import numpy as np
import pandas as pd

from prediction_market_bot.quant.variance import clustered_mean

E = sys.argv[1]
grid = np.round(np.arange(-0.5, 2.51, .05), 2)
OURS = {"nhl": {"goals": 1.07, "assists": 1.07, "points": 1.07, "sog": 0.0}, "mlb": {"h": .58, "tb": .56, "rbi": .89, "hr": .54}}


def expected(games):
    """games: season, date, game_id, team, opp, pts -> adds exp (matchup) and usual (own average), both point in time."""
    t = games.sort_values(["season", "date"]).copy()
    against = t.rename(columns={"team": "opp", "opp": "team", "pts": "allowed"})[["game_id", "team", "allowed"]]
    t = t.merge(against, on=["game_id", "team"])
    by = t.groupby(["season", "team"])
    t["usual"] = by.pts.transform(lambda v: v.shift().expanding(min_periods=10).mean())
    t["d"] = by.allowed.transform(lambda v: v.shift().expanding(min_periods=10).mean())
    t = t.merge(t[["game_id", "team", "d"]].rename(columns={"team": "opp", "d": "opp_allows"}), on=["game_id", "opp"])
    league = t[t.season == t.season.min()].pts.mean()
    t["exp"] = t.usual * t.opp_allows / league
    return t[["season", "date", "game_id", "team", "exp", "usual"]].dropna()


def read(sport, x, stats, fit_to):
    by = x.groupby(["season", "player_id"])
    for st, lo in stats.items():
        x["m"] = by[st].transform(lambda v: v.shift().expanding().mean())
        y = x[(by.cumcount() >= 10) & (x.m >= lo)].dropna(subset=["m", "exp"])
        r = (y.exp / y.usual).clip(.6, 1.6)
        f = y.season <= fit_to
        lvl = lambda b, part: y[st][part].sum() / (y.m * r ** b)[part].sum()  # noqa: E731
        best = min(grid, key=lambda b: ((y[st] - y.m * r ** b * lvl(b, f))[f] ** 2).sum())
        j = ~f
        err = lambda b: ((y[st] - y.m * r ** b * lvl(b, f)) ** 2)[j]  # noqa: E731
        hind = min(grid, key=lambda b: ((y[st] - y.m * r ** b * lvl(b, j))[j] ** 2).sum())
        ci = clustered_mean((err(best) - err(OURS[sport][st])).tolist(), y.date[j].astype(str).tolist(), level=.80)
        print(f"{sport} {st:8} real b {best:.2f} (hindsight {hind:.2f}) ours {OURS[sport][st]:.2f} | n read {int(j.sum()):,} | SE real minus ours "
              f"{ci['mean']:+.5f} [{ci['lo']:+.5f}, {ci['hi']:+.5f}]")


g = pd.concat([pd.read_parquet(f"{E}/NHL_EVENTS/games_{s}.parquet") for s in range(2021, 2026)])
g = g[g.home_score.notna() & g.game_state.isin(["OFF", "FINAL"])]
tg = pd.concat([pd.DataFrame(dict(season=g.season, date=g.game_date_et, game_id=g.game_id, team=g[a], opp=g[b], pts=g[p]))
                for a, b, p in (("home_team_id", "away_team_id", "home_score"), ("away_team_id", "home_team_id", "away_score"))])
pl = pd.concat([pd.read_parquet(f"{E}/NHL_EVENTS/box_players_{s}.parquet") for s in range(2021, 2026)])
pl = pl[pl.group != "goalies"].copy()
pl["points"] = pl.goals + pl.assists
x = pl.merge(expected(tg), left_on=["season", "game_id", "team_id"], right_on=["season", "game_id", "team"]).sort_values(["season", "player_id", "date"])
read("nhl", x, {"goals": .1, "assists": .15, "points": .3, "sog": 1.0}, 2023)

c = pd.concat([pd.read_parquet(f"{E}/MLB/cache/completed_games_{s}.parquet").assign(season=s) for s in (2024, 2025)])
c = c.dropna(subset=["home_runs", "away_runs"]).drop_duplicates("game_id")
tg = pd.concat([pd.DataFrame(dict(season=c.season, date=c.game_date, game_id=c.game_id, team=c[f"{a}_team_id"], opp=c[f"{b}_team_id"], pts=c[f"{a}_runs"]))
                for a, b in (("home", "away"), ("away", "home"))])
pl = pd.concat([pd.read_parquet(f"{E}/MLB/cache/batter_logs_{s}.parquet").assign(season=s) for s in (2024, 2025)]).drop_duplicates(["player_id", "game_id"])
pl["tb"] = pl.h + pl.doubles + 2 * pl.triples + 3 * pl.hr
x = pl.drop(columns=["game_date"]).merge(expected(tg).rename(columns={"team": "team_id"}), on=["season", "game_id", "team_id"]).sort_values(["season", "player_id", "date"])
read("mlb", x, {"h": .6, "tb": .9, "rbi": .3, "hr": .08}, 2024)
