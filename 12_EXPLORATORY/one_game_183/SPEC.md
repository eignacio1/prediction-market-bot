# W183.1 How a gain in the game reaches players and lines: SPEC

## Expert sheet
- Discipline: head of simulation, multi-sport pricing desk. Rejects a player scaled by team points his history does not follow, and pace counted twice.
- Terms: follow size b = d ln E[player stat] / d ln E[team scoring], measured (real games) and modelled (nudge of our engine); usual = team's own average before tip.
- Method: NBA, possessions x points-per-possession split: stat = own x (pa/usual_pa)^bp x (ppp/usual_ppp)^be, replacing (never stacked on) the points ratio. Football, per-stat b on the player mean. Rejected: forcing players to sum to the team (182.1: loses badly).
- Evidence: NBA fit 2022-23 and 2023-24, read 2024-25 and 2025-26 once; football fit 2018-22, read 2023-25 once, playoffs included; game-clustered interval; no stat worse.
- Reference class: our own follow_game v1 (NBA) and pilot_nfl (rushing 31.676 to 31.544). Web search 12-26: DFS blogs agree pace multiplies rates on top of minutes; none measures b.
- Failure modes here: (1) pace in the total and again in the player; (2) the engine already moves the player through its draws, so an added b double counts; (3) REG-only filters dropping playoffs (GG-2184).
- Data: player box 2023-26, nflverse weekly 2018-25, 182.7 walk-forward pa/eff, season_table. Lack: per-team pa forecast (derived from team points / game pa). Proxy: closing line as football's expected points.

## Rules for reading
- Keep a follow for a stat only if held-out squared error falls (game-clustered 80% interval excludes a rise). Otherwise the stat stays as today and the test names why.
- Football b is the measured total minus what our draws already give (failure mode 2).
- Switch default OFF; OFF is byte-identical.

Sources: stokastic.com/articles/nba-dfs/nba-dfs-research, statz.ai/nba/betting/guides/pace-of-play-in-the-nba-how-speed-affects-points-totals-and-props (heuristics only).
