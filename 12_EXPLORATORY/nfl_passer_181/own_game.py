"""Step 6: the simulated game for the coming slate, centred on the market as now and centred on OUR margin and total, side by side.
Both as shipped (player and v4 switches off). Writes own_game.md only: no price, order, centre or ledger field moves.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/own_game.py <data_dir>"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "12_EXPLORATORY"), str(ROOT / "12_EXPLORATORY" / "nfl_player_179")]
DATA = Path(sys.argv[1])

import study as S  # noqa: E402  (reads <data_dir> from argv)
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402

B3, N, SEED, SEASON = DA.B3, 20000, 20261201, 2026


def main() -> None:
    from prediction_market_bot.nfl_engine import game_rating as GR
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext as WC
    os.environ["PM_NFL_SIM_V4"] = "off"
    os.environ[S.PU.SWITCH] = "0"
    doc = json.loads((ROOT / "data" / "reference" / "nfl_game_ratings.json").read_text())
    stats = S.load()[0]
    games = S.read("games.csv")
    layer = S.PL.load_frozen(S.ROOT / "models")
    cond = B3.GameConditions(WC(source="none"))
    rows = []
    wk = doc["weeks"]
    open_games = games[(games.season == SEASON) & games.home_score.isna() & games.spread_line.notna()]
    for week in sorted(open_games.week.unique())[:2]:
        built = next((w for w in wk if w["week"] == week), None)
        if built is None:
            continue
        roster = DA.roster_asof(layer, stats, SEASON, int(week))
        for g in open_games[open_games.week == week].itertuples():
            gm = next((x for x in built["games"] if x["game_id"] == g.game_id), None)
            if gm is None:
                continue
            ours = GR.rate(built["state"], gm)
            line, total = float(g.spread_line), float(g.total_line)
            for label, centre in (("market", (line, total)), ("ours", (ours["margin"], ours["total"]))):
                d = DA.nfl_game_draws(cond, centre[0], centre[1], g.home_team, g.away_team, roster, "g",
                                      datetime.now(timezone.utc), n=N, seed=SEED, contract_cls=dict)
                margin = d["home"].astype(int) - d["away"].astype(int)
                out = {"win": (margin > 0).mean() + 0.5 * (margin == 0).mean(), "cover": (margin > line).mean(),
                       "over": (d["home"].astype(int) + d["away"].astype(int) > total).mean()}
                for side in ("home", "away"):
                    py = [v.mean() for k, v in d["players"].items() if k[0] == side and k[2] == "PASSYDS"]
                    out[side] = max(py) if py else float("nan")
                rows.append((week, f"{g.away_team} at {g.home_team}", line, total, label, centre, out))
        print(week, flush=True)
    lines = [f"# Our game beside the market's (built {datetime.now(timezone.utc):%Y-%m-%d %H:%MZ})", "",
             "The same simulation centred twice. Chances are read at the MARKET's spread and total. Logged nowhere else; nothing moves.", "",
             "| week | game (market spread / total) | centre | margin / total | home wins | home covers | over | home pass yds | away pass yds |",
             "|---|---|---|---|---|---|---|---|---|"]
    for week, game, line, total, label, c, o in rows:
        lines.append(f"| {week} | {game} ({line:+.1f} / {total:.1f}) | {label} | {c[0]:+.1f} / {c[1]:.1f} | {o['win']:.0%} | "
                     f"{o['cover']:.0%} | {o['over']:.0%} | {o['home']:.0f} | {o['away']:.0f} |")
    safe_out(HERE / "own_game.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


main()
