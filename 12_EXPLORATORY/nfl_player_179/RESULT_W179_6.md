# W179.6 — the football player model (result, 2026-12-24)

**Verdict: built, wired, left OFF.** The player model behind the switch beats today's on 2025 and 2026. The simulated game the switch
produces is only clearly better on receiving and rushing yards. Passing yards do not change. It is not ready for the playoffs.
No bet, arm or profit was tested. No real capital; Kelly unchanged.

## 1. The model (expected numbers, player by game) — passes 3 of 4
Fit on 2021-24; judged on 2025 and on 2026 before 11-01 (380 games). Squared error, today → new, clustered by game.

| stat | 2025 | 2026 | pooled change [interval] |
|---|---|---|---|
| targets | 4.770 → 4.432 | 5.529 → 5.159 | -0.346 [-0.424, -0.267] |
| receptions | 2.966 → 2.675 | 3.428 → 3.066 | -0.310 [-0.373, -0.247] |
| receiving yards | 547.4 → 509.6 | 610.7 → 561.6 | -40.9 [-51.4, -30.1] |
| carries | 9.815 → 8.077 | 11.356 → 8.993 | -1.903 [-2.382, -1.446] |
| rushing yards | 377.5 → 350.4 | 353.8 → 317.3 | -29.5 [-42.4, -16.8] |
| pass attempts | 81.73 → 75.82 | 86.62 → 81.96 | -5.6 [-11.3, +0.5] |
| passing yards | 5879.8 → 5672.7 | 5490.8 → 5359.2 | -185.8 [-518.4, +158.3] |
| touchdowns | .232 → .222 | .248 → .236 | -0.011 [-0.014, -0.008] |

## 2. The simulated game (what the switch actually outputs) — 2 of 4, BAR NOT MET
Same seasons, 2,000 draws a game, rows both arms price and the player played (`sim_grade.py`, `sim_grade.json`).

| stat | rows | today → switch on | change [interval] | lean (ours - actual) |
|---|---|---|---|---|
| receptions | 3790 | 4.169 → 4.077 | -0.092 [-0.208, +0.023] **not clear** | -0.17 → +0.25 |
| receiving yards | 3790 | 850.0 → 762.3 | -87.7 [-114.1, -60.4] | -3.05 → +1.49 |
| rushing yards | 1947 | 863.4 → 745.4 | -118.0 [-147.3, -89.6] | -6.56 → -3.34 |
| passing yards | 615 | 5810.7 → 5810.7 | 0 (switch does not touch it) | +6.9 |

Today's draws here have no availability step; the new arm knows who the report lists as out, and its passer is the schedule file's starter.
Both favor the new arm. Errors are larger than in table 1 because the draws price only the top eight players a team.

## 3. Against Kalshi
Distance from our expected number to the one Kalshi's 2025 ladders imply (30 games, weeks 15-17; uses the model, not the draws):
receptions .766 → .552 (change -.215 [-.304, -.115]); receiving yards 6.64 → 5.77 (-0.87 [-1.81, +0.13], not clear); rushing yards
7.73 → 6.52 (-1.21 [-2.65, +0.11], not clear); passing yards **not measured** (no usable ladders).
Against outcomes on those rows (squared error today / new / Kalshi): receptions 3.99 / 4.00 / 3.97; receiving 706 / 699 / 686; rushing 654 / 681 / 679.
Touchdown log loss: all 274 judge rows, old .5389, Kalshi .5085 (W175.1 reproduced). On the 260 the new model prices: Kalshi .5000,
old .5305, new .5180; new - old -.0125 [-.037, +.011] not clear; new - Kalshi +.018 [-.003, +.039]. 105 newly priced rows: new .3296, Kalshi .3235.

## 4. Layers (held out inside 2021-24; squared error tgt / rec / recyd / car / rushyd)
today 5.274 / 3.382 / 609.5 / 12.238 / 409.6 → role now 4.954 / 3.037 / 561.1 / 9.964 / 369.4 → who is out (proportional) 4.938 / 3.029 /
560.6 / 9.811 / 368.3 → game script 4.931 / 3.020 / 558.3 / 9.791 / 367.4. **Shares by role lost to proportional** (4.949 / 3.036 /
562.4 / 9.894 / 370.1), unlike the basketball finding. Several fitted constants sit at the edge of their grid (`params.json`).

## Five biggest misses, in order
1. **The draws do not carry the whole gain.** Receptions: -0.31 clear in the model, -0.09 not clear in the game, and lean turns high. Fix
   the path from the table to the simulated team volume and catch rate, on 2021-24 only.
2. **Quarterbacks.** Passing yards are unchanged in the game and not clearly better in the model.
3. **Playoffs and weeks past 18.** The table is regular season only; the switch falls back to today's model there.
4. **Touchdowns.** Still behind Kalshi (.518 v .500); the draws hand them out by target and carry share, not by field position.
5. **No opponent.** Allowance by target depth was not built (size unknown, not measured). Related: a teammate out still raises our error
   (rushing RMSE 20.3 v 18.9 on today's model); no route data; only eight players a team are priced.

## Not verified
Injury timing (2025/26 files carry no time stamp; the week's final status is used, or the latest on file before the week's report exists).
Box memory and runtime with the switch on. 2025 has been looked at before. The season-stakes hook ran with all three switches on only
against a re-dated copy of its table (the committed one is too old for week 17 until Monday's rebuild). The SPEC's "v3 share" column was
not built. `draws_adapter.py` (model id, 3 lines) is not in this block's ownership row; no other 179 row lists it.

## Hook text for the window
"NFL player usage table: built off the box, after each week's stats and Friday injury report:
`python3.11 -I 12_EXPLORATORY/nfl_player_179/study.py <data_dir>/ table:2026:<week>`, then commit
`12_EXPLORATORY/nfl_player_179/tables/usage_2026.json`. Switch `PM_NFL_PLAYER_USAGE` stays OFF (game grade 2 of 4). No edit to
`box_sources.py` or `producers.py` is needed." Data: nflverse releases 2021-26; hashes with `study.py <data_dir>/ hashes`.
