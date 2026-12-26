# W182.3: the NFL simulated game, our centre and the links (logging only; both switches OFF; Kelly 0)

**The two numbers this block opened on did not reproduce.** GG-2189's "teammates' receiving yards 6.1c above independent" and "back's yards x
his touchdown 1.0c" belong to the old `w166_2_nfl_a` correction in `player_layer.py`, which no pricer reads. On the layer the server runs
since 12-26 (v3 player tap, `PM_NFL_PLAYER_USAGE` and `PM_NFL_SIM_V4` on) the teammates' link is -0.65c against history -0.71c, and the back's
is 6.36c against 6.16c (2024-25).

## Bar 1: links with singles held. MET, by the shipped layer as it stands (8 of 8). Nothing was changed.

Link = P(both) - P(a)P(b) in cents. Inside its range: |games - history| <= max(0.75c, 3 x history's se). Errors clustered by game.

| Pair | Fit 2021-23: games / history | Judged 2024-25: games / history (se) | Log loss, games minus multiplying [95%] |
|---|---|---|---|
| Receivers, mates | -0.61 / -0.71 | -0.65 / -0.71 (0.57) | +0.00044 [-0.00020, +0.00108] |
| Receivers, opponents | -0.03 / +0.35 | -0.05 / +0.60 (0.58) | +0.00025 [-0.00006, +0.00056] |
| Passer x own receiver | +3.68 / +3.99 | +3.62 / +4.11 (0.86) | -0.00332 [-0.00735, +0.00071] |
| Passer x receiver's touchdown | +1.79 / +1.96 | +1.79 / +2.68 (0.61) | -0.00171 [-0.00336, -0.00006] |
| Back's yards x his touchdown | +6.64 / +6.39 | +6.36 / +6.16 (0.73) | -0.01225 [-0.01680, -0.00770] |
| Touchdown x touchdown, mates | -0.75 / -0.43 | -0.80 / -0.54 (0.27) | +0.00012 [-0.00065, +0.00089] |
| Touchdown x touchdown, opponents | -0.25 / +0.13 | -0.22 / +0.15 (0.30) | +0.00029 [-0.00013, +0.00071] |
| Receiving yards x opponent's touchdown | -0.14 / +0.25 | -0.08 / +0.42 (0.34) | -0.00003 [-0.00026, +0.00020] |

- **Pairs from the games beat multiplying:** all eight pooled -0.00061 [-0.00104, -0.00018]; the six that 181.6 accepted -0.00099 [-0.00162, -0.00036].
  The gain is in three classes (passer x touchdown, back x touchdown, and weakly passer x receiver). The other five add nothing measurable.
- **Read "inside" with care:** 3 se is a wide range for a small link. The opponent links are flat in the games (-0.05, -0.08) where history
  leans positive (+0.60, +0.42). Passer x receiver's touchdown is short by 0.9c.
- "Before and after" are the same table: the shipped layer is unchanged, so every single price moved 0.

**Versions tried on 2021-23, none kept** (a shared target / carry split, Dirichlet concentration `rec:rush`, order only, singles held).
Columns in the table's row order; history: -0.71, +0.35, +3.99, +1.96, +6.39, -0.43, +0.13, +0.25.

| Version | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| shipped (off) | -0.61 | -0.03 | 3.68 | 1.79 | 6.64 | -0.75 | -0.25 | -0.14 |
| 2:2 | -0.97 | 0.17 | 1.89 | 1.95 | 9.47 | -0.34 | -0.24 | -0.12 |
| 5:5 | -1.06 | 0.08 | 2.38 | 2.02 | 8.76 | -0.37 | -0.24 | -0.13 |
| 10:10 | -0.97 | 0.05 | 2.76 | 2.05 | 8.34 | -0.38 | -0.25 | -0.14 |
| 20:10 | -0.84 | 0.03 | 3.08 | 2.08 | 8.35 | -0.40 | -0.25 | -0.15 |
| 40:20 | -0.72 | 0.01 | 3.32 | 2.07 | 7.99 | -0.44 | -0.24 | -0.15 |

Each one improved touchdown x touchdown and pushed passer x receiver or back x touchdown out. The code is removed; it is kept in
`links_versions.patch` (and commit 06a2733). **Why** the old layer overshot: its team passing factor plus total loading (GG-2189, not switched
off and re-measured here). The shipped tap splits each drawn team passing game among targets, so receivers already compete.

**Deviations from the SPEC:** the loaders read regular-season games only, so playoff games of 2021-25 are not in these numbers. Mechanisms
(b) goal-line share and (c) team passing day were not tried: the shipped layer met the bar without them.

**GG-2189:** still true of `w166_2_nfl_a`; not true of the shipped layer. Its second close condition is the window's call.

## Bar 2: our-centre rows for one replayed slate. MET.

`board_draws/own_centre.py` re-weights the same draws to our margin and the market's total and writes its own file,
`exp_output/BOARD_OWN_CENTRE/BOARD_OWN_CENTRE.jsonl`. `BOARD_CHALLENGER.jsonl` is byte-identical with the switch off and on (replay), and a test
holds that both order jobs see the same rows. **3,757 rows, 12 games, all `ok`** (week 16, games not kicked off at 2026-12-26 01:42Z).
Every row carries the games still counting (ESS; under 200 reads `thin`). Rows: `own_centre_wk16.csv`.

| Game | Our margin | Market home spread | Total | Games counting (of 20,000) | Rows | Largest move from the games |
|---|---|---|---|---|---|---|
| CININD | -3.28 | -8.5 | 53.5 | 9,026 | 346 | 18.0c |
| WASMIN | +6.49 | 7 | 42.5 | 11,640 | 410 | 2.8c |
| ARINO | +5.86 | 6.5 | 44.5 | 12,951 | 293 | 2.7c |
| CARPIT | -2.07 | -3 | 42.5 | 14,827 | 330 | 5.3c |
| CLEBAL | +1.64 | 3 | 41.5 | 14,629 | 375 | 6.4c |
| JACDAL | -3.46 | -3.5 | 55.5 | 7,213 | 354 | 0.3c |
| LACMIA | +0.45 | -4.5 | 42.5 | 13,425 | 253 | 16.0c |
| NENYJ | +0.95 | 3 | 41.5 | 14,449 | 296 | 7.7c |
| SFKC | -1.34 | -3 | 47.5 | 14,905 | 369 | 7.0c |
| TBATL | -1.55 | -3 | 42.5 | 14,820 | 236 | 6.0c |
| TENLV | +1.47 | 3 | 51.5 | 11,799 | 285 | 6.1c |
| NYGDET | +6.07 | 6 | 50.5 | 10,610 | 210 | 0.1c |

CININD and LACMIA are where our margin is far from the market's. A large gap is not evidence we are right: our margin misses by more than the
close does (12.73 against 12.41).

- **The challenger's row cap:** at the default 4,000 rows the job prices only part of a full slate (existing behaviour). The replay above used
  20,000. Our-centre rows exist only for what the challenger priced.
- **Peak memory:** +4.1 to +5.3 MB over four paired off / on runs on this Mac (limit 10); the +4.1 is from `replay.py` as committed (each run in its own spawned process, same 3,757 rows). One earlier single pair read +17 MB and did not repeat.
- **Which build the margin came from:** the listed-starter build the server already runs (`nfl_game_ratings.json`), see the add-on.

## Playoffs (step 7)

`producers._no_tie` already runs before draws are stored, so the re-weighted games have no ties; `game_rating.rate` drops the home edge at a
neutral site (test). Ten saved games priced both ways as playoff games: `playoff_check.txt` (52 to 83 ties each before, 0 after; 6,755 games
or more counting). Those ten are regular-season games treated as neutral for the check. **The ratings file holds weeks up to 17**, so a
playoff game writes `no_rating` until the file is built for its week; whether 180's builder emits weeks 19+ was not checked (GG-2184).

## Add-on: corrected starting quarterbacks (GG-2191)

- `passer.py` takes `data/reference/nfl_starter_corrections.csv` behind `PM_NFL_STARTER_FIX`, default OFF, OFF returns the same table (test).
  `nfl_qb_features.py` and EXP-037 untouched.
- **181.2's margin re-run** (678 games; miss in points; close 12.407, 180.2 12.726):

| Version | Listed starters | Corrected starters |
|---|---|---|
| new | 12.711 (published 12.709) | 12.717 |
| start only | 12.682 (published 12.679) | 12.692 |
| mix | 12.667 | 12.667 |

  About 0.01 worse, which is noise, and still under 12.726. Games whose margin changed (147 listed, 146 corrected) did not improve either.
  The weights were not refitted and 180.2 was not rewalked.
- **Step 4:** our margin comes from the **listed** build. The corrected one is not "no worse" to the third decimal, and the server runs the listed one.
- **Own derivation from play-by-play:** 56 team-games against the file's 61; 55 identical, none conflicting.
- **Step 5:** the link history reads box scores only and never the listed quarterback; the simulated side's week rosters do take the listed
  starter as the thrower (`nfl_player_179/study.py`), so it is the wrong man in about 4% of 2024-25 team-games. Not re-run.

## Not verified

Memory on the Linux server; the server's pandas version (under pandas 3, `load_week_stats` yields NaN player names and the roster would
silently be empty; the replay pinned the old string behaviour); a live run; history's links without weather or matchup inputs (stand-ins here).

LIBRARY: M6 - measure the joint on the layer that ships before building a fix: the shipped tap already passed 8 of 8 and every added shared
split made it worse.
