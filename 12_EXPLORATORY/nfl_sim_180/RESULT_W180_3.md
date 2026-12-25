# W180.3 RESULT: NFL simulated game - the ending, and the players through it (2026-12-25)

## Verdict
- **The play rules did not fix the ending.** The fallback in the block ships: a fitted correction on the winning margin, plus team catch volume, both behind `PM_NFL_SIM_V4` (default OFF).
- **Margins: bar met.** With each season graded by a correction fitted without it, all margins 1-14 are inside sampling error (largest |z| 1.3 among 1-14). Total spread is no worse; margin spread is better.
- **Players: bar met against today's v3 (both switches off).** Against v3 with `PM_NFL_PLAYER_USAGE` on, receptions and receiving yards are clearly better, and **carries are clearly worse by 0.4%**.
- **Totals are still too narrow under 40**; `shape_v4.py`'s widening is still needed.

| margin | real | v3 | shipped (v3 + correction) |
|---|---|---|---|
| 3 | 14.81% | 9.53% | 13.99% |
| 6 | 6.87% | 4.69% | 6.41% |
| 7 | 8.54% | 9.28% | 8.40% |
| 10 | 4.67% | 6.22% | 4.78% |

## Why not 3 (2,869 games, in-sample diagnosis)
Overtime share: real 5.72%, v3 4.30%. Splitting each margin's gap at 5:00 left:

| margin | from how games arrive at 5:00 | from what the last five minutes do |
|---|---|---|
| 3 | +0.9 points | **+4.4** |
| 6 | -0.5 | **+2.7** |
| 7 | +0.5 | -1.3 |
| 10 | +0.4 | -1.9 |

By the lead at 5:00, share of games finishing on 3 (real, sim): tied 65% / 41%; 1-2 points 9.8% / 1.3%; 7 points 20.2% / 10.5%; 8-10 points 13.4% / 8.3%.

Play-rule ablation (in-sample, 60k draws; share of games at each margin):

| version | 3 | 6 | 7 | 10 | 14 |
|---|---|---|---|---|---|
| real | 14.81 | 6.87 | 8.54 | 4.67 | 5.05 |
| v3 | 9.59 | 4.80 | 9.22 | 6.20 | 5.27 |
| + late clock | 10.57 | 5.14 | 9.51 | 5.42 | 4.56 |
| + fourth down | 9.72 | 4.90 | 9.15 | 6.32 | 4.98 |
| + two-point | 10.26 | 3.98 | 9.57 | 6.24 | 5.45 |
| + overtime | 8.67 | 6.12 | 8.04 | 6.20 | 5.27 |
| all | 10.53 | 6.47 | 8.56 | 5.58 | 4.13 |

The best of these closes about a fifth of the gap on 3. A likely missing piece, **not tested**: a tied or barely-trailing team in field-goal range playing for the kick. The rules stay in `board_v3` (class `V4`) for research; they run only when passed explicitly. The last overtime-clock edit came after the ablation and was not re-measured.

## Judged: games (2016 to October 2026, 2,869 games, each tilted to the closing spread and total)
| winning margin | seen | v3 | v2 | v3+corr |
|---|---|---|---|---|
| 0 | 0.38% | 0.30% (z +0.9) | 0.20% (z +2.3) | 0.31% (z +0.7) |
| 1 | 4.50% | 4.63% (z -0.3) | 3.96% (z +1.5) | 4.36% (z +0.4) |
| 2 | 4.67% | 2.97% (z +5.4) | 3.78% (z +2.5) | 4.18% (z +1.3) |
| 3 | 14.81% | 9.53% (z +9.7) | 14.72% (z +0.1) | 13.99% (z +1.3) |
| 4 | 4.64% | 6.73% (z -4.5) | 4.76% (z -0.3) | 4.71% (z -0.2) |
| 5 | 4.46% | 2.57% (z +6.4) | 3.49% (z +2.8) | 3.91% (z +1.5) |
| 6 | 6.87% | 4.69% (z +5.5) | 5.97% (z +2.0) | 6.41% (z +1.0) |
| 7 | 8.54% | 9.28% (z -1.4) | 9.23% (z -1.3) | 8.40% (z +0.3) |
| 8 | 4.43% | 3.66% (z +2.2) | 3.70% (z +2.1) | 4.21% (z +0.6) |
| 9 | 1.71% | 2.64% (z -3.1) | 1.44% (z +1.2) | 1.88% (z -0.7) |
| 10 | 4.67% | 6.22% (z -3.4) | 5.52% (z -2.0) | 4.78% (z -0.3) |
| 11 | 2.06% | 4.92% (z -7.1) | 2.45% (z -1.3) | 2.42% (z -1.3) |
| 12 | 1.99% | 1.88% (z +0.4) | 1.60% (z +1.7) | 1.94% (z +0.2) |
| 13 | 1.99% | 3.87% (z -5.2) | 2.79% (z -2.6) | 2.29% (z -1.1) |
| 14 | 5.05% | 5.26% (z -0.5) | 4.73% (z +0.8) | 5.10% (z -0.1) |

| score | v3 | v2 | v3+corr |
|---|---|---|---|
| rps_m | 7.0766 | 7.0622 | 7.0527 |
| rps_t | 7.4028 | 7.4158 | 7.4022 |
| rps_tt | 10.2724 | 10.3001 | 10.2745 |
| D_m | 0.9159 | 0.8851 | 0.9461 |
| D_t | 1.1519 | 0.9079 | 1.1512 |
| D_h | 1.0314 | 0.8863 | 1.0426 |
| D_a | 1.0228 | 0.9094 | 1.0512 |
| mu_t | -0.0061 | 0.4144 | -0.0145 |
| rps_m minus v3 (95%) | - | -0.0144 (-0.0337, +0.0049) | -0.0239 (-0.0404, -0.0078) |
| rps_t minus v3 (95%) | - | +0.0130 (-0.0027, +0.0286) | -0.0005 (-0.0018, +0.0006) |
| rps_tt minus v3 (95%) | - | +0.0276 (+0.0080, +0.0468) | +0.0021 (-0.0110, +0.0144) |

Totals under 40 (287 games), D of total and total RPS, shape_v4 off then on: v3: D 1.347 / 1.003, RPS 7.5741 / 7.5353; v3+corr: D 1.342 / 0.999, RPS 7.5748 / 7.5364

(`v2` is the older board, shown beside. RPS: lower is better. D near 1 means the spread of outcomes is the right width.)

**shape_v4 under 40:** total D is 1.34 without the widening and 1.00 with it, so it stays.

## Judged: players (2025 and 2026 before November, squared error in the simulated game)
`v3` = both switches off; `usage` = `PM_NFL_PLAYER_USAGE` on; `shipped` = usage and `PM_NFL_SIM_V4` on. Intervals are 95%, bootstrapped by game.

| stat | rows | v3 | usage | shipped | shipped - usage | shipped - v3 |
|---|---|---|---|---|---|---|
| car | 1947 | 23.25 | 18.24 | 18.31 | +0.073 (+0.008, +0.137) | -4.942 (-6.047, -3.895) |
| passyd | 615 | 5810.67 | 5810.67 | 5817.26 | +6.585 (-7.468, +20.717) | +6.585 (-7.468, +20.717) |
| rec | 3789 | 4.17 | 4.08 | 3.98 | -0.097 (-0.130, -0.064) | -0.189 (-0.291, -0.087) |
| recyd | 3789 | 850.20 | 762.48 | 755.25 | -7.238 (-11.916, -2.532) | -94.959 (-119.553, -70.037) |
| rushyd | 1947 | 863.40 | 745.36 | 746.37 | +1.019 (-1.507, +3.583) | -117.021 (-146.187, -88.656) |

**Where 179.6's catch gain went:** team throws. The game gives its own number of completions for a spread and total, so the table's team volume never reached the players. Catch rate and the eight-player cap were not the cause. On the diagnosis rows (2024, even weeks, 1,492) the game's receptions error went 3.969 to 3.908 against the table's 3.911 (measured with the play rules on, before the fallback was chosen).

**Quarterback and top receiver, yards, same simulated game:** v3 0.41, usage 0.50, shipped 0.49; life .36. The link is already there in these draws (passing yards are the sum of receiving yards) and is **too strong**, not too weak. The .03 in the block is not what these draws show. No correction id was added.

**What the quarterback rebuild needs** (passing yards did not move; lean +7 yards): a point-in-time attempts and yards-per-attempt rate per passer; a yardage bank per passer; sack and scramble rates per passer; starter and backup availability; opponent pass defence.

## Versions tried (one was judged as declared)
1. Play rules: clock, fourth down, two-point, overtime, each alone and together (table above). Missed.
2. Team catch volume in the game. Kept.
3. Fitted margin correction, shrinkage 20 games a margin. **Judged and shipped.**

Deviations from the SPEC: some fourth-down, kick-now and two-point cells pool with a weight of 20, not the 200-play rule; the 2016-2020 downloads came minutes before the expert sheet was committed.

## Wiring
- `PM_NFL_SIM_V4` (default OFF). With it off, scores are byte-identical to `origin/main` (five spread/total pairs, 20,000 draws each). On, the model id gains `_mc1` and the stamp names `v4_params.json`.
- It acts on the draws path (`draws_adapter.py`) only. `price_board_v3` and the challenger that logs from it are unchanged.
- **For the window:** the weekly usage table must be built with `12_EXPLORATORY/nfl_sim_180/build_table.py <data_dir> <season> <week>`; a table without the volume block leaves catch shares as they were.
- Full slate (15 games, 20,000 draws), this Mac under load: 192 s off, 177 s on; process peak about 1.1 GB either way. That process also loads the study data, so it is **not** the box's producer footprint.
- Playoff sheet (an example matchup; the playoffs are not set): `PLAYOFF_SHEET_on.md`, with `PLAYOFF_SHEET_off.md` beside it.

## Not verified
- Nothing ran on the box; box memory and run time for the producer are unmeasured.
- Results from November 2026 on were not used (sealed), so there is no forward test.
- The player comparison used the margin correction fitted on all seasons, including the ones it graded (the games table did not).
- The alternate-spread correction is a reweighting of final scores: it does not change how any game is played.
- The playoff sheet's passer-receiver parlay reads high, per the link above.

## Method and failure modes
State-dependent play-by-play fitting, leave one season out, game-level bootstrap. Checked: centre stays the market's spread and total; no playoff ties; switch-off identity; pooled rule changes inside the window (not separated out: a remaining risk).

LIBRARY: M6 - a correct final-score shape did not come out of play rules fitted cell by cell; the fitted margin reweighting did, and it has to be applied to the draws so player and team legs stay on the same game.
