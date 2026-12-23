"""W175.2, SPEC question 2: the skater shares against outcomes on 2025-26 (parameters come from earlier seasons). No price is read.

    python3 calibrate.py DIR/exp_output/NHL_EVENTS        writes out/calibrate.json

Every 4th regular-season game. Each side's goals are fixed at what was scored (so only the allocation is judged); expected goals and points per listed
skater who dressed, against realised. before = W174.5 lineup, no overtime; after = what ships.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from gap import PL, REAL_TEAM_INPUTS, w174_inputs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
SEASON, EVERY, K = 2025, 4, 2000
PP_SHARE = 0.2                  # both variants use the same power-play share; only the lineup and overtime differ


def main(store: str) -> None:
    box, _names = PL.read_store(store, (SEASON - 1, SEASON), datetime(2027, 1, 1, tzinfo=timezone.utc))
    lg = PL.league_rates(box, SEASON)
    p_so = PL.shootout_share(store, (SEASON - 1, SEASON), SEASON)
    g = pd.read_parquet(Path(store) / f"games_{SEASON}.parquet")
    g = g[g.game_type == 2].sort_values(["start_time_utc", "game_id"]).iloc[::EVERY]
    acc = {(v, grp): [] for v in ("before", "after") for grp in ("top9", "rest")}       # one row per skater-game: (game, exp goals, goals, exp pts, pts)
    for r in g.itertuples():
        now = box[(box.game_id == r.game_id) & (box["group"] != "goalies")]
        if now.empty:
            continue
        past = box[box.start < now.start.iloc[0] - timedelta(hours=4)]
        for team, rows in now.groupby("team_id"):
            total = int(rows.goals.sum())
            went_ot = r.last_period_type == "OT"
            winner = rows.goals.sum() > now[now.team_id != team].goals.sum()
            ot = int(went_ot and winner)
            real = rows.set_index("player_id")
            top = set(real.toi_s.sort_values(ascending=False).head(9).index)
            for v, rule in (("before", w174_inputs), ("after", REAL_TEAM_INPUTS)):
                try:
                    sk = rule(past, {}, int(team))[0]
                except LookupError:
                    continue
                rng = np.random.default_rng(int(r.game_id) % 2**32)
                alloc = PL.allocate_side(np.full(K, total - ot), sk, lg, PP_SHARE, rng)
                eg = {p: a["goals"].astype(float) for p, a in alloc.items()}
                ea = {p: a["assists"].astype(float) for p, a in alloc.items()}
                if ot:
                    if v == "after":
                        extra = PL.allocate_ot(np.ones(K, int), sk, lg, rng)
                    else:
                        extra = {p: {"goals": a["goals"], "assists": a["assists"]} for p, a in
                                 PL.allocate_side(np.full(K, 0), sk, lg, PP_SHARE, rng).items()}
                    for p, a in extra.items():
                        eg[p], ea[p] = eg[p] + a["goals"], ea[p] + a["assists"]
                for p in eg:
                    pid = int(p)
                    if pid in real.index:
                        gl, pt = float(real.goals[pid]), float(real.goals[pid] + real.assists[pid])
                        acc[(v, "top9" if pid in top else "rest")].append((int(r.game_id), eg[p].mean(), gl, eg[p].mean() + ea[p].mean(), pt))
    out = dict(season=SEASON, games=int(len(g)), p_shootout=p_so, table={})
    for (v, grp), rows in acc.items():
        a = np.array(rows)
        out["table"][f"{v}_{grp}"] = dict(n=len(a), exp_goals=round(a[:, 1].mean(), 4), goals=round(a[:, 2].mean(), 4),
                                          exp_points=round(a[:, 3].mean(), 4), points=round(a[:, 4].mean(), 4))
    safe_out(HERE / "out" / "calibrate.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
