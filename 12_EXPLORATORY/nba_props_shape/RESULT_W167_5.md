# W167.5 — NBA props: why the engine loses on points, threes and assists, and the player-layer correction (REPORT ONLY)

Code: `w167_5.py` (fit / select / diagnose / score), numbers in `result_w167_5_{select,diagnose,nba}.json`, correction in `nba_engine/joint.py` as version **`w167_5_nba_a`** (default `base` unchanged; `prop_shapes.py` not edited). Same 177 games as W166.4; the later set (tips from 2026-04-02) is the same 3,814 rungs / 90 games, and `base` reproduces W166.4's log losses to four decimals.

## Cause
The engine's player means were low: on the later dates it averaged 11.18 points per player-game against 12.83 actual (threes 1.25 vs 1.47, assists 2.75 vs 3.04, rebounds 4.29 vs 4.64). The input minutes were not the reason (expected 25.45 vs actual 25.66). The layer did three things to the trailing numbers it was given:
1. **Absent teammates kept their share of the points** (allocation, so per-minute rate). Rosters carry about 250 expected minutes and more trailing points than the team scores; about 25 of those points per team belong to players who did not play.
2. **Blowout minutes were taken twice**: trailing minutes already contain the average blowout.
3. **Threes were drawn as Binomial(points // 3, q)** with q set for points / 3, which loses up to two points of every game.

### Log-loss miss against the mid, later dates
| stat | miss (engine − mid) | level (removed by holding the main rung at the mid) | shape and other | level removed by `w167_5_nba_a` | level still there |
|---|---|---|---|---|---|
| points | .050 | .042 (85%) | .008 (15%) | .020 (39% of miss) | .024 (47%) |
| threes | .059 | .044 (75%) | .015 (25%) | .017 (29%) | .030 (51%) |
| assists | .045 | .037 (82%) | .008 (18%) | .007 (16%) | .031 (69%) |
| rebounds | .019 | .008 (41%) | .011 (59%) | .001 (5%) | .006 (33%) |

**The largest share for points, threes and assists is level: the player's mean.** Which fix moved which stat (earlier dates, raw engine log loss): points — absent teammates .008, blowout .006; threes — the three floor .006; assists — blowout .013; rebounds — blowout .005.

### Minutes error against per-minute rate error (player mean, later dates, after correction)
Squared error of the mean = minutes part + per-minute-rate part + cross term.
| stat | total | minutes | rate | cross |
|---|---|---|---|---|
| points | 47.4 | 11.6 (24%) | 32.2 (68%) | 3.7 |
| rebounds | 7.83 | 1.91 (24%) | 5.81 (74%) | 0.11 |
| assists | 5.26 | 0.86 (16%) | 4.19 (80%) | 0.21 |
| threes | 1.95 | 0.23 (12%) | 1.67 (85%) | 0.06 |

The rate part includes each game's own shooting luck, which no model removes, so it is not a measure of what is fixable.

### Shape (variance and zero mass, after correction; earlier / later)
| stat | actual squared error ÷ engine variance | share of zeros, engine / actual |
|---|---|---|
| points | 1.33 / 1.63 (too narrow) | .6% / 5.6% — .6% / 3.6% |
| rebounds | 0.99 / 1.14 | 5.9% / 6.9% — 6.0% / 5.6% |
| assists | 1.01 / 1.27 | 17.6% / 18.1% — 17.1% / 14.1% |
| threes | 0.90 / 1.03 | 35.7% / 36.3% — 35.9% / 35.0% |

Points are too narrow with too little mass at zero. Not fixed here: with the level held at the mid, the engine already ties the best generic shape on points.

## The correction, `w167_5_nba_a`
- `avail`: each draw puts each teammate in or out of the points split with a probability set by the consecutive team games he has just missed: 0 → .917, 1 → .532, 2 → .337, 3+ → .149 (fitted on 963 games before 2026-03-20). A player's own draws stay conditional on playing.
- `blow_center`: the blowout factor is divided by its mean over the draws.
- `three_floor`: q is rescaled so the player's mean threes survive the floor.

Chosen among all 8 on/off combinations on tips before 2026-04-02 (4,962 rungs): all three on, raw log loss .4720 → .4619, main-rung-held .4461 → .4452.

## Re-score, later dates
Log loss / Brier. `engine+` = corrected; `+rung` = corrected shape with the main rung held at the mid; `generic` = best generic family chosen on the earlier dates.
| stat | rungs / games | engine | engine+ | engine+ rung | generic | mid |
|---|---|---|---|---|---|---|
| points | 1,173 / 88 | .4767/.1469 | .4571/.1428 | .4335/.1351 | .4345/.1354 | .4267/.1333 |
| rebounds | 1,171 / 84 | .5002/.1601 | .4993/.1603 | .4931/.1589 | .5155/.1635 | .4813/.1555 |
| assists | 776 / 84 | .5275/.1692 | .5205/.1675 | .4895/.1575 | .4790/.1544 | .4826/.1556 |
| threes | 694 / 69 | .5043/.1565 | .4872/.1521 | .4570/.1435 | .4453/.1406 | .4449/.1404 |
| pooled | 3,814 / 90 | .4993/.1573 | .4884/.1549 | .4675/.1485 | .4704/.1488 | .4581/.1460 |

Δ log loss (Δ Brier), 90% game-clustered; negative = first better.
| stat | engine+ − engine | engine+ − mid | engine+ − generic | engine+ rung − generic | engine+ rung − mid | generic − mid |
|---|---|---|---|---|---|---|
| points | **−.020 [−.032, −.007]** (−.004) | +.030 [+.014, +.048] (+.010) | +.023 [+.006, +.040] (+.007) | −.001 [−.008, +.007] (.000) | +.007 [−.002, +.016] (+.002) | +.008 [+.001, +.015] (+.002) |
| rebounds | −.001 [−.008, +.006] (.000) | +.018 [+.000, +.037] (+.005) | −.016 [−.054, +.016] (−.003) | **−.022 [−.048, −.002]** (−.005) | +.012 [−.000, +.026] (+.003) | +.034 [+.006, +.069] (+.008) |
| assists | −.007 [−.017, +.002] (−.002) | +.038 [+.016, +.062] (+.012) | +.041 [+.017, +.070] (+.013) | +.011 [−.003, +.025] (+.003) | +.007 [−.004, +.018] (+.002) | −.004 [−.014, +.008] (−.001) |
| threes | **−.017 [−.030, −.004]** (−.004) | +.042 [+.017, +.069] (+.012) | +.042 [+.014, +.069] (+.012) | +.012 [−.005, +.025] (+.003) | +.012 [−.003, +.027] (+.003) | .000 [−.015, +.020] (.000) |
| pooled | **−.011 [−.018, −.004]** (−.002) | +.030 [+.019, +.042] (+.009) | +.018 [+.003, +.032] (+.006) | −.003 [−.012, +.005] (.000) | +.009 [+.003, +.016] (+.003) | +.012 [+.003, +.023] (+.003) |

## Routes (unchanged)
- **Points: ride the market.** The correction closes 39% of the unanchored miss; the engine still does not reach the mid. n 1,173 / 88.
- **Rebounds: ride the market, engine shape at the market's level as the filter / sizing input.** Still better than the best generic family. n 1,171 / 84.
- **Assists: ride the market; generic NB suffices.** n 776 / 84.
- **Threes: ride the market.** n 694 / 69.
- For any use of the unanchored engine mean as a tree input, `w167_5_nba_a` is the better version on points and threes. Hypothesis "the corrected engine prices props better than the mid": closed (W167.5, parked for R&D).

## Not verified / limits
- One fortnight at the end of 2025-26 (rest, clinched seeds), where absences are unusually common. No 2026-27 game. The play rates and the gain from `avail` may be smaller mid-season.
- The diagnosis that suggested the three corrections was first run over both date halves pooled, and W165.4 / W166.4 had already scored these later games. Only the on/off choice and the play rates were restricted to earlier data. Treat the later-date gain as a development result, not a fresh test.
- `avail` is a box-score stand-in for an injury report (no point-in-time report is stored for 2025-26). It applies to points only; rebounds, assists and threes of absent teammates are not reallocated (they are not team-capped in this layer).
- Player-specific mean error that remains (most of the miss) was not traced to a factor. An earlier diagnostic with actual minutes (look-ahead, uncorrected engine) beat the market's mean on squared error, which points at rotation and injury news; that is not tested here.
- `p_play` is set only by `w167_5.py`. No live input builder sets it, so selecting the version live today gives `blow_center` and `three_floor` only.
