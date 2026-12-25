"""W180.5: per-game role and on-ice tables from shifts, and assists per goal from play-by-play. One season per call, one file written.

    python3 build.py STORE_DIR OUT_DIR SEASON
"""
import gzip
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.nhl_engine.player_usage_nhl import one_game  # noqa: E402


def main(store: str, out: str, season: int) -> None:
    store = Path(store)
    sh = pd.read_parquet(store / f"shifts_{season}.parquet", columns=["game_id", "player_id", "team_id", "period", "start_s", "end_s"])
    sh = sh.dropna().drop_duplicates(["game_id", "player_id", "period", "start_s"])
    sh = sh[(sh.end_s > sh.start_s) & (sh.period <= 11)]
    bx = pd.read_parquet(store / f"box_players_{season}.parquet", columns=["player_id", "group"])
    goalies = set(bx[bx["group"] == "goalies"].player_id)
    games, assists = {}, {}
    for gid, g in sh.groupby("game_id", sort=False):
        r = one_game(g.period, g.start_s, g.end_s, g.player_id, g.team_id, goalies)
        if r is not None:
            games[int(gid)] = r
        f = store / "raw" / "pbp" / str(season) / f"{int(gid)}.json.gz"
        if not f.exists():
            continue
        d = json.load(gzip.open(f))
        cnt = [0, 0, 0]
        for p in (d.get("payload", d)).get("plays", []):
            if p.get("typeDescKey") == "goal" and p.get("periodDescriptor", {}).get("periodType") == "REG":
                x = p.get("details", {})
                cnt[sum(k in x for k in ("assist1PlayerId", "assist2PlayerId"))] += 1
        assists[int(gid)] = cnt
    Path(out).mkdir(parents=True, exist_ok=True)
    with open(safe_out((Path(out) / f"role_{season}.pkl").resolve()), "wb") as fh:
        pickle.dump({"games": games, "assists": assists}, fh)
    tot = np.array(list(assists.values())).sum(axis=0)
    print(season, len(games), "games; regulation goals by assists 0/1/2:", tot.tolist(), (tot / tot.sum()).round(4).tolist(),
          "pp sec per team-game", round(float(np.mean([v[2].sum() / 5 for g in games.values() for v in g.values()])), 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
