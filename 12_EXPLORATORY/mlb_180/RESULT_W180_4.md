# W180.4 — baseball: one simulation, ready for March (2026-12-25)

## Verdict
The challenger is built, frozen and prices a slate end to end. Home win rate meets the bar. **The hitter bar is missed:** hits and total bases are still about 1 point of chance too high in 2026 (they were about 3). Park helped every measure but none clearly at 95%. Against the engine with a simple level shift, the challenger is no better on hitters and not clearly better on games.

| Bar | Result |
|---|---|
| Home win inside sampling error, 2024 / 25 / 26 | **Met** for the priced rate |
| Hits and total bases bias inside sampling error, 2026 | **Missed** |
| Prices a slate end to end | **Met** (`slate_2026-09-23.md`) |

## Trips were the main hitter fault (step 2)
300 games of 2026: hit 1+ bias +3.0 pts (engine), +2.5 (measured base running), +0.8 (plus removal), +0.7 (plus home field). Starter trips per game: 4.23 → 4.06 → 4.05 against 4.02 real. Removal hazard is by trip, spot, home/away and margin from 2024-25, spot shrunk to the (trip, home, margin) pool with k = 100 (SPEC says "spot group"; the code uses the nine spots this way). The home ninth is not played when ahead. Full table by side, spot and margin: `trips_2026.csv`.

| Spot | Real PA | Sim, no removal | Sim, removal (300 games) |
|---|---|---|---|
| 1 | 4.48 | 4.66 | 4.52 |
| 9 | 3.46 | 3.78 | 3.50 |

## Hitters, 2026 (43,718 starter rows; bias = priced minus real)
| Line | Real | Bias engine | Bias challenger (95%) | Bias level shift | Log loss engine / challenger / shift |
|---|---|---|---|---|---|
| Hit 1+ | .607 | +.033 | +.011 (.006, .016) | +.007 | .66705 / .66475 / .66474 |
| 2+ hits | .215 | +.025 | +.005 (.001, .010) | +.004 | .51559 / .51364 / .51381 |
| TB 2+ | .350 | +.030 | +.009 (.004, .015) | +.006 | .64334 / .64144 / .64143 |
| HR 1+ | .115 | +.008 | +.002 (-.001, .006) | +.003 | .34962 / .34932 / .34933 |
| K 1+ | .611 | +.040 | +.016 (.011, .020) | +.006 | .64681 / .64366 / .64328 |

Better than the engine on all but home run; **equal to the level shift on every line** (every interval crosses zero). What is left: starters still get 0.9% too many PA and hit 0.8% too often per PA, so about half is trips and half is rates. Strikeouts are a rate problem still open. Level shift fit on 2024-25 is itself outside sampling error on four of five lines.

Adds up (M6): team PA 37.98 sim, 37.85 real; starter hits .890 / .875; total bases 1.465 / 1.436.

## Home field (step 3)
| Season | Real | Engine sim | Sim with home field | Priced | Priced minus real (95%) |
|---|---|---|---|---|---|
| 2024 | .522 | .499 | .521 | .533 | -.006, +.030 |
| 2025 | .543 | .500 | .522 | .534 | -.027, +.012 |
| 2026 | .529 | .500 | .526 | .538 | -.010, +.028 |

The unpriced sim in 2025 is just outside (-.040, -.001). **Kept, a judgement call:** it meets the bar and fixes the simulation itself, but game error without it is the same (40.4719 vs 40.4725; the equation's intercept can absorb the edge — the priced home rate without it was not computed) and hitter log loss is mixed (better on 2+ hits, worse on home run).

## Park (step 4) — totals only
2015-2026 schedule pull was not refused. Shrunk park effects in total runs for 2026: Coors +2.48 (shrink .93), Fenway +.91, GABP +.55, Chase +.53 ... Busch -.59, Petco -.61, Tropicana -.62, Citi -.82, T-Mobile -.99; Kauffman rebuilt in 2026 = 0. The total equation applies 0.54 of the effect (Coors moves the price +1.33). Table: `park_table.csv`.
Rebuild years are from announcements, not measured: [Kauffman 2026](https://www.mlb.com/royals/news/effect-of-new-kauffman-stadium-dimensions-for-2026), [Camden 2025](https://www.mlb.com/news/effect-of-camden-yards-new-dimensions-for-2025) and [2022](https://www.mlb.com/news/orioles-push-back-camden-yards-left-field-fence), [Comerica](https://mlb.com/news/tigers-feel-out-comerica-park-s-new-outfield-dimensions), [dimension changelog](https://baseballsavant.mlb.com/changelog/2025-08-01-ballpark-dimensions-walltimore). loanDepot 2020 and Oracle 2020 are partly from memory, unverified; loanDepot also changed in 2016, which is not coded.

## Games, judged once on 2026 (2,429; equations fit on 2025; margin SE + total SE, lower is better)
| Version | Sum SE | Challenger minus it (95% by date) |
|---|---|---|
| Challenger | 40.47 | |
| Without park | 40.57 | -.09 (-.22, +.03) |
| Without home field | 40.47 | +.00 (-.04, +.04) |
| Level shift of engine | 40.59 | -.12 (-.32, +.08) |
| W179.5 version | 40.57 | -.09 (-.22, +.03) |
| Engine as is | 41.44 | -.97 (-1.36, -.62) |

**Park kept, a judgement call:** the SPEC did not set a threshold for "helps". Total SE, distance to Kalshi and the park-by-park gap all improve; none of the accuracy gains is clear at 95%. The forward log carries `no_park` so 2027 can say, though one season cannot power it (about 6,000 games).

## Distance to Kalshi (third use of the 2026 quotes: description only; 1,030 games)
| | Engine | W179.5 | No park | Challenger |
|---|---|---|---|---|
| Total runs, rms gap | 1.30 | .96 | .96 | .87 |
| Margin, rms gap | .60 | .44 | .44 | .44 |
| Rms of park mean gap | .98 | .51 | .51 | .35 |
| Colorado mean gap | 2.73 | 1.77 | 1.80 | .59 |
| Seattle | -.11 | -.71 | -.72 | -.18 |
| Boston | .82 | .34 | .33 | -.13 |

Arizona gets worse (-.14 → -.33). Brier after 07-15, challenger / no park / W179.5 / Kalshi: winner .2434 / .2432 / .2423 / **.2387**; total .2463 / .2466 / .2466 / **.2447**. Kalshi is still better on both; on winners the challenger is slightly worse than W179.5.

## What was built
`mlb_engine/player_trips.py`, `mlb_engine/challenger_2027.py`, `scripts/run_mlb_challenger_2027.py` (nothing schedules it), `tests/test_mlb_challenger_w180_4.py` (9), frozen files in `frozen/` (2027, and a 2026 demo equal to the judged version), DRAFT `05_RESEARCH_EXPERIMENTS/EXP_MLBCH27_FORWARD_PREREGISTRATION_DRAFT_2026-12-25.md`. `team_form_mlb.py` was not edited. No new switch, cron line or live component.

Only the version declared in `SPEC.md` was judged; no other version was tuned and tried. `run`, `rm`, `no_park` and `no_home_field` are pieces of it, shown above.

## March list (all due 2027-03-18; replaces W179.5's; opening day 2027-03-25 unverified)
| # | What | Status |
|---|---|---|
| 1 | Refresh the event store off the server, rebuild tables | open |
| 2 | Approve and freeze EXP-MLBCH27 | DRAFT written; operator |
| 3 | **Pre-game lineups and probable starters** into the runner; it reads lineups as played today, so it cannot log a forward row | open, the biggest gap |
| 4 | Team ratings and starter strikeout change as of each day | code takes them from the store; daily route open (Stats API has refused the box before) |
| 5 | Challenger runner beside the frozen engine | written, unscheduled, not timed on the box |
| 6 | Frozen 2027 coefficients (tables, removal, home field, park) | done |
| 7 | Check park changes for 2027 (a new shape or venue is a list edit, then a new freeze) | open |
| 8 | Scheduling install, only on the operator's approval by name after box memory is green | operator |
| 9 | Hitter rate fault (strikeouts, hits per PA); a new version and a new file | open R&D |

## Limits and not verified
- 2026 has been used before (W179.5, and Kalshi twice); the 2027 test is the first clean read.
- Lineups are as played. `PAHistory` in the frozen engine uses handedness from all appearances including later ones (a minor look-ahead).
- Weather, umpires, bullpen availability: not held, not used.
- Server memory and run time: not measured. Opening day and season end: not verified.

## Methods
M2 (trips first, then rates; many-year park factors), M6 (hitters add up to the team: checked above), M10 (frozen file and hash; DRAFT only, nothing frozen as a test yet). M1: calibration was read as bias at each line (1+, 2+), **not** as a reliability table by probability level. Failure modes checked: a ninth hitter given the leadoff man's trips (by-spot table), a home edge added to the final score by hand (it is in the plate-appearance odds; the game equation's intercept is refit on top), a one-season park factor (ten seasons, shrunk). No separate search for current best practice was recorded beyond the park-change sources.

LIBRARY: M2 - fix trips before rates: removal by trip, spot, home/away and margin cut the hit bias from 3 points to 1, but did no better than a level shift on log loss, so always run the level shift as the comparator.
