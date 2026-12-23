"""W175.2: which skaters to list for a team. Scored on who actually dressed, no price read. Rules are chosen on 2023-24 + 2024-25; 2025-26 is the held-out check.

    python3 lineup_rule.py DIR/exp_output/NHL_EVENTS        writes out/lineup_rule.json

A rule = (of the team's last 10 games) played >= min_games, appeared in the team's last ``recent`` games, latest game anywhere was for this team
(``same_team``); the top 18 by mean ice time. Ice time and player ids only.
"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
SEASONS = (2022, 2023, 2024, 2025)
FIT, TEST = (2023, 2024), (2025,)
RULES = [(mg, rec, same) for mg in (1, 3) for rec in (1, 2, 3, 5, 10) for same in (False, True)]


def main(store: str) -> None:
    box = pd.concat([pd.read_parquet(Path(store) / f"box_players_{s}.parquet", columns=["game_id", "season", "team_id", "player_id", "group", "toi_s"]) for s in SEASONS])
    games = pd.concat([pd.read_parquet(Path(store) / f"games_{s}.parquet", columns=["game_id", "game_type", "start_time_utc"]) for s in SEASONS])
    box = box[box["group"] != "goalies"].merge(games, on="game_id")
    box = box[box.game_type.isin([2, 3])].sort_values(["start_time_utc", "game_id"])
    hist, last_team = {}, {}                     # team -> [{pid: toi}] oldest first; pid -> team of their latest game
    score = {r: {s: [0, 0, 0] for s in FIT + TEST} for r in RULES}       # listed, dressed, both
    for (_t, gid), g in box.groupby(["start_time_utc", "game_id"], sort=True):
        season, kind = int(g.season.iloc[0]), int(g.game_type.iloc[0])
        sides = {int(t): dict(zip(x.player_id.astype(int), x.toi_s)) for t, x in g.groupby("team_id")}
        for team, now in sides.items():
            last = hist.get(team, [])[-10:]
            if season in score[RULES[0]] and kind == 2 and len(last) == 10:
                tois = {}
                for i, game in enumerate(last):
                    for p, t in game.items():
                        tois.setdefault(p, []).append((i, t))
                for mg, rec, same in RULES:
                    el = [(sum(t for _i, t in v) / len(v), p) for p, v in tois.items()
                          if len(v) >= mg and v[-1][0] >= 10 - rec and (not same or last_team[p] == team)]
                    listed = {p for _m, p in sorted(el, reverse=True)[:18]}
                    c = score[(mg, rec, same)][season]
                    c[0] += len(listed)
                    c[1] += len(now)
                    c[2] += len(listed & now.keys())
        for team, now in sides.items():
            hist.setdefault(team, []).append(now)
            last_team.update(dict.fromkeys(now, team))

    def summary(rule, seasons):
        listed, dressed, both = (sum(score[rule][s][i] for s in seasons) for i in range(3))
        return dict(listed_that_dressed=round(both / listed, 4), dressed_that_were_listed=round(both / dressed, 4), f1=round(2 * both / (listed + dressed), 4))

    rows = [dict(min_games=r[0], recent=r[1], same_team=r[2], fit=summary(r, FIT), test=summary(r, TEST)) for r in RULES]
    best = max(rows, key=lambda x: x["fit"]["f1"])
    current = next(x for x in rows if (x["min_games"], x["recent"], x["same_team"]) == (3, 10, False))
    out = dict(chosen=best, current=current, rules=rows)
    (HERE / "out").mkdir(exist_ok=True)
    safe_out(HERE / "out" / "lineup_rule.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(chosen=best, current=current), indent=1))
    for x in sorted(rows, key=lambda x: -x["fit"]["f1"])[:6]:
        print(x["min_games"], x["recent"], x["same_team"], x["fit"]["f1"], x["test"]["f1"])


if __name__ == "__main__":
    main(sys.argv[1])
