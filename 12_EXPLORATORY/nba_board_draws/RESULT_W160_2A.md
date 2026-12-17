# W160.2-A — NBA board draws (engine_v4_pam) vs the serving price, admissible 2025-26 games. REPORT ONLY, no verdict.

Script `calibrate_w160_2a.py`, numbers `result_w160_2a.json`. 428 regular-season games, 2026-02-11 .. 2026-04-12, all before 2026-11-06T01:03Z (GG-2075 floor). All 428 priced with v4_pam (PAM mix present both teams); 0 fell back to v4.
Draws: v4 recipe and PAM shifts fitted on games before 2026-02-11 only (n_train PAM 508, as W151.5), 4,000 draws per game, as_of = tip - 1 h. Serving: EXP-038 (trained <= 2023, calibrated 2024: out of sample) for game lines; EXP-047 pricing code replayed for reb / ast / threes; points: no replayable serving price (EXP-039 needs its own feature store). Both models read ONE roster rule (>= 4 appearances in the team's last 10 games, top 10 by minutes), not EXP-047's production roster.
Lines are market-free (game lines around EXP-038's own mean, offsets -6..+6; players around the trailing mean, +-1 / +-4). Only the 397 moneylines have real quotes.

| Family | legs / games | Brier draws | Brier serving | log loss draws | log loss serving | Brier diff draws - serving, game-clustered 90% [per-game sd] |
|---|---|---|---|---|---|---|
| moneyline | 428 / 428 | 0.1941 | 0.1778 | 0.5749 | 0.5342 | +0.0163 [+0.0063, +0.0261] [0.105] |
| spread | 2,140 / 428 | 0.2603 | 0.2360 | 0.7223 | 0.6645 | +0.0244 [+0.0122, +0.0370] [0.128] |
| game total | 2,140 / 428 | 0.2415 | 0.2419 | 0.6760 | 0.6767 | -0.0004 [-0.0067, +0.0052] [0.065] |
| team total | 4,280 / 428 | 0.2370 | 0.2292 | 0.6682 | 0.6505 | +0.0078 [+0.0026, +0.0130] [0.057] |
| player rebounds | 6,300 / 425 | 0.2298 | 0.2294 | 0.6511 | 0.6504 | +0.0004 [-0.0016, +0.0024] [0.022] |
| player assists | 6,300 / 425 | 0.2272 | 0.2263 | 0.6458 | 0.6436 | +0.0010 [-0.0009, +0.0028] [0.019] |
| player threes | 6,300 / 425 | 0.2050 | 0.2056 | 0.5985 | 0.5992 | -0.0006 [-0.0022, +0.0009] [0.017] |
| player points | 6,300 / 425 | 0.2270 | n/a | 0.6515 | n/a | draws only (no replayable serving price) |

Moneyline beside the market (397 games with a quote): draws Brier 0.1942, EXP-038 0.1759, Kalshi mid at tip - 1 h 0.1529; log loss 0.5752 / n.a. / 0.4694. Draws' ML equals W151.5's v4 + PAM (0.1948 on the same 397): the board adds nothing to the game means by construction.
Same-player points x threes correlation, top-3 players per team, 2,100 player-games: realised 0.539, draws 0.627 (draws overshoot by 0.088; the old independent layer's value is pinned only on fixtures: tests/test_w160_2a). W113.3's closure of the W110.4 covariance gap holds in direction, not in size, on this window.
Reading, without a verdict: on game lines the draws (raw, no Platt) are not better than EXP-038 on Brier and are worse on spread, ML, team total; on rebounds / assists / threes they are indistinguishable from the serving price at this n (interval half-width ~0.002 Brier). A Brier difference is not money (DOCTRINE §1): the routed net comparison is the PREREG draft's job.
Power: the Brier differences above are descriptive; no net per arm is scored here, so no 80%-power claim is made.
Not in the table: DNP legs dropped (468 top-3 slots over 2,568), so survivorship; points / combos / steals / blocks / free throws / periods have no serving replay.
