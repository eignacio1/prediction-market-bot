"""W186.1 step 2: the 13 playoff games of the 2025 season, priced round by round as if live, with PM_NFL_PLAYOFF_INPUTS off and on.
Centre = the closing spread and total (there are no saved Kalshi ladders for those dates); player rates and matchup terms are what the
switch changes. Uses the same source class as the server's board job. No network, no weather, no ledger.
usage: replay_2025.py <pbp_dir>   -> PLAYOFF_REPLAY.md beside this file (scratch ladders in _raw/replay/)"""
import json
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY")]

from _fence import safe_out  # noqa: E402

from prediction_market_bot.board_draws import box_sources as B          # noqa: E402
from prediction_market_bot.board_draws import producers as P            # noqa: E402
from prediction_market_bot.nfl_engine import matchup_book_v3 as MB      # noqa: E402
from prediction_market_bot.nfl_engine import matchup_cross as MC        # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL         # noqa: E402
from prediction_market_bot.nfl_engine import playoffs                   # noqa: E402
from test_w179_4_playoffs import CODE, _ladder, _playoffs, _suffix      # noqa: E402

COLS = ["season", "week", "game_id", "game_date", "posteam", "defteam", "play_type", "epa", "success", "sack", "qb_hit", "season_type"]


def main(pbp_dir: str) -> None:
    playoffs.FROM_SEASON = 2025                                          # the replay only; live starts at 2026
    pbp = pd.concat([pd.read_csv(Path(pbp_dir) / f"pbp_{y}.csv.gz", usecols=COLS, low_memory=False) for y in range(2022, 2026)])
    out, checks = {}, []
    for switch in ("off", "on"):
        os.environ[playoffs.FLAG] = switch
        prov = MB.V3Providers()
        prov.forecaster = None
        tg = MC.build_team_games(pbp)
        prov.tg = tg.merge(pbp.groupby("game_id").game_date.max().reset_index(), on="game_id", how="left")
        prov.book = MC.MatchupBook(prov.tg)
        prov.book_id = "replay_2025"
        MB._V3 = prov
        stats = PL.load_week_stats(ROOT / "exp_output" / "NFL" / "passyds_cache", range(2018, 2026), columns=PL.RUNTIME_COLS)
        scratch = safe_out(HERE / "_raw" / "replay" / switch)
        shutil.rmtree(scratch, ignore_errors=True)
        scratch.mkdir(parents=True)
        src = B.NflBoxSource(str(scratch))
        for r in _playoffs().sort_values(["week", "kickoff_utc"]).itertuples():
            ko = datetime.fromisoformat(r.kickoff_utc.replace("Z", "+00:00"))
            as_of = ko - timedelta(hours=3)
            home, away, event = CODE.get(r.home, r.home), CODE.get(r.away, r.away), _suffix(r)
            ts = (as_of - timedelta(minutes=5)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            with open(safe_out(scratch / f"prices_{ts[:10]}.jsonl"), "a") as f:
                _ladder(f, event, home, away, float(r.spread_line), float(r.total_line), ts)
            g = P.produce(P.Game("nfl", event, away, home, ko), as_of, source=src, n_draws=8000)
            book = prov.tg[(prov.tg.season == 2025) & (prov.tg.week < r.week) & (prov.tg.week >= 19) & prov.tg.team.isin([r.home, r.away])]
            past = stats[(stats.season == 2025) & (stats.week >= 19) & (stats.week < r.week) & stats.team.isin([r.home, r.away])]
            out[(switch, event)] = {
                "week": int(r.week), "margin": float((g.home.astype(int) - g.away).mean()), "total": float((g.home.astype(int) + g.away).mean()),
                "home_win": float((g.home > g.away).mean()), "book_rows": int(len(book)), "player_rows": int(len(past)),
                "players": {k: float(np.mean(v)) for k, v in g.players.items()}, "stamp": g.inputs_stamp.get("matchup_book", "")}
    events = [e for s, e in out if s == "off"]
    lines = ["# 2025 playoffs replayed round by round (W186.1)", "",
             "Centre = closing spread and total. `rows` = this season's playoff rows of the two teams that the price used (team-games in the",
             "matchup book / player-games in the rates), off -> on. `moved` = player numbers that changed by more than 0.5.", "",
             "| week | game | book rows | player rows | home win % off -> on | margin off -> on | total off -> on | players moved (largest) |",
             "|---|---|---|---|---|---|---|---|"]
    for e in events:
        a, b = out[("off", e)], out[("on", e)]
        keys = set(a["players"]) & set(b["players"])
        d = {k: b["players"][k] - a["players"][k] for k in keys}
        big = max(d, key=lambda k: abs(d[k])) if d else None
        lines.append(f"| {a['week']} | {e} | {a['book_rows']} -> {b['book_rows']} | {a['player_rows']} -> {b['player_rows']} | "
                     f"{100 * a['home_win']:.1f} -> {100 * b['home_win']:.1f} | {a['margin']:+.2f} -> {b['margin']:+.2f} | "
                     f"{a['total']:.2f} -> {b['total']:.2f} | {sum(abs(x) > 0.5 for x in d.values())} of {len(keys)}"
                     + (f" ({big} {d[big]:+.2f})" if big else "") + " |")
        checks.append((a["week"], b["book_rows"], b["player_rows"], a["book_rows"], a["player_rows"]))
    ok = all(on_b > 0 and on_p > 0 for w, on_b, on_p, *_ in checks if w >= 20) and all(x == 0 and y == 0 for *_, x, y in checks)
    lines += ["", f"Games priced: {len(events)} of 13, both ways. Every game from the Divisional round on uses the round before when the "
              f"switch is on, and none does when it is off: **{'yes' if ok else 'NO'}**."]
    safe_out(HERE / "PLAYOFF_REPLAY.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
