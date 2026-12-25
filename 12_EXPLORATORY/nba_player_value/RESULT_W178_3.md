# W178.3: player value times absence (2026-12-24)

**Verdict: the value shift failed the wave's pass rule.** Squared error of the margin, 2022-23 to 2024-25, pooled 3,642 games:
**+0.24 [-0.31, +0.79]** against no shift (below zero is better; standard error 0.29), below zero in 1 of 3 seasons. At this size
of sample it is too small to see in either direction. Nothing ships on. Minutes stay the measure; 177.1 stands as it is.
The roster rule (GG-2181) is built, tested and OFF. Hypothesis closed for this version, parked for R&D.

SPEC.md was committed (347c9ce) before any data was pulled. No score of a game on or after 2026-11-01 was used.

## Pass rule, margin

| Sample | n | Change in squared error | 95% interval |
|---|---|---|---|
| Pooled 2022-23 to 2024-25 | 3642 | +0.236 | -0.314 to +0.785 |
| 2022-23 | 1214 | -0.471 | -1.053 to +0.078 |
| 2023-24 | 1215 | +0.081 | -0.790 to +0.936 |
| 2024-25 | 1213 | +1.098 | -0.314 to +2.334 |
| 2025-26 (seen before) | 1213 | +0.224 | -0.675 to +1.132 |

2025-26, the 896 games with a Kalshi price: engine 220.81, with shift 220.86, Kalshi 202.33.

## The number for Earl: games with a top-40 player out

| Sample | n | Error (RMSE) without | with | Change in squared error |
|---|---|---|---|---|
| A top-40 player out | 910 | 13.614 | 13.594 | -0.56 [-2.40, +1.23] |
| No top-40 player out | 2732 | | | +0.50 [+0.05, +0.95] (worse) |

With a star out the shift moves the margin 0.70 points on average and leaves the error about where it was. The games with no
star out got slightly worse.

## How much of a star's value the minutes already carried

- On the games it was fitted on, what is left of the margin after the engine follows value missing with a slope of 0.42
  [0.07, 0.75] per point of value. Read loosely: the minutes-based absence carries about 60% of a player's value. That slope
  does not hold up out of season, which is why the pass rule fails.
- Kalshi does not move more for value than the minutes engine does: Kalshi minus engine on value missing, 2025-26, slope
  -0.03 [-0.31, +0.19] (n 896); top-40 out, +0.12 [-0.18, +0.36] (n 203).
- Where the two teams' missing value differs by 2 points or more (372 games, mean gap 3.1), the engine's miss averages 0.58
  points toward the healthier side. Noisy.

These are post-hoc (`diagnose.py`) and judge nothing.

## Totals: the declared version is much worse, and the cause is my design

Pooled +6.06 [4.30, 7.94]; top-40 out +10.30. The total regressor (summed minutes out) is not centred and the fit has no
intercept, so it soaked up each season's bias in `eng_total` (mean miss +2.56 in 2023, -0.99, -0.72, -1.30) and carried it to
other seasons. The values file therefore ships **total weights of zero**; `shift.csv.gz` keeps the declared version as judged.
Centred after the fact it is still worse (+2.89 [1.38, 4.55]).

## Other versions (listed, not judged)

| Version | Margin pooled | 2023 / 2024 / 2025 / 2026 | Top-40 out | Total pooled |
|---|---|---|---|---|
| Declared (value and minutes) | +0.236 | -0.47 / +0.08 / +1.10 / +0.22 | -0.56 | +6.06 |
| Value only | +0.176 [-0.31, +0.67] | -0.37 / -0.33 / +1.23 / -0.22 | -0.29 | +2.41 |
| Minutes only | +0.414 [+0.17, +0.67] | +0.18 / +0.15 / +0.91 / -0.11 | +0.65 | +5.97 |

## The values

Fixed on 2020-21 and 2021-22 only: ridge 8000, replacement about -0.30 points per 100, pace 99.66. **The ridge sits at the
top edge of the grid declared** (errors fall 4992 at 500 to 4966.4 at 8000, nearly flat at the end); a wider grid was not tried.
4,840 of 4,855 games had a report.

Top 20 as of 2026-02-01: Jokic 6.57, Gilgeous-Alexander 6.44, Antetokounmpo 4.37, Leonard 4.16, Derrick White 3.90,
Mitchell 3.81, Caruso 3.63, Doncic 3.59, Tatum 3.44, Amen Thompson 3.42, Butler 3.39, Wembanyama 3.38, Holmgren 3.36,
Irving 3.27, Haliburton 3.22, Gobert 3.19, Jarrett Allen 3.09, Durant 2.94, Siakam 2.84, Embiid 2.84.

Ten biggest movers since 2025-10-21: Diabate -0.28 to 1.84, Gary Trent 0.06 to -1.97, Champagnie -0.10 to 1.66, Jarace Walker
-0.70 to -2.38, Brandon Miller -0.67 to 0.94, Wembanyama 1.83 to 3.38, Queta 0.69 to 2.24, Tre Mann -0.67 to -2.20,
Amen Thompson 1.94 to 3.42, Ighodaro -0.19 to 1.28.

## Five games

`FIVE_GAMES_VALUE.md`. Kawhi Leonard out: the Clippers' winner price goes 0.479 today, 0.527 with 177.1's news, 0.488 with
value added (Kalshi 0.255). Stars and role players are priced apart (Leonard -1.42 to their team's margin, Harper -0.29,
Kornet -0.23). The fitted shift also hands a little back for each minute out, so a near-replacement player out moves the price
slightly **toward** their own team. The "today / all play / news" columns differ a little from 177.1's committed table because
the event data release changed since.

## 177.1 reproduced

Spread Brier against today's engine: mine -0.0071 [-0.0104, -0.0037] on 1,213 games; committed -0.0067 [-0.0101, -0.0032] on
1,130. Same sign and size. The game count differs; I believe a newer data release, not investigated.

## Wiring

- `nba_engine/player_value.py`: `shift(home, away, game_date, as_of, inputs)` returns `{"margin","total","why"}` and never
  raises. **178.4 has to add `inputs["who_out"]`** (the block's input keys carry no out list); without it the shift is zero with
  the reason given. It also returns zero for a game on or before the values' date (2026-06-13).
- `compose()` already passes the names out (`meta["who_out"]`), so it was not changed for that.
- `player_values.json`: 1,096 players, through 2026-06-13. It has no 2026-27 game in it, so rookies are at replacement.

## Roster rule (GG-2181)

`PM_NBA_ROSTER_MOVED`, default OFF, wraps the older props path's roster. On real 2025-26 boxes (2026-03-01): off, Harden is
listed on LAC and Davis on DAL; on, neither is. On the box's latest saved slates (box through 2026-12-23, read only):

| Slate | Markets | Rows removed | Teams whose roster changes | Probabilities that change | Mean / max change |
|---|---|---|---|---|---|
| 12-22 | 370 | 0 | 2 of 6 | 104 | 0.026 / 0.170 |
| 12-23 | 2759 | 0 | 13 of 30 | 1142 | 0.021 / 0.222 |
| 12-25 | 819 | 0 | 2 of 10 | 162 | 0.025 / 0.206 |

It removes **no rows**, because Kalshi does not list the players it drops. What it changes is their former teammates' prices.
Traded since October and caught on 12-23: Michael Porter Jr., Aaron Gordon, Derrick Jones Jr., Kris Dunn, Rui Hachimura,
Dejounte Murray, Jordan Poole, Trey Murphy III, Jalen Green.

Before anyone turns it on:
- It changes EXP-047's probabilities (pre-registered, frozen model hash, hash unchanged by this wrapper), and
  `run_props_arm_orders.py` reads those rows for demo orders. Turning it on is a dated operator call.
- It also drops a player absent from their team's last 10 games. A player returning after that is left out until they have
  played once, even if tonight's report lists them as playing. Some of today's drops are long injuries, not trades.
- A traded player who has not yet played for the new team is caught only after 10 games of the old one.

## Not verified

- Nothing ran on the box. The switch was never on there.
- `shift()` has not run inside 178.4's live inputs.
- The joined fit with 178.1 and 178.2 is the window's.
- The ridge beyond 8000, and any total version with an intercept.

## Sources for the expert sheet

See SPEC.md.
