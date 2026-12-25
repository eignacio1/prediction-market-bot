"""W181.4 tables: one row a player game and stat, with price mean, price sd, what happened and 12 pre-game facts.

python build.py <out_dir> <rows180.pkl> <NBA_EVENTS/raw> <nflverse_dir>   (run from the repo root; reads only)
"""
from __future__ import annotations

import collections
import hashlib
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (writes stay inside 12_EXPLORATORY)

import numpy as np
import pandas as pd
from scipy.optimize import nnls

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nba_engine import props_v2 as V  # noqa: E402

HERE = Path(__file__).resolve().parent
CUT = "2026-11-01"


def nba(rows_pkl: Path, raw: Path):
    d = pickle.load(open(rows_pkl, "rb"))
    d = d[d.date.astype(str) < CUT].reset_index(drop=True)
    box = pd.concat([pd.read_parquet(f, columns=["game_id", "person_id", "team_id"]) for f in sorted((raw / "player_box").glob("*.parquet"))])
    sch = pd.concat([pd.read_parquet(f, columns=["game_id", "game_date", "home_team_id", "away_team_id"])
                     for f in sorted((raw / "schedule").glob("*.parquet"))]).drop_duplicates("game_id")
    for t in (d, box, sch):
        t["game_id_"] = (t["game"] if "game" in t else t["game_id"]).astype(str).str.lstrip("0")
    d = d.merge(box.rename(columns={"person_id": "player"})[["game_id_", "player", "team_id"]].drop_duplicates(["game_id_", "player"]),
                on=["game_id_", "player"], how="left")
    d = d.merge(sch[["game_id_", "home_team_id", "away_team_id"]], on="game_id_", how="left")
    assert d.team_id.notna().mean() > 0.99 and d.home_team_id.notna().mean() > 0.99, "schedule join failed"
    tg = pd.concat([sch[["game_id_", "game_date", c]].rename(columns={c: "team_id"}) for c in ("home_team_id", "away_team_id")])
    tg["game_date"] = pd.to_datetime(tg.game_date)
    tg = tg.sort_values(["team_id", "game_date"])
    tg["rest"] = tg.groupby("team_id").game_date.diff().dt.days.clip(upper=5)
    rest = dict(zip(zip(tg.game_id_, tg.team_id), tg.rest))
    opp = np.where(d.team_id == d.home_team_id, d.away_team_id, d.home_team_id)
    facts = dict(role=d.role.map({"G": 0, "F": 1, "C": 2}),
                 diet=d["type"].map({"rim": 0, "midrange": 1, "balanced": 2, "spacer": 3, "unknown": np.nan}),
                 minutes=d.f1, minutes_trend=d.f2 - d.f1, mates_out_min=d.vacated, same_role_out_min=d.f4, stars_out=d.stars,
                 opp=None, home=(d.team_id == d.home_team_id).astype(float),
                 rest=[rest.get(k) for k in zip(d.game_id_, d.team_id)], opp_rest=[rest.get(k) for k in zip(d.game_id_, opp)],
                 games_played=d.games_n)
    props = json.loads((ROOT / "12_EXPLORATORY" / "nba_180" / "PROPS.json").read_text())["r"]
    out = []
    for s in ("points", "rebounds", "assists", "threes"):
        mu = np.maximum(d[f"v2_{s}"].to_numpy(float), 0.05)
        size = np.array([V.size(props[s]["v2"], sd, m) for sd, m in zip(d.sd_min, d.min_if)])
        t = pd.DataFrame(dict(season=d.season, game=d.game_id_, date=d.date.astype(str), player=d.player.astype(str), stat=s,
                              y=d[f"y_{s}"].astype(float), mu=mu, sd=np.sqrt(mu + mu ** 2 / size)))
        for k, v in facts.items():
            t["f_" + k] = np.asarray(d[f"xopp_{s}"] if k == "opp" else v, dtype=float)
        out.append(t)
    return pd.concat(out, ignore_index=True), {"fit": [2024], "choose": [2025], "judge": [2026]}


def nfl(data: Path):
    r = pd.read_csv(ROOT / "12_EXPLORATORY" / "nfl_player_179" / "yardstick_rows.csv.gz")
    st = pd.concat([pd.read_csv(data / f"stats_player_week_{y}.csv", low_memory=False) for y in range(2021, 2027)])
    st = st[st.season_type == "REG"]
    games = pd.read_csv(data / "games.csv")
    games = games[(games.season >= 2021) & (games.game_type == "REG") & (games.gameday < CUT)].sort_values(["gameday", "game_id"])

    # one line a team game, walked in date order; every fact is read before the game joins the past
    stats = {"rec": "receptions", "recyd": "receiving_yards", "rushyd": "rushing_yards", "passyd": "passing_yards"}
    allowed_week = st.groupby(["season", "week", "opponent_team"])[list(stats.values())].sum()
    past_allowed = collections.defaultdict(list)    # (team) -> [(season, vector)]
    league = []                                     # (season, vector)
    starters = collections.defaultdict(list)        # team -> [(season, qb)]
    tf = {}
    for day, g in games.groupby("gameday", sort=True):
        done = []
        for x in g.itertuples():
            for side, team, opp in (("home", x.home_team, x.away_team), ("away", x.away_team, x.home_team)):
                recent = lambda seq: [v for s, v in seq if s >= x.season - 1]
                lg = recent(league)
                own = recent(past_allowed[opp])
                rel = (np.full(4, np.nan) if not lg else
                       (np.sum(own, axis=0) + 8 * np.mean(lg, axis=0) if own else 8 * np.mean(lg, axis=0)) / (len(own) + 8) / np.mean(lg, axis=0))
                qbs = recent(starters[team])
                qb = x.home_qb_id if side == "home" else x.away_qb_id
                spread = x.spread_line if side == "home" else -x.spread_line
                tf[(x.season, x.week, team)] = dict(
                    game=x.game_id, date=day, spread=spread, total=x.total_line, home=float(side == "home"),
                    rest=float(min(x.home_rest if side == "home" else x.away_rest, 14)),
                    roofed=float(x.roof in ("dome", "closed")),
                    backup_qb=np.nan if not qbs else float(qb != collections.Counter(qbs).most_common(1)[0][0]),
                    qb=qb, rel=dict(zip(stats, rel)))
                done.append((x.season, x.week, team, opp, qb))
        for season, week, team, opp, qb in done:
            if (season, week, opp) in allowed_week.index:      # what `opp` allowed this week = what `team` gained
                v = allowed_week.loc[(season, week, opp)].to_numpy(float)
                past_allowed[opp].append((season, v))
                league.append((season, v))
            starters[team].append((season, qb))

    # the player's own earlier work: depth of target and share of his work that is rushing
    hist = collections.defaultdict(list)
    for x in st.sort_values(["season", "week"]).itertuples():
        hist[x.player_id].append((x.season, x.week, x.targets or 0, x.receiving_air_yards or 0, x.carries or 0))

    def before(pid, season, week):
        h = [v for v in hist.get(pid, []) if season - 1 <= v[0] and (v[0], v[1]) < (season, week)]
        t, air, car = (np.nansum([v[i] for v in h]) for i in (2, 3, 4)) if h else (0, 0, 0)
        return (air / t if t else np.nan), (car / (car + t) if car + t else np.nan), car > 0

    pos = {"WR": 0, "TE": 1, "RB": 2, "FB": 3, "QB": 4}
    rows = []
    for x in r.itertuples():
        g = tf.get((x.season, x.week, x.team))
        if g is None:
            continue
        adot, rush, carried = before(x.pid, x.season, x.week)
        scope = {"rec": x.pos != "QB", "recyd": x.pos != "QB", "rushyd": x.pos in ("RB", "FB", "QB") or (x.pos == "WR" and carried),
                 "passyd": x.pid == g["qb"]}
        depth = float(x.role[-1]) if str(x.role)[-1].isdigit() else np.nan
        for s in stats:
            mu, y = getattr(x, "new_" + s), getattr(x, "act_" + s)
            if not scope[s] or not np.isfinite(mu) or not np.isfinite(y):
                continue
            rows.append(dict(season=x.season, game=g["game"], date=g["date"], player=x.pid, stat=s, y=float(y), mu=max(float(mu), 0.05),
                             f_position=pos.get(x.pos, np.nan), f_depth=depth, f_adot=adot, f_rush_share=rush, f_mate_out=float(x.mate_out),
                             f_opp=g["rel"][s], f_spread=g["spread"], f_total=g["total"], f_home=g["home"], f_rest=g["rest"],
                             f_roofed=g["roofed"], f_backup_qb=g["backup_qb"]))
    t = pd.DataFrame(rows).reset_index(drop=True)
    split = {"fit": [2022, 2023], "choose": [2024], "judge": [2025, 2026]}
    t["sd"] = np.nan
    for s in stats:
        fit = t[(t.stat == s) & t.season.isin(split["fit"])]
        A = np.column_stack([np.ones(len(fit)), fit.mu, fit.mu ** 2])
        scale = A.max(axis=0)
        coef = nnls(A / scale, ((fit.y - fit.mu) ** 2).to_numpy())[0] / scale
        m = t.stat == s
        t.loc[m, "sd"] = np.sqrt(coef[0] + coef[1] * t.mu[m] + coef[2] * t.mu[m] ** 2)
    return t, split


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


if __name__ == "__main__":
    out, rows_pkl, raw, data = (Path(a) for a in sys.argv[1:5])
    pins = {"rows180.pkl": sha(rows_pkl), "yardstick_rows.csv.gz": sha(ROOT / "12_EXPLORATORY/nfl_player_179/yardstick_rows.csv.gz"),
            "games.csv": sha(data / "games.csv")}
    for sport, (t, split) in (("nfl", nfl(data)), ("nba", nba(rows_pkl, raw))):
        assert (t.date < CUT).all()
        t = t[np.isfinite(t.sd) & (t.sd > 0)]
        pickle.dump((t, split), open(safe_out(out / f"{sport}.pkl"), "wb"))
        per = t.groupby("season").size().to_dict()
        print(sport, "rows by season", per, "player games", len(t[["game", "player"]].drop_duplicates()), "games", t.game.nunique())
        print("  missing share by fact", {c[2:]: round(float(t[c].isna().mean()), 3) for c in t if c.startswith("f_")})
        z = (t.y - t.mu) / t.sd
        print("  price miss in sd, fit seasons only", z[t.season.isin(split["fit"])].groupby(t.stat).agg(["mean", "std"]).round(3).to_dict("index"))
    print("inputs", pins)
