"""The ten passer-change games where the wired version (start model, 180.2 values) misses most against the close.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/worst_changes.py <data_dir>"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from common import HERE, B, done_games, load
import picks as P
import rating_study as R
from _fence import safe_out
from prediction_market_bot.nfl_engine import passer as PQ


def main(d: Path) -> None:
    data, prm, coef, p_q = load(d)
    src = PQ.Sources(d, data.games, B.SS.code)
    base = pd.read_csv(HERE.parent / "nfl_rating_180" / "judge_games.csv")
    g = done_games(data)
    g = g[g.game_id.isin(base.game_id)]
    prev, changed = {}, {}
    for r in g.itertuples():
        for side in ("home", "away"):
            team, act = getattr(r, f"{side}_team"), getattr(r, f"{side}_qb_id")
            old = data.__class__.starter(data, team, r.day, r.season, r.week, r.kick)
            if (team in prev and prev[team] != act) or old[1] == "last starter ruled out":
                st, pr = src.injuries.get((r.season, r.week, team), {}).get(prev.get(team), ("", ""))
                changed.setdefault(r.game_id, []).append((team, side, prev.get(team), act, st or "none listed"))
            prev[team] = act
    P.Named(data, src)
    new = R.walk_new(data, src, R.SEASONS_J, prm, coef, p_q, None, prm["prior_n"])
    x = base.merge(new[["game_id", "margin", "home_qb", "away_qb", "home_val", "away_val"]].rename(columns={"margin": "ours"}), on="game_id")
    x = x[x.game_id.isin(changed)].copy()
    x["excess"] = (x.ours - x.y_margin).abs() - (x.close_margin - x.y_margin).abs()
    name = lambda p: src.players.get(p, {}).get("name", p)  # noqa: E731
    lines = ["# The ten passer changes we got most wrong (wired version: start model, 180.2 values; 2024 to Oct 2026)", "",
             "Ranked by how much further we missed than the close. Margins are home minus away. Value: our points per game above an average passer.", "",
             "| game | team | last starter (status) | actual starter | we named | our value for the one we named | ours | close | actual |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in x.sort_values("excess", ascending=False).head(10).itertuples():
        for team, side, old, act, st in changed[r.game_id]:
            named, val = getattr(r, f"{side}_qb"), getattr(r, f"{side}_val")
            lines.append(f"| {r.game_id} | {team} | {name(old)} ({st}) | {name(act)} | {name(named)} | {val:+.1f} | {r.ours:+.1f} | {r.close_margin:+.1f} | {r.y_margin:+.0f} |")
    safe_out(HERE / "worst_changes.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
