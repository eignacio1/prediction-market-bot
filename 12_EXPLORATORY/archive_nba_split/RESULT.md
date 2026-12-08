# W151.4 RESULT: NBA team shot-zone split, backward look-back (exploratory, H-DEPTH-ARCH-2)

Data: 2024-25 team profiles (C-5830..C-5859, 30/30 teams, archive SHA 8d8d6152…; table `team_zone_table.csv`). Games: the 397 priced 2025-26 KXNBAGAME rows (W109.1; bid/ask at tip-1h). Script `score.py`. No 2026-27 row touched.
Split: home vs away points-per-shot differential (zone mix x opponent-allowed FG% x zone points), terciles fitted on the first 198 games (by date); arms and numbers below are on the 199 held-out games.
Arms: RIDE = buy the favourite at the ask; FADE = the W109.1 tree's side when its net edge > 0; NO_BET = 0. MOMENTUM not scored (one quote per game). Net per contract after the 0.07*q*(1-q) taker fee. CI = bootstrap over games (one row per game).

See `RESULT_TABLE.md` for every number with per-game sd and the smallest |net| detectable at 80% power.

| scope | arm | n | net | 95% CI |
|---|---|---|---|---|
| pooled | ride | 199 | +0.018 | [-0.037, +0.070] |
| pooled | fade | 199 | -0.043 | [-0.091, +0.009] |
| split-routed (arm per leaf from train) | routed | 199 | +0.041 | [-0.004, +0.083] |
| away_edge leaf | ride / fade | 67 | +0.054 / -0.083 | spans 0 / spans 0 |
| neutral leaf | ride / fade | 54 | -0.083 / +0.019 | spans 0 / spans 0 |
| home_edge leaf | ride / fade | 78 | +0.058 / -0.050 | spans 0 / spans 0 |

Power: pooled can detect |net| >= 0.055-0.067; per leaf 0.09-0.14. The split moves the pooled point estimate +0.041 vs +0.018, a gain of 0.023, well inside what this n can resolve, and the routed interval still includes zero.

Routing it implies (words, not a verdict): ride in the away-edge and home-edge leaves, no bet in the neutral leaf (where ride lost 0.083 on held-out and fade is flat). Fade lost in both edge leaves. That is a thin look-back reading, routed to ride / no bet in these leaves; the forward 2026-27 rows are the real test and were not read. Leaves picked on 198 games with one split; no multiple-comparison correction.
Built OFF: `decision_trees/filters/nba_archive.py`, key `PM_NBA_ARCHIVE_ZONES`. Table on the box is Earl's call (B-134).
