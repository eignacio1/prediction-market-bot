# W186.2: who is out from the league's own games, the day's goalie, and pairs under the new last five minutes

**Last reviewed:** 2026-12-29. Challenger only. No order, no server, $0. No new data pulled. SPEC.md was committed before any score.
**Verdict: the last-game rule FAILS the bar. Hockey keeps saying absences unknown. Player pairs are allowed again on the end-game draws.**
**Nothing the bot decides changes yet** (`PM_NHL_ENDGAME` and `PM_NHL_SOURCE_STAMP` are OFF on the server), so under COMMON_RULES item 6 this block is not finished.

## 1. The chance of dressing
Fitted 2022-23 to 2024-25: played last game .956, missed one .340, missed two or more .099, not yet dressed this season .089.
On 2025-26 the four states are within the bar (CHANCE.md). **The calibration bar fails inside them:** defencemen who missed one game (.340 stated, .280 real),
and the value halves (not yet dressed: .089 stated, .053 lower half, .259 upper half). This season to 11-01 (shown only) is worse: .089 stated, .180 real.
89.0% of 2025-26 missed games were by a man already out the game before.

## 2. The price, four ways (5,248 games, 2022-23 to 2025-26, each season fitted on the other three)
Log loss change against **unknown**, negative is better, 95% by date.

| family | unknown (level) | last-game chance | who really played (ceiling) |
|---|---|---|---|
| winner | 0.66583 | +0.00022 [-0.00034, +0.00082] | -0.00099 [-0.00225, +0.00023] |
| spreads | 0.54714 | +0.00041 [-0.00006, +0.00091] | -0.00060 [-0.00163, +0.00041] |
| totals | 0.61290 | -0.00010 [-0.00052, +0.00032] | -0.00049 [-0.00118, +0.00020] |
| team totals | 0.60740 | +0.00018 [-0.00017, +0.00054] | -0.00074 [-0.00142, -0.00005] |
| old injury file | n/a | its four days (12-26 to 12-29) have no game in the store (ends 11-01) | |

- **What the price loses without the injury page:** at most the ceiling, 0.0028 summed over the four families [-0.00002, +0.00565]. That is who really played,
  which no page knew in advance. **How much the last-game chance gets back: none** (-0.0007 [-0.0022, +0.0007], kept -26%).
- The larger gain stands without any file: form alone against the engine with nothing is -0.0092 [-0.0135, -0.0049].
- **A flaw in my arm, found after the score:** after game 40 a man who has left the team stays in the base and counts as missing. Removing the not-yet-dressed
  men afterwards moves the chance to -0.0004 [-0.0022, +0.0013] and the ceiling to -0.0046 (it keeps about 10%). That was chosen after seeing the score, so it
  decides nothing; a new test would have to pre-register it (LISTED.md).

## 3. The goalie (GG-2188)
The board code already reads the day's file. **The schedule does not let it arrive.** Same slate (2026-12-19), server's producer, dry:

| run | games with a named goalie |
|---|---|
| 14:30Z (a scheduled time) | 0 of 9 |
| 22:30Z | 6 of 6 still open (3 had started) |

The daily file's slots are 08:00, 10:00 and 14:00 PT (16:00Z onward); the scheduled board passes are 07:05Z and 14:30Z. So a scheduled price never has a
same-day goalie. With the goalie, lines move 0.63c on average (max 2.8c, 11 of 78 over 1c) and player legs 0.34c (max 1.9c); winners up to 1.7c.
Also: `MUSE_PLAN.json` says all daily snapshots stopped on 12-29 19:02 PT for terms reasons, so there may be no file at all now (not verified).
Behind `PM_NHL_SOURCE_STAMP` (default OFF) each row now says the goalie file and its age, or that no row existed and the previous starter stands in,
and whether absences came from a file or are unknown.

## 4. Pairs on the end-game draws (2025-26, 1,311 games, 4,000 draws)
| link | real [90%] | shipped draws | end-game draws | cents off, shipped / end-game |
|---|---|---|---|---|
| skater points x team goals | .320 [.310, .330] | .318 | .327 | .09 / .04 |
| skater goals x team goals | .139 [.128, .149] | .141 | .146 | .06 / .02 |
| skater points x opponent goals | -.009 [-.029, .008] | .008 | -.023 | .19 / .31 |
| skater goals x opponent goals | -.010 [-.023, .002] | .004 | -.010 | .00 / .08 |
| skater points x total | .220 [.209, .231] | .228 | .221 | .02 / .15 |
| skater goals x total | .092 [.081, .103] | .101 | .099 | .06 / .02 |
| skater points x regulation win | .188 [.175, .201] | .173 | .194 | .07 / .18 |
| teammates points | .080 [.072, .088] | .079 | .086 | .07 / .03 |
| opponents points | -.004 [-.014, .006] | .000 | -.010 | .08 / .08 |

All nine are inside, so the model id `nhl_engine_board_draws_endgame_v1` is now allowed (same rule as 181.3). Same player, goalie saves and assists pairs stay
refused, with the reason on the row. Margin and spread pairs are covered by the regulation-win link, as in 181.3, not measured apart.

## 5. One slate (SLATE.md at 14:30Z, SLATE_2230Z.md)
9 of 9 games, 144 lines and 1,024 player legs: 0 prices differ before and after. Pairs before / after: teammates 0 / 18 (+4.7c from multiplying),
skater with winner 0 / 18 (+6.7c), skater with total 0 / 18 (+6.0c), opponents 0 / 9 (-0.5c); the other three kinds 0 / 0. Peak 163.5 MB before, 156.6 after.

## What the window does
1. `board_draws_nhl_whole_dry` (box key, dry, 300 MB cap), outside 16Z-04Z.
2. Pairs and the stamp reach a live row only when `PM_NHL_ENDGAME` and `PM_NHL_SOURCE_STAMP` are on: the window's decision.
3. GG-2188 cannot close until a board pass runs after the goalie file lands, and the file has a permitted source.

## Not done / not verified
- The NBA "out last game" line (step 2) was cut for time.
- Nothing read on the server: its switches, its Muse folder, whether `PM_MUSE_SNAPSHOT_VENDOR` is on there.
- Goalie chances (played last .457, missed one .617, missed two or more .205) are reported in CHANCE.md, not used.
- GG-2201 (players follow the game too much) and GG-2155 (period links) not touched.

**travelled:** the pair rule reaches every hockey player pair; the failed chance goes to the NBA as a warning (below); the goalie timing applies to any daily
file read by a board pass (NBA lineups already has its own late pass).
**LIBRARY:** M2 - "missed the last game" sorts availability well by state but not by player value; test calibration inside value groups before pricing with it,
and check that the base drops men who left the team. A daily file only counts if a scheduled pass runs after its first slot.
