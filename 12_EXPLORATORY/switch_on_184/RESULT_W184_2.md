# W184.2 RESULT: every proven gain on together, old price beside new

2026-12-28. Challenger only. No order, no Kelly, no real capital. Everything is behind `PM_BOARD_SECOND_PRICE` (default OFF).
Spec and switch table: `SPEC.md`. Moves DEPTH D4 (NBA, NFL, NHL) once the switch is on; nothing is on yet.

## Verdict
One bundle a sport is built in `deploy/board_switches_184.env`. The runner writes today's price as before and a second price beside it, from the same seeds.
On a Mac, on the server's own runner, all three sports ran both. **Not run on the server.**

| Sport | Bundle (on top of what is already on) | Bar |
|---|---|---|
| NBA | `PM_NBA_NO_REPORT_PRICE`, `PM_NBA_TOTAL_V2`, `PM_NBA_PACE_FOLLOW` | passes |
| NFL | `PM_NFL_TEAM_FOLLOW`; `PM_NFL_OWN_CENTRE` as a logged second number only (not proven) | passes on the follow |
| NHL | `PM_NHL_ENDGAME`, `PM_NHL_PLAYER_DRAWS`, `PM_NHL_PLAYER_USAGE` | passes on the end game |

**What we learned:** with no injury report, which is how the server prices NBA today, the season shifts already on, the new total and the pace follow do
nothing. `PM_NBA_NO_REPORT_PRICE` is what lets them act.

## Miss, before and after
| Line | Before | After | Change, 95% | Source |
|---|---|---|---|---|
| NBA total, no report, 2022-23 to 2024-25, 3,642 games (points RMSE) | 18.895 | 18.321 | -21.36 [-26.38, -16.32] squared | `TOGETHER_NBA.json` |
| same, over the new total alone | 18.482 | 18.321 | -5.91 [-8.33, -3.33] | same |
| NBA total, 2025-26 (beside) | 19.154 | 18.742 | -15.59 [-25.79, -5.36] | same |
| NBA margin, no report | 13.896 | 13.575 | -8.84 [-11.69, -5.94] | same |
| NBA players, judged seasons (about 32,900 player games) | | | unchanged: no interval wholly worse | same |
| NBA players, 2025-26: points / rebounds / assists / threes | | | -0.099 / -0.022 / -0.008 / -0.0035, all clear | same |
| NFL rushing yards (RMSE after 31.219) | | | -13.27 [-20.54, -6.00] squared (80%) | `../one_game_183/` |
| NFL passing yards | 81.494 | 81.163 | -53.8 [-92.6, -15.0] (80%) | same |
| NFL passing touchdowns | 1.192 | 1.185 | -0.016 [-0.032, -0.000] (80%) | same |
| NHL goal spreads, 2025-26 (log loss) | .456372 | .451740 | -.004632 [-.007333, -.002037] (90%) | `../nhl_182/RESULT_W182_4.md` |
| NHL totals | .547514 | .546649 | -.000865 [-.001299, -.000419] (90%) | same |
| NHL winner, team totals, periods; NFL game lines | | | unchanged, not a pass | same |

Hockey outcomes against box scores: 5 of 13,986 team sides differ, 0 of 2,788 in 2025-26 (`TRUTH_NHL.json`). NHL player lines have no price today, so
"before" is no price; their filed result is distance to Kalshi (`../nhl_player_180/RESULT_W180_5.md`).

## Clashes
- Season form and the new total: no double count. The blend that passed had form in today's total.
- No-report price and the new total: not measured before; measured here (rows above). Better together.
- End game and hockey player pairs: the code refuses the pairs. Single player lines are priced; game arrays are unchanged by player draws (tests).
- `PM_NHL_SHAPE_V2` does nothing under the end game, so it is not in the bundle.

## One real game a sport
Every market, old and new, with the switch that moved it: `GAME_NBA.md`, `GAME_NFL.md`, `GAME_NHL.md` (`attribute.py`). Re-pricing with no switches
reproduces the old rows and with all switches the new rows: 1282/1282, 253/253, 553/553.

| Game (12-28) | Markets | Changed | Choices changed |
|---|---|---|---|
| CLE at BOS | 335 | 196 | 5: game totals 196 to 208, fade No to no bet |
| NYG at DET | 253 | 31 (rushing, rush+receiving; e.g. Gibbs 100+ rush .199 to .141) | 0 |
| EDM at WSH | 111 | 103 | 1: WSH by 4+, no bet to fade Yes. 62 player lines priced for the first time, all no bet |

## Memory and time (Mac, `PM_BOARD_LOW_MEM=on`, peak MB / seconds)
| Sport | produce | challenge | second produce | second challenge |
|---|---|---|---|---|
| NBA, 4 games | 201 / 4 | 125 / 13 | 227 / 11 | 121 / 6 |
| NFL, 1 game | 185 / 23 | 106 / 9 | 185 / 23 | 107 / 5 |
| NHL, 6 games | 118 / 8 | 112 / 7 | 159 / 21 | 120 / 6 |
| NFL, 9 games of 12-27, producer only | 214 / 202 | | 215 / 176 | |

Each step is under 300 MB and 900 s. The block's 574 to 704 s for football was not reproduced; I don't know why. The second pass roughly doubles a run.

## Found on the way
GG-2208: the board's market read drops a whole series, silently, when Kalshi answers an error. From this Mac 16 of 34 NFL reads got HTTP 429. The second
pass now reads the first pass's saved market list, so old and new cover the same markets. The first pass is not fixed here.

## The way back
`PM_BOARD_SECOND_PRICE` off (or unset): no second pass, the first pass's commands are what they were (`tests/test_w184_2_second_price.py`).
The NFL own-centre side log is append-only and is written even by a dry run.

## Methods
Paired old and new at one `as_of` (same seeds), cumulative switch attribution, one declared bundle a sport with no subset search, intervals by date for the
new NBA combination, filed held-out results for the rest. Failure modes checked: double counting, a switch inert without another, a second pass writing into
the first's files, seeds not matching, old and new covering different markets.
LIBRARY: comparing two prices - seed from the saved draws' own `as_of` and price both off one saved market list, or the difference is noise and coverage.

## Not verified
- The server: memory, time and the dry run are Mac only. Whether the server gets the 429s is not checked.
- The Mac's quotes step failed (no venue key); a copy of the price archive was used, so anchored prices are 0 on every row and anchoring is not exercised.
- Stale inputs: NBA box data through 12-21, tips added by hand, NBA means on the no-model-file fallback.
- The no-report total used the new model's level column with nobody ruled out as the nearest saved proxy; player minute shifts are not in it.
- The line choices reading the second price were unit tested, not run in the dry run.
- End game together with player usage has no unit test of its own.
