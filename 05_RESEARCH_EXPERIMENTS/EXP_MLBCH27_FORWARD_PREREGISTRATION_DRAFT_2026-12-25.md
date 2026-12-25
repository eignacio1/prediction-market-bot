# EXP-MLBCH27 — the MLB challenger price against the frozen engine, 2027 (DRAFT pre-registration)

**Status: DRAFT. Not frozen.** It takes effect only when the operator approves it and a freeze commit lands before the first 2027 row. Shadow only, Kelly 0, no order, no runner scheduled.
**Pillar / measure:** DEPTH D4 (MLB); PROOF P3 (a second dated MLB look).

## Question
Does challenger MLB-CH27-v1 price 2027 games and hitters more accurately than the engine as it is, on the same inputs? This is an accuracy test of a price. Whether the price routes money better is a later, separate test on net per arm (ADR-0077), and EXP-MLBENGINE-SPLIT-2027 is unchanged by this file.

## Pinned inputs
| Input | Pin |
|---|---|
| Coefficient file | `12_EXPLORATORY/mlb_180/frozen/MLB-CH27-v1_2027.json.gz`, sha256 `f45ddf4b1718991e1adbee7cbb636535c19be70bb1d704c83aceb224509b5a7b` (tables 2024-26, park 2015-26, game equations fit on 4,859 games of 2025-26) |
| Code | `mlb_engine/player_trips.py`, `mlb_engine/challenger_2027.py`, `scripts/run_mlb_challenger_2027.py` at the freeze commit; engine files imported, not edited |
| Comparator | the engine as is (`sim.simulate`) on the same plate-appearance odds and draws count, logged as `old` in the same row |
| Log | `exp_output/MLB_CHALLENGER_2027/challenger_2027.jsonl` |
| Draws | 2,000 per game, seed 1000 + game_pk |

## Rule
1. A row counts only if it was written before that game's first pitch. **The runner as written takes lineups as played from the store, so it cannot yet meet this rule** (March list item 3).
2. Primary, unit = game: (margin squared error + total squared error), challenger minus engine. Passes if the 95% interval, bootstrapped by date (2,000 resamples), is entirely below zero.
3. Secondary, unit = game: hitter log loss, challenger minus engine, averaged over starting hitters, for hit 1+, 2+ hits, total bases 2+, strikeout 1+; Benjamini-Hochberg at q = 0.10 across the four. Home run is reported, not tested.
4. Reported, never tested here (underpowered): challenger minus challenger-without-park (logged `no_park`); the same minus a level shift of the engine; calibration by line height; bias by line; home win rate against real.
5. Regular season only. A game with no row is counted and reported, not imputed. A failed comparison closes this test only ("hypothesis closed (EXP-MLBCH27, parked for R&D)").

## Power (from the 2026 paired differences, `mlb_180/power.py`; one-sided, alpha .05, power .80)
| Comparison | 2026 effect | sd per game | Games at that effect | At half |
|---|---|---|---|---|
| Primary: games vs engine | -0.972 | 9.32 | 569 | 2,275 |
| Hit 1+ | -0.0023 | 0.0159 | 296 | 1,185 |
| 2+ hits | -0.0020 | 0.0155 | 390 | 1,562 |
| Total bases 2+ | -0.0019 | 0.0148 | 379 | 1,515 |
| Strikeout 1+ | -0.0032 | 0.0158 | 156 | 623 |
| Games vs level shift (not tested) | -0.121 | 5.07 | 10,881 | 43,526 |
| Park vs no park (not tested) | -0.093 | 2.95 | 6,217 | 24,869 |

The 2026 effects were measured on the season the version was judged on, so treat them as likely high.

## Looks (assumes opening day 2027-03-25 and season end 2027-10-03, both unverified)
- First scored look **2027-05-11** (about 570 games at 90 a week).
- Season-end look **2027-10-05**, the last; anything short of its n is labelled underpowered with its achieved detectable effect.
- No score is read before 2027-05-11.

## Modal outcome
Primary passes at season end ~85%, at the first look ~50%. All four hitter lines pass ~80%. Park stays indistinguishable from no park ~90%. The challenger is no better than a level shift of the engine on games ~80%. Passing the primary would not show it beats the market: in 2026 the market's Brier was lower than the challenger's on winners and totals.

## Not done
No freeze, install, cron line, registry cell, leaf map, gate or order.
