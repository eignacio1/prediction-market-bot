# W180.5 result: NHL player price (2026-12-25)

PURPOSE: DEPTH D4. Ships **OFF** behind `PM_NHL_PLAYER_USAGE` (needs `PM_NHL_PLAYER_DRAWS`). Logging only, Kelly 0, no order, no install.

## Plain answer

- **Points ran low mostly because every skater was shrunk toward one league average and power-play time was guessed from ice time.** The old layer
  gave a defenceman 0.143 goals a game against 0.077 scored, and a forward 0.189 against 0.225. It gave defencemen twice their real power-play time.
- **Fixed by position rates, recent role, and power-play time read from shifts.** On games that set nothing (2025-26 and October 2026), all four
  player log losses improve.
- **Distance to Kalshi:** goals 3.59c to 1.70c, points 5.05c to 3.37c. The points lean goes from -2.21c to -1.48c.
- **Linemates added nothing** and are left out. So is an opponent power-play split.
- **Still behind Kalshi on points.** On October results our log loss is 3.9 thousandths worse than the Kalshi midpoint (9.0 before). Goals are now level.

## Why points ran low

1. One league-wide prior: defencemen too high, forwards too low (table `YARDSTICK.md`, by role).
2. Power-play share was ice time squared: defence 2.07 expected minutes against 0.92 real, forwards 1.01 against 1.59. Quoted players are mostly
   forwards and high-minute skaters.
3. Assists per goal was **not** a mean shortfall. The real regulation split of 0 / 1 / 2 assists is 6.4 / 17.9 / 75.7%. The unassisted share in the new
   path is 0.064 (was 0.10).

Stars also come in low (first forward line: 0.771 expected points against 0.871). Full yardstick by season, role, line, unit and star centre in or
out: `YARDSTICK.md`.

## Fit (2022-23 to 2024-25, every 4th game, sum of four log losses x1000)

| version | sum |
|---|---|
| today | 1815.71 |
| power-play / even split alone | 1815.82 |
| position rates alone | 1799.63 |
| role + position + split (half-life 4 games) | 1795.82 |
| + linemates, chosen sizes | 1794.91 |
| linemates alone, no role | 1818.33 |

## Judge (simulated games, 51,697 skater-games, 1,535 games; difference x1000, below zero is better)

The declared version **u1** (with linemates) passed 4 of 4. **What ships** is `role_alone` (position + role + split), which also passes 4 of 4. It was
listed in the SPEC as reported, not judged (Amendment 2). Intervals are 90%, clustered by game, Holm over the four.


**u1 — all judged: 51697 skater-games, 1535 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40692 | 0.39886 | -8.057 | [-9.070, -6.988] | 0.0000 | 0.1556 | 0.1559 | 0.1537 |
| 1+ assist | 0.52713 | 0.52574 | -1.392 | [-1.885, -0.869] | 0.0000 | 0.2471 | 0.2452 | 0.2444 |
| 1+ point | 0.60476 | 0.59845 | -6.308 | [-7.135, -5.437] | 0.0000 | 0.3555 | 0.3567 | 0.3546 |
| 2+ points | 0.27693 | 0.27328 | -3.653 | [-4.297, -2.900] | 0.0000 | 0.0932 | 0.0875 | 0.0878 |

**u1 — season 2025: 44276 skater-games, 1311 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40588 | 0.39828 | -7.595 | [-8.648, -6.408] | 0.0000 | 0.1554 | 0.1557 | 0.1536 |
| 1+ assist | 0.52672 | 0.52524 | -1.476 | [-2.043, -0.874] | 0.0000 | 0.2465 | 0.2448 | 0.2441 |
| 1+ point | 0.60419 | 0.59825 | -5.936 | [-6.816, -4.982] | 0.0000 | 0.3550 | 0.3563 | 0.3543 |
| 2+ points | 0.27577 | 0.27218 | -3.590 | [-4.317, -2.734] | 0.0000 | 0.0925 | 0.0873 | 0.0876 |

**u1 — season 2026: 7421 skater-games, 224 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.41312 | 0.40230 | -10.811 | [-13.830, -7.967] | 0.0000 | 0.1569 | 0.1569 | 0.1549 |
| 1+ assist | 0.52957 | 0.52868 | -0.892 | [-2.574, +0.843] | 0.1869 | 0.2506 | 0.2473 | 0.2462 |
| 1+ point | 0.60815 | 0.59963 | -8.522 | [-11.129, -5.937] | 0.0000 | 0.3584 | 0.3593 | 0.3569 |
| 2+ points | 0.28383 | 0.27979 | -4.032 | [-6.164, -2.058] | 0.0011 | 0.0973 | 0.0884 | 0.0889 |

**role_alone — all judged: 51697 skater-games, 1535 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40692 | 0.39886 | -8.057 | [-9.070, -6.988] | 0.0000 | 0.1556 | 0.1559 | 0.1537 |
| 1+ assist | 0.52713 | 0.52565 | -1.475 | [-2.094, -0.905] | 0.0000 | 0.2471 | 0.2452 | 0.2451 |
| 1+ point | 0.60476 | 0.59878 | -5.976 | [-6.925, -4.988] | 0.0000 | 0.3555 | 0.3567 | 0.3548 |
| 2+ points | 0.27693 | 0.27333 | -3.601 | [-4.304, -2.744] | 0.0000 | 0.0932 | 0.0875 | 0.0877 |

**role_alone — season 2025: 44276 skater-games, 1311 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40588 | 0.39828 | -7.595 | [-8.648, -6.408] | 0.0000 | 0.1554 | 0.1557 | 0.1536 |
| 1+ assist | 0.52672 | 0.52535 | -1.368 | [-2.032, -0.725] | 0.0003 | 0.2465 | 0.2448 | 0.2447 |
| 1+ point | 0.60419 | 0.59870 | -5.491 | [-6.482, -4.404] | 0.0000 | 0.3550 | 0.3563 | 0.3544 |
| 2+ points | 0.27577 | 0.27226 | -3.513 | [-4.327, -2.582] | 0.0000 | 0.0925 | 0.0873 | 0.0875 |

**role_alone — season 2026: 7421 skater-games, 224 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.41312 | 0.40230 | -10.811 | [-13.830, -7.967] | 0.0000 | 0.1569 | 0.1569 | 0.1549 |
| 1+ assist | 0.52957 | 0.52746 | -2.112 | [-3.963, -0.257] | 0.0213 | 0.2506 | 0.2473 | 0.2470 |
| 1+ point | 0.60815 | 0.59928 | -8.873 | [-11.692, -5.981] | 0.0000 | 0.3584 | 0.3593 | 0.3572 |
| 2+ points | 0.28383 | 0.27970 | -4.126 | [-6.457, -1.920] | 0.0027 | 0.0973 | 0.0884 | 0.0888 |

**position_alone — all judged: 51697 skater-games, 1535 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40692 | 0.39882 | -8.094 | [-8.897, -7.283] | 0.0000 | 0.1556 | 0.1559 | 0.1544 |
| 1+ assist | 0.52713 | 0.52636 | -0.765 | [-0.921, -0.594] | 0.0000 | 0.2471 | 0.2452 | 0.2453 |
| 1+ point | 0.60476 | 0.59940 | -5.363 | [-5.856, -4.871] | 0.0000 | 0.3555 | 0.3567 | 0.3557 |
| 2+ points | 0.27693 | 0.27387 | -3.059 | [-3.428, -2.621] | 0.0000 | 0.0932 | 0.0875 | 0.0881 |


### What linemates added on top of what ships


**who_added — all judged: 51697 skater-games, 1535 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.39886 | 0.39886 | +0.000 | [+0.000, +0.000] | 1.0000 | 0.1556 | 0.1537 | 0.1537 |
| 1+ assist | 0.52565 | 0.52574 | +0.082 | [-0.225, +0.420] | 1.0000 | 0.2471 | 0.2451 | 0.2444 |
| 1+ point | 0.59878 | 0.59845 | -0.331 | [-0.563, -0.073] | 0.0730 | 0.3555 | 0.3548 | 0.3546 |
| 2+ points | 0.27333 | 0.27328 | -0.052 | [-0.256, +0.174] | 1.0000 | 0.0932 | 0.0877 | 0.0878 |

**who_added — season 2025: 44276 skater-games, 1311 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.39828 | 0.39828 | +0.000 | [+0.000, +0.000] | 1.0000 | 0.1554 | 0.1536 | 0.1536 |
| 1+ assist | 0.52535 | 0.52524 | -0.108 | [-0.455, +0.255] | 0.8948 | 0.2465 | 0.2447 | 0.2441 |
| 1+ point | 0.59870 | 0.59825 | -0.446 | [-0.713, -0.147] | 0.0192 | 0.3550 | 0.3544 | 0.3543 |
| 2+ points | 0.27226 | 0.27218 | -0.076 | [-0.307, +0.157] | 0.8948 | 0.0925 | 0.0875 | 0.0876 |

**who_added — season 2026: 7421 skater-games, 224 games** (difference x1000, below zero = better than base)

| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |
|---|---|---|---|---|---|---|---|---|
| 1+ goal | 0.40230 | 0.40230 | +0.000 | [+0.000, +0.000] | 1.0000 | 0.1569 | 0.1549 | 0.1549 |
| 1+ assist | 0.52746 | 0.52868 | +1.221 | [+0.319, +2.085] | 1.0000 | 0.2506 | 0.2470 | 0.2462 |
| 1+ point | 0.59928 | 0.59963 | +0.351 | [-0.295, +0.987] | 1.0000 | 0.3584 | 0.3572 | 0.3569 |
| 2+ points | 0.27970 | 0.27979 | +0.094 | [-0.504, +0.714] | 1.0000 | 0.0973 | 0.0888 | 0.0889 |

## The ruler: Kalshi's 451 games (real producer)

| family | games | quotes | mean distance, old to new (c) | lean, old to new (c) |
|---|---|---|---|---|
| goals, before 11-01 | 116 | 4,788 | 3.73 to 1.73 | -0.13 to +0.18 |
| goals, after | 335 | 14,578 | 3.55 to 1.69 | -0.12 to -0.06 |
| goals, all | 451 | 19,366 | 3.59 to 1.70 | -0.12 to +0.00 |
| points, before 11-01 | 116 | 5,424 | 4.80 to 3.12 | -1.20 to -0.57 |
| points, after | 335 | 13,250 | 5.15 to 3.47 | -2.62 to -1.85 |
| points, all | 451 | 18,674 | 5.05 to 3.37 | -2.21 to -1.48 |

Before 11-01, points happened 27.45%: Kalshi midpoint 26.74%, old 25.56%, new 26.18%.

Log loss minus Kalshi's midpoint, x1000, results before 11-01 only [90%, game-clustered]:

| family | old | new |
|---|---|---|
| goals (n 4,647) | 7.20 [3.50, 10.81] | 0.39 [-1.34, 2.10] |
| points (n 5,352) | 9.04 [4.05, 14.04] | 3.86 [0.52, 7.31] |
| goals, spread 5c or less | 7.27 [3.55, 10.91] | 0.67 [-1.01, 2.33] |
| points, spread 5c or less | 9.36 [4.05, 14.76] | 2.87 [-0.63, 6.53] |

Some quotes are empty books (bid 1c, ask 97c), so their midpoint means nothing. Keeping only spreads of 5c or less leaves distance almost unchanged
(goals 3.60 to 1.69, points 5.07 to 3.38). The points gap to Kalshi is then no longer clear of zero.

## Five biggest misses (points, spread 5c or less, one per player)

| player, game | old | new | Kalshi | gap (c) |
|---|---|---|---|---|
| S. Rinzel, CHI at VAN 11-22 | .328 | .248 | .515 | -26.7 |
| D. Simashev, NYI at UTA 12-15 | .195 | .169 | .435 | -26.6 |
| T. Harley, SJ at DAL 11-07 | .516 | .347 | .595 | -24.8 |
| O. Kapanen, MTL at CHI 10-23 | .216 | .265 | .505 | -24.0 |
| C. McDavid 2+, DET at EDM 10-26 | .376 | .372 | .600 | -22.8 |

Harley and Rinzel got **worse**. Persistent misses over 10 or more quotes (points): Simashev -15.8c, Rinzel -14.9c, McDavid -8.9c, Toews -8.5c,
B. Nelson -8.2c, Broberg -7.9c, Hoglander -7.9c, Makar -7.8c. Too high: Ovechkin +5.5c, Gridin +5.6c, Palmieri +5.8c.

## What Kalshi knows that we do not (reading of the misses, not tested)

- Tonight's lines and power-play units, including a promotion that has not happened in a game yet.
- What a rookie, recall or new signing is, before he has NHL games behind him.
- How far the top stars sit above their position's average.
- Most of the after-11-01 gap is likely our stale inputs: the store has only about five finished games after 11-01.

## What changed in code

- `nhl_engine/player_usage_nhl.py` (new): role shares, shift-read power-play time, position priors, unassisted share.
- `nhl_engine/player_layer_v1.py`: calls it when `PM_NHL_PLAYER_USAGE=1`. It can take linemate weights, but none are passed.
- Flag off leaves the draws unchanged. Team goals still equal the sum of the players'.
- If a side's recent games mostly lack shifts, the producer keeps the team draws and says why.
- One game, every skater: `GAME_SHEET.md`.

## Re-running the scripts

Cache and output folders must sit inside `12_EXPLORATORY/` (use `nhl_player_180/out/`, not in git). Set `NHL_EVENTS_DIR` to the event store. The
numbers here were made with a cache outside the folder, before this rule was applied to the scripts; the arithmetic is unchanged.

## Not verified

- The store has no shifts for 74 regular-season games, 2026-10-13 to 10-22. Not fetched again.
- That the box keeps its shift store fresh, and its memory and run time with the switch on.
- 2025-26 had already been seen once by W175.2's aggregate check.
- No assist quotes exist, so assists were judged on results only.
- Two legs of one game stay unpriceable (GG-2155).

## To switch on (not done, needs approval)

1. Confirm the box pulls shifts for finished games daily.
2. Read the box's memory with `PM_NHL_PLAYER_DRAWS` already on.
3. Set `PM_NHL_PLAYER_USAGE=1` and read one day of logged rows before trusting them.
