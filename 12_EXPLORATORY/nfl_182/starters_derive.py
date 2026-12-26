"""GG-2191: team-games where nflverse games.csv names another starting passer than the play-by-play (threw first AND most passes).
  python 12_EXPLORATORY/nfl_182/starters_derive.py <data_dir>   ->  starter_corrections_derived.csv"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from _fence import safe_out  # noqa: E402
CODE = {"OAK": "LV", "SD": "LAC", "STL": "LA"}


def main(d: Path) -> None:
    g = pd.read_csv(d / "games.csv")
    listed = {}
    for r in g[g.season.between(2016, 2026) & g.home_score.notna() & (g.gameday < "2026-11-01")].itertuples():
        for team, q in ((r.home_team, r.home_qb_id), (r.away_team, r.away_qb_id)):
            listed[(r.game_id, CODE.get(team, team))] = (team, q, r.season)
    rows = []
    for y in range(2016, 2027):
        p = pd.read_csv(d / f"pbp_{y}.csv.gz", usecols=["game_id", "play_id", "posteam", "pass_attempt", "sack", "passer_player_id"],
                        low_memory=False)
        p = p[(p.pass_attempt == 1) & (p.sack == 0) & p.passer_player_id.notna() & p.posteam.notna()].sort_values(["game_id", "play_id"])
        for (gid, team), t in p.groupby(["game_id", "posteam"]):
            key = (gid, CODE.get(team, team))
            if key not in listed:
                continue
            first, most = t.passer_player_id.iloc[0], t.passer_player_id.value_counts().index[0]
            raw, q, season = listed[key]
            if first == most and first != q:
                rows.append((gid, raw, q, first, season))
    out = pd.DataFrame(rows, columns=["game_id", "team", "listed_id", "true_id", "season"])
    out.drop(columns="season").to_csv(safe_out(HERE / "starter_corrections_derived.csv"), index=False)
    print(len(out), "team-games;", int((out.season >= 2024).sum()), "in 2024-26")
    print(out.season.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
