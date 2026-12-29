"""W184.2 step 2, hockey first: the box file the hockey scores read agrees with the final scores. The same question
12_EXPLORATORY/one_game_183/truth_games.py answered for the NBA and football.

    python3 12_EXPLORATORY/switch_on_184/truth_nhl.py <NHL_EVENTS dir>
A shootout adds one goal to the winner's final that no player is credited with."""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if HERE != p and HERE not in p.parents:
        raise PermissionError(f"refusing to write outside {HERE}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p

out, sides, bad = {}, 0, 0
for y in range(2021, 2026):
    g = pd.read_parquet(Path(sys.argv[1]) / f"games_{y}.parquet")
    p = pd.read_parquet(Path(sys.argv[1]) / f"box_players_{y}.parquet")
    g = g[g.game_state.isin(("OFF", "FINAL"))]
    got = p.groupby(["game_id", "team_id"]).goals.sum()
    n = miss = 0
    for r in g.itertuples():
        for team, score, other in ((r.home_team_id, r.home_score, r.away_score), (r.away_team_id, r.away_score, r.home_score)):
            want = score - (r.last_period_type == "SO" and score > other)
            n += 1
            miss += got.get((r.game_id, team), -1) != want
    out[str(y)] = {"team sides": n, "differ": int(miss)}
    sides, bad = sides + n, bad + int(miss)
out["all"] = {"team sides": sides, "differ": bad}
safe_out(HERE / "TRUTH_NHL.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
