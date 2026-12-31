"""W189.4: production's own list (NBAEngineProps.roster + moved_on) as of every past date, with who then played. One row a listed man,
season by season, saved to _raw/. python build.py  (reads the W167.4 boxes and the 187.1 walks; writes only _raw/)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE)]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import who_plays as WP  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F  # noqa: E402

TREES = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees")
EVENTS = TREES / "20261222T004358Z-w167-4-game-routes/exp_output/NBA_EVENTS/raw"
W187 = TREES / "20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw"
STATS = ("points", "rebounds", "assists", "threes")
KEYS = ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
        WP._SHOTS, WP._FREES, "turnovers"]
ESPN = F.kalshi_code                               # the event store already uses our codes; box.json uses ESPN's


def minutes(v) -> float:
    s = str(v or "")
    if ":" in s:
        m, x = s.split(":")[:2]
        return float(m) + float(x) / 60
    try:
        return float(s)
    except ValueError:
        return 0.0


def box_raw(season: int) -> dict:
    """The season's event-store boxes in the shape of production's box.json."""
    if season == 2027:                       # this season: production's own box.json, as 187.1 copied it (ESPN codes)
        return json.loads((W187 / "props/box.json").read_text())  # ledger-read-ok: a read-only copy of the props box store
    path = EVENTS / "player_box" / f"player_box_{season}.parquet"
    sched = EVENTS / "schedule" / f"schedule_{season}.parquet"
    b = pd.read_parquet(path)
    s = pd.read_parquet(sched, columns=["game_id", "game_date", "home_team_id"])
    dates = {str(g): (str(d)[:10], h) for g, d, h in s.itertuples(index=False)}
    b = b[b.season_type_id.astype(str).isin(["2", "4", "5", "6"])].copy()
    b["mins"] = b.minutes.map(minutes)
    out: dict = {}
    for gid, g in b.groupby(b.game_id.astype(str), sort=False):
        date, home = dates[gid]
        teams, hdr = [], []
        for (code, tid), t in g.groupby(["team_tricode", "team_id"], sort=False):
            ath = [{"athlete": {"displayName": f"{r.first_name} {r.family_name}".strip()},
                    "stats": [str(r.mins), str(r.points), str(r.rebounds_total), str(r.assists),
                              f"{r.three_pointers_made}-{r.three_pointers_attempted}",
                              f"{r.field_goals_made}-{r.field_goals_attempted}",
                              f"{r.free_throws_made}-{r.free_throws_attempted}", str(r.turnovers)]}
                   for r in t.itertuples() if r.mins > 0]
            teams.append({"team": {"abbreviation": code}, "statistics": [{"keys": KEYS, "athletes": ath}]})
            hdr.append(f"{code}:{'home' if tid == home else 'away'}:{int(t.points.sum())}")
        if len(teams) == 2:
            out[gid] = {"date": date, "box": {"players": teams}, "hdr": hdr}
    return out


def season_rows(season: int, share: dict, family: dict) -> pd.DataFrame:
    raw = box_raw(season)
    F.kalshi_code = ESPN if season == 2027 else (lambda a: a)
    games, pl = F.parse_box(raw)
    fc = F.NBAEngineProps(games, pl, {})
    walk = pd.read_pickle(W187 / ("walk_2022_2023.pkl" if season <= 2023 else "walk_2024_2025_2026.pkl")) if season <= 2026 else None
    tries = {}
    if walk is not None:
        w = walk[walk.season == season]
        tries = {(str(g), WP.norm_name(n)): float(m) for g, n, m in zip(w.game_id, w.key_name, w.min_if)}
    out = []
    for gid, g in sorted(games.items(), key=lambda kv: (kv[1]["date"], kv[0])):
        date = g["date"]
        for team in (g["home"], g["away"]):
            gone = WP.moved_on(pl, team, date)
            ros = [r for r in fc.roster(team, date) if WP.norm_name(r[1]) not in gone]
            if not ros:
                continue
            names = [r[1] for r in ros]
            keys = [WP.norm_name(n) for n in names]
            mpg = [r[0] for r in ros]
            mu = {s: [r[2][s] for r in ros] for s in STATS}
            real = {WP.norm_name(r["name"]): r for r in g["teams"][team]}
            recent = WP.recently_played(pl, team, date)
            absent = {k for k in keys if k not in real}
            stars = WP.stars(names, WP.usage(raw, team, date, F.kalshi_code), share)
            l5 = WP.play_share(pl, team, date, names)
            nm, m_abs, mu_abs = WP.apply_absences(names, mpg, mu, absent, recent, stars, family, share)
            unlisted = sum(r["min"] for k, r in real.items() if k not in keys)
            back = any(k in real and k not in recent for k in keys)
            event = bool(absent & recent) or back
            for j, n in enumerate(nm):
                i = names.index(n)
                k = keys[i]
                row = dict(season=season, date=date, gid=gid, team=team, name=k, home=team == g["home"], team_pts=g["pts"][team],
                           n=len(nm), listed=len(names), m_base=mpg[i], m_abs=m_abs[j], m_tries=tries.get((gid, k)),
                           m_real=real[k]["min"], star=k in {WP.norm_name(x) for x in stars}, unlisted=unlisted,
                           game_min=sum(r["min"] for r in real.values()), event=event, extra=len(absent),
                           not_listed=len(set(real) - set(keys)), l5=l5[i])
                for s in STATS:
                    row.update({f"mu_{s}": mu[s][i], f"abs_{s}": mu_abs[s][j], f"y_{s}": real[k][s]})
                out.append(row)
            for i, k in enumerate(keys):               # listed, did not play: the no-removal arm and the cause split
                if k not in real:
                    out.append(dict(season=season, date=date, gid=gid, team=team, name=k, home=team == g["home"], team_pts=g["pts"][team],
                                    n=len(nm), listed=len(names), m_base=mpg[i], m_abs=None, m_tries=None, m_real=0.0, star=False,
                                    unlisted=unlisted, game_min=sum(r["min"] for r in real.values()), event=event, extra=len(absent),
                                    not_listed=len(set(real) - set(keys)), recent=k in recent, l5=l5[i],
                                    **{f"{a}_{s}": (mu[s][i] if a == "mu" else None) for s in STATS for a in ("mu", "abs", "y")}))
    return pd.DataFrame(out)


if __name__ == "__main__":
    share, family = WP.load_share_table(), WP.load_prior().get("family", {})
    for season in [int(a) for a in sys.argv[1:]]:
        d = season_rows(season, share, family)
        d.to_pickle(safe_out(HERE / "_raw" / f"list_{season}.pkl"))
        print(season, len(d), d.gid.nunique(), flush=True)
