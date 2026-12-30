# W186.3 — cold and hot stretches, and one set of minutes

Judged once on 2026-12-29. Declared rule and judge construction: `SPEC.md`. Full tables: `JUDGE.txt`.

## Verdict

**The bar was not met. `PM_NBA_SETTLED_FORM` stays OFF, nothing live changes, and the block is not finished.**

| Bar | Result |
|---|---|
| Stars in a cold week miss by less than with TRIES alone, 90% interval below zero | **failed**: points squared miss 68.556 to 70.133 (+1.577 [-0.100, +3.254]), 710 rows |
| All players no worse on any stat | **failed** on threes (+0.003 [+0.002, +0.004]); points +0.041 [-0.009, +0.092]; rebounds better; assists level |
| Stars 20+ and 25+ within 2 points of what happened | 25+ passes (38.8 happened, 38.1 said); **20+ fails** (61.4, 57.5) |
| Margin and total identical | passed (every game, total, spread and team-total row) |
| Under 300 MB | passed (285.1 MB; 285.8 without the switch) |

"Give stars the season average" is **not** supported: on cold-star points the season average misses by 72.607, worse than TRIES (68.556).

## Where the fault was

**Mostly the game draw, not the form term.** The draw trims expected minutes for blowouts around a margin of 4. About 77% of draws in the Jokic
game are over that line, so nearly every star loses minutes. It takes about 1.5 points off a star's mean on the judge seasons (2.3 on the
diagnosis seasons). Expected minutes before the trim were already right for settled stars.

The form rule itself overshoots cold stars. Mean said minus actual points, cold stars (read after the judge; descriptive):

| Season ending | TRIES, no trim | Rule | TRIES on the board (trimmed) |
|---|---|---|---|
| 2024 | -0.40 | +1.00 | -1.88 |
| 2025 | -0.20 | +1.14 | -1.67 |
| 2026 (seen) | -0.27 | +1.36 | -1.69 |

So the pilot's reading (cold stars land near their season) did not hold on 710 judged rows once minutes were not trimmed.

## Group table: squared miss, TRIES to the rule (2023-24 + 2024-25, prop price, lower is better)

| Group | Rows | Points | Rebounds | Assists | Threes |
|---|---|---|---|---|---|
| all | 36,428 | 41.213 → 41.255 | 6.779 → 6.772 | 3.900 → 3.899 | 1.826 → 1.829 |
| stars | 7,724 | 64.202 → 64.397 | 7.418 → 7.387 | 6.303 → 6.295 | 2.487 → 2.502 |
| stars, cold | 710 | 68.556 → 70.133 | 7.266 → 7.147 | 6.963 → 6.997 | 2.511 → 2.569 |
| stars, hot | 1,255 | 65.992 → 66.033 | 7.197 → 7.194 | 6.351 → 6.349 | 2.551 → 2.565 |
| stars, level | 5,759 | 63.275 → 63.333 | 7.485 → 7.459 | 6.211 → 6.197 | 2.470 → 2.480 |

**Against what the board does today** (TRIES with the trim → the rule with the trim centred): points all -0.701 [-0.862, -0.541], stars -1.957
[-2.640, -1.273], cold stars -1.525 [-4.670, +1.619]; rebounds and assists better; threes worse (+0.005 [+0.001, +0.009]).

**2025-26 (already seen)** is worse for the rule than the judge seasons: points all +0.161 [+0.084, +0.237], stars +0.801, cold stars +2.290.
No-report minutes give the same answer as reported minutes.

## Tails for stars (percent: said against happened)

| Group | Line | Happened | TRIES | Rule | TRIES on the board |
|---|---|---|---|---|---|
| stars | 20+ | 61.4 | 55.7 | 57.5 | 49.9 |
| stars | 25+ | 38.8 | 36.3 | 38.1 | 30.6 |
| stars | 30+ | 21.4 | 21.7 | 23.2 | 17.1 |
| cold | 20+ | 61.8 | 55.4 | 60.7 | 49.6 |
| cold | 25+ | 41.0 | 35.9 | 41.0 | 30.2 |
| cold | 30+ | 23.0 | 21.2 | 25.3 | 16.7 |

## One set of minutes (GG-2203): two are kept for now

Removing the trim's second cut (`blow_center`) helps points (-0.451 [-0.582, -0.320]), rebounds (-0.067) and assists (-0.042) and hurts threes
(+0.006 [+0.003, +0.009]). The bar says no worse on any stat, so by the letter the two stay. The likely reason for threes: our threes mean already
runs 0.03 to 0.06 high, and the trim happens to offset it. The centred trim is inside the same OFF switch.

## Distance to Kalshi (2025-26 quotes 60 minutes before tip, already seen; 14,507 of 14,661 matched)

Mean |ours - mid| in cents:

| Group | TRIES | Rule | TRIES on the board | Rule on the board |
|---|---|---|---|---|
| all | 6.85 | 6.76 | 8.70 | 6.76 |
| stars | 7.05 | 6.88 | 9.25 | 6.88 |
| stars, cold | 7.67 | 7.38 | 9.99 | 7.38 |

Squared miss against the result (x1000), all rows: TRIES 242.0, rule 242.0, board today 245.0, Kalshi 238.6.

## Jokic, 12-28 (season 23.24 points in 35.62 minutes; last five 18.20 in 32.40)

| Step (`trace_jokic_1228.txt`) | Minutes | Points |
|---|---|---|
| season | 35.62 | 23.24 |
| expected minutes | 33.32 | 21.88 |
| opponent | 33.32 | 21.13 |
| tries factor 0.918 (form -0.026, opponent -0.056) | 33.32 | 19.40 |
| absences, follow the game | 33.86 | 20.00 |
| board draw, with the blowout trim | | **18.43** (20+ .390, 30+ .057) |
| board draw, no trim | | 19.80 |
| switch ON | 35.05 | 21.43 (20+ .575, 30+ .127) |

Market as printed in 185.4's log: 20+ .75/.77, 30+ .28/.30. He scored 32.

## The 12-28 slate, before and after (`SLATE.txt`: 4 games, 1,556 rows)

- Engine price moved 0.1c or more on **862** rows (points 181, rebounds 207, assists 150, threes 180, PRA 144). Game, spread, total, team total,
  winning margin, blocks and steals: 0.
- **Arms changed: 0** (every row is NO_BET before and after). Engine routes changed: 0.
- **The routed player-prop price did not move for points, assists, threes or PRA.** A prop row routes on `prop_shape_p`, a shape fit to the
  market's main rung, not on the engine price. Only 160 rebounds rows moved (max 5.65c). Jokic's routed 20+ is .737 before and after.
- Candidate model side changed on 63 rebounds rows: **31 real** and 32 float noise (GG-2212).

So a better player mean from the engine reaches the logged engine price and the joint pairs, and does **not** reach the side a points prop would
take. The block assumed it did.

## Travelled

Nothing decides differently: the switch is OFF, and ON it moves 0 arms. Down: engine prices for every NBA player line and pair (only when ON).
Across: the football and hockey star check was **cut** for time. Back up: each row carries `form_parts` (season, form, minutes) when ON.

## Next, in order

1. A trim-only switch (`blow_center` on its own) with its own judge. It is the larger effect (all points -0.743 against TRIES with trim). Fix the
   threes high bias first, or the same bar fails again.
2. Decide whether a prop row should route on the engine price at all for some players, or only on the shape price. Until then no engine change
   moves a prop's side.

## Not verified

- The minutes raise was not checked on players on a minute limit or coming back from injury.
- The tries coefficients were fit on 2021-22 to 2023-24, so 2023-24 is partly in sample; other price constants may be fit on data through 2025.
- The judge approximates the trim (one game's blowout share, 0.37); the `vac` and `rest` terms are left out of both sides.
- Nothing was run on the server.

## Method

M1, M2 (level shift run beside the rule), M10. Failure modes checked: a weight fit on all players used on stars (groups scored apart); a better
mean with worse tails (20+/25+/30+ read); role change read as a cold streak (minutes and shooting carried as two parts); minutes counted twice
(step 4); scoring on fit dates (judge seasons apart from fit, with the 2023-24 caveat above). Other versions tried: `fit.py`, `FIT.txt`.

LIBRARY: M10 - before judging a player mean, check which price the row actually routes on; an engine change can move 862 rows and no side.
