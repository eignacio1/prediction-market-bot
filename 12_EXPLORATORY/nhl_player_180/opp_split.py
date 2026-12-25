"""W180.5 step 4, the opponent: the share of a team's goals that come on the power play, from how the OPPONENT has been scored on in earlier
games. Team goals are not touched (goals allowed is already in the team number). Tested on the fit seasons only.

    python3 opp_split.py CACHE
"""
import dataclasses
import json
import sys

import numpy as np
import pandas as pd

import evaluate as E

WINDOW = 82


def shares(m: float) -> dict:
    """{(game_id, defending team id): PP share of goals against it, its last WINDOW games before this one, shrunk by m goals to the league's}."""
    g = pd.concat([pd.read_parquet(f"{E.STORE}/games_{y}.parquet") for y in range(2021, 2025)], ignore_index=True)
    ev = pd.concat([pd.read_parquet(f"{E.STORE}/events_{y}.parquet",
                                    columns=["game_id", "type", "period_type", "owner_is_home", "home_skaters", "away_skaters", "home_goalie", "away_goalie"])
                    for y in range(2021, 2025)], ignore_index=True)
    ev = ev[(ev["type"] == "goal") & (ev["period_type"] != "SO")].copy()
    home = ev["owner_is_home"].astype(bool)
    pp = np.where(home, ev.home_skaters > ev.away_skaters, ev.away_skaters > ev.home_skaters)
    ev["pp"] = pp & ev.home_goalie.notna() & ev.away_goalie.notna()
    ev["against_home"] = ~home
    n = ev.groupby(["game_id", "against_home"])["pp"].agg(["sum", "size"])
    g = g.sort_values("start_time_utc")
    cols = [c for c in ("home_team_id", "away_team_id") if c in g.columns]
    assert len(cols) == 2, list(g.columns)
    hist, out, tot = {}, {}, [0.0, 0.0]
    for r in g.itertuples():
        league = tot[0] / tot[1] if tot[1] else 0.2
        for is_home, team in ((True, int(r.home_team_id)), (False, int(r.away_team_id))):
            h = hist.setdefault(team, [])
            a, b = (sum(x[0] for x in h[-WINDOW:]), sum(x[1] for x in h[-WINDOW:]))
            out[(int(r.game_id), team)] = (a + m * league) / (b + m)
            if (r.game_id, is_home) in n.index:
                s, k = n.loc[(r.game_id, is_home)]
                h.append((float(s), float(k)))
                tot[0], tot[1] = tot[0] + s, tot[1] + k
    return out


def main(cache: str) -> None:
    v = dict(split=1, pos=1, role=1, h=4, g=1.0, m_shooting_x=0.5)
    games, box = E.load(cache)
    real = E.run_side
    for name, table in (("league split (ships)", None), ("opponent split m=50", shares(50.0)), ("opponent split m=200", shares(200.0))):
        def run_side(rec, side, v_, games_, n, goals, _t=table):
            if _t is None:
                return real(rec, side, v_, games_, n, goals)
            opp = rec["sides"]["away" if side == "home" else "home"]["team"]
            lg = rec["league"]
            share = _t[(rec["gid"], int(opp))] * lg.pp_goal_share / max(np.mean(list(_t.values())), 1e-9)      # opponent's lean on the layer's own level
            return real({**rec, "league": dataclasses.replace(lg, pp_goal_share=float(share))}, side, v_, games_, n, goals)

        E.run_side = run_side
        f = E.frame(cache, v, 1000, 4, [2022, 2023, 2024], games, box)
        out = {}
        for ev, p, y in (("goal1", "p_g1", f.goals >= 1), ("assist1", "p_a1", f.assists >= 1), ("point1", "p_p1", (f.goals + f.assists) >= 1),
                         ("point2", "p_p2", (f.goals + f.assists) >= 2)):
            q = f[p].clip(1e-4, 1 - 1e-4)
            out[ev] = 1000 * float(-(y * np.log(q) + (1 - y) * np.log(1 - q)).mean())
        print(f"{name:24s}", " ".join(f"{k}={x:.2f}" for k, x in out.items()), f"sum={sum(out.values()):.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
