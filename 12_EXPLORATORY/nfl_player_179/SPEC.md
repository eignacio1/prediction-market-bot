# W179.6 - NFL player usage model: SPEC (committed before any code, pull result was read, or score)

## Expert sheet

- Discipline: NFL usage projection (volume, then share, then efficiency). Terms: target share, carry share, snap share, average depth of target (aDOT), vacated share, "net of what the history holds", PIT (known before kickoff).
- Method: share of expected team volume with role-aware recency, shrunk to the player's depth role; vacated share moved by measured role-by-position table; efficiency shrunk to a prior by target depth.
- Rejected: one boosted-tree model per stat on many features. It does not keep team totals equal to the sum of players, is too heavy for the server, and hides which layer helped.
- Evidence: paired squared error of the mean on the same player-games, games resampled, Holm over four stats; fit 2021-2024, judge 2025 and 2026 before Nov 1 once. Kalshi distance and touchdown log loss beside it.
- Reference class: the old model's prior-games rate (`player_layer`), and Kalshi's ladder-implied expectation (a sharper ruler, not a bet test).
- Three likely failures here: moving the same targets twice (history already holds the absence); look-ahead through who played or a missing row filled with zero; unshrunk efficiency on a few targets.
- Data: have box scores, snaps, weekly injury status, play-by-play depth, closing lines. Lack route counts and injury time stamps (status timing unproven). Proxy: snaps and targets for routes.
- Web search (12-24): [The Analyst](https://theanalyst.com/articles/explaining-the-analysts-weekly-nfl-fantasy-football-projections) builds snap and target baselines and reallocates on roster changes; [Footballguys](https://footballguys.com/article/stuart_projecting_receiving_yards) finds yards per target keeps about 29% year to year. Nothing better than the above was found.

## Declared before any number

**Graded population (same rows for old and new).** Regular season, 2022 wk 1 to the last 2026 game before 2026-11-01. A player is a row when the old roster, built from strictly earlier weeks, would price him (3+ prior games, last within 4 weeks), his team plays, he is not Out or Doubtful on the week's final report, and he took at least one offensive snap (Kalshi settles a player who never plays at a fair price; this conditions both models alike). Receiving rows: WR, TE, RB, FB. Rushing rows: RB, FB, QB, WR with a prior carry rate. Passing rows: the listed starting quarterback in `games.csv` (timing unproven). Sensitivity beside it: all non-Out rows, a player who did not play counted as zero.

**Old model's expectation.** `post_<STAT>` of `add_rates` over strictly earlier games (HALFLIFE 6, SHRINK_K 4, position priors frozen in `models/nfl_player_layer_v1.json`), times nothing else. Those priors were frozen from earlier seasons; no refit. What `v3_players` actually prices (share of team mean times the simulated volume) is reported beside it as `v3 share`.

**New model, one declared version.** (a) expected team targets, carries, pass attempts from the closing spread and total plus the team's own recent volume; (b) each player's share of each, recency weighted with a faster weight when his snap share moves, shrunk to the prior for his role; (c) players listed Out or Doubtful vacate their share, discounted by how much of the teammates' history is already without them, moved by the measured role table; shares plus "other" sum to 1; (d) catch rate and yards per catch shrunk to the prior for his target depth and position; yards per carry and per attempt shrunk to position. Constants are chosen by leave-one-season-out inside 2021-2024. A layer is kept only if it lowers held-out squared error there. Every other value tried is listed in the result.

**Judge.** Receptions, receiving yards, rushing yards, passing yards. Difference in squared error (new minus old) on 2025 and 2026-pre-Nov pooled, clustered by game, 95% interval, Holm across the four; each season also shown. PASS: at least three of four below zero with the interval clear. Beside it, not part of the pass: absolute error, lean, distance to Kalshi's ladder-implied mean on the 30 games of 2025 weeks 15-17 (prices collected by W163.2), and touchdown log loss on W175.1's 274 judge rows.

**Not tested.** No bet, arm, fee or profit. Kelly 0. Everything ships OFF behind `PM_NFL_PLAYER_USAGE`. Week 17/18 rest is W179.4's and is not modelled here.

**Data.** nflverse release files downloaded 2026-12-24 to the main project's `exp_output/NFL/w179_6_nflverse/` (not in git; hashes in the result). Nothing from 2026-11-01 or later fits, chooses or judges.
