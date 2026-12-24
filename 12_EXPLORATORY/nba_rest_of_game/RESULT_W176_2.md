# W176.2 RESULT: price the rest of an NBA game (2026-12-23)

Sheet and method: `SPEC.md` (committed before any code). No order, no stake, Kelly 0, nothing installed, no switch on.

## In short
- The engine can now play a game from any score and clock. It **beats the plain walk** on 2025-26 held-out log loss at all five checkpoints.
- It does **not** beat the market price in either price test. Half-time winner: hypothesis closed (H-NBA-HALF-1, parked for R&D).
  First-half rungs before tip: hypothesis closed (H-NBA-1HRUNG-1, parked for R&D).
- Halves and quarters are priced behind `PM_NBA_PERIODS` (default OFF). They should be logged at the market price as no bet.

## How a game moves (fit 2022-23 to 2024-25, `segment_table.json`)
Margin SD and total SD per block, engine / walk. "Pull" is how much of the current margin comes back.

| Block | Margin SD | Total SD | Margin pull | Points per minute |
|---|---|---|---|---|
| Q1 | 8.38 / 7.62 | 8.22 / 9.01 | 0 | 4.76 |
| Q2 | 8.22 / 7.62 | 8.34 / 9.01 | -0.088 | 4.75 |
| Q3 | 8.49 / 7.62 | 8.27 / 9.01 | -0.105 | 4.79 |
| Q4 12:00-6:00 | 5.84 / 5.39 | 5.53 / 6.37 | -0.038 | 4.40 |
| 6:00-2:00 | 4.75 / 4.40 | 4.68 / 5.20 | -0.035 | 4.45 |
| last 2:00 | 3.56 / 3.11 | 4.70 / 3.68 | -0.055 | 5.29 |

Late blocks by the margin at the block start:

| From | Margin | Games | Points per minute | Margin SD | Total SD | Lead change |
|---|---|---|---|---|---|---|
| 6:00 | 0-5 | 1,167 | 4.77 | 5.58 | 6.74 | -0.18 |
| 6:00 | 6-14 | 1,481 | 4.78 | 5.77 | 6.57 | -1.04 |
| 6:00 | 15+ | 1,310 | 4.64 | 6.19 | 6.62 | -1.59 |
| 2:00 | 0 | 111 | 5.57 | 3.84 | 4.69 | 0.00 |
| 2:00 | 1-3 | 702 | 5.66 | 3.59 | 4.49 | +0.01 |
| 2:00 | 4-8 (fouling) | 936 | 6.16 | 3.48 | 5.02 | -0.06 |
| 2:00 | 9+ | 2,209 | 4.80 | 3.59 | 4.36 | -1.02 |

A first-half surprise carries into the second half as -0.21 of margin (the leader gives some back) and 0.04 of total (nothing).

**Where the walk is wrong:** it has one variance a minute. That makes its margin spread too narrow in every block (by 0.35 to 0.9 points)
and its total spread too wide everywhere except the last 2:00, where it is too narrow by 1.0 point (3.68 against 4.70).

## Against the walk (2025-26, 1,321 games, never fitted; `score_walk.json`)
Log loss, walk / new. Difference is new minus walk, mean of the three markets, 90% game-clustered.

| Checkpoint | Winner | Spread | Total | Difference [90%] |
|---|---|---|---|---|
| End Q1 | .5668 / .5589 | .6296 / .6231 | .5954 / .5921 | -0.0059 [-0.0093, -0.0025] |
| Half | .4809 / .4740 | .5307 / .5256 | .5074 / .5072 | -0.0041 [-0.0080, -0.0003] |
| End Q3 | .3715 / .3662 | .4138 / .4053 | .3756 / .3679 | -0.0071 [-0.0113, -0.0033] |
| 6:00 left | .2792 / .2758 | .3111 / .3010 | .3151 / .2955 | -0.0111 [-0.0165, -0.0061] |
| 2:00 left | .1738 / .1759 | .2111 / .2052 | .2846 / .2115 | -0.0257 [-0.0354, -0.0166] |

**Pass** (below zero at 5 of 5, above zero at none). One cell is not better: the winner at 2:00 (+0.0021 [-0.0025, +0.0060]).
Calibration, mean gap over deciles, new / walk: winner .013 / .029, spread .012 / .029, total .0098 / .025.
The variant without state-dependent late blocks scores almost the same (-0.0058, -0.0044, -0.0081, -0.0118, -0.0253); the state split
matters only for the total at 2:00 (.2115 against .2193).

## Against the price (`score_price.json`, `price_games.csv`)
190 games drawn with seed 1762; 168 usable (21 had no wall clock in `game_stats`, 1 had no pre-tip winner or total quote). First-half
scores from the clock matched the settled first-half results in 168 of 168. "New" is the model as scored above, with means from Kalshi's
last pre-tip mids. "Engine mode" (the board's spreads of 13.5 / 19) is shown beside it.

**(a) First-half rungs at the last quote before tip.** Log loss of ours minus log loss of the mid (below zero would be better than the mid).

| Rung | Usable | New | Walk | Engine mode | New minus walk |
|---|---|---|---|---|---|
| Spread | 131 / 168 | -0.0012 [-0.0093, +0.0074] | -0.0024 [-0.0098, +0.0053] | +0.0007 [-0.0102, +0.0125] | +0.0012 [-0.0054, +0.0079] |
| Total | 49 / 168 | +0.0444 [+0.0073, +0.0818] | +0.0505 [+0.0148, +0.0869] | +0.0377 [+0.0006, +0.0767] | -0.0061 [-0.0102, -0.0017] |
| Both | 135 games | +0.0063 [-0.0044, +0.0167] | +0.0071 [-0.0032, +0.0169] | +0.0066 [-0.0064, +0.0190] | -0.0008 [-0.0067, +0.0052] |

The total sample is thin and odd: overs hit .653 against a mean mid of .515 (about 2 standard errors). Read it as 49 games, not a finding.

**(b) At half time, does the winner mid move toward our price by the end of Q3?** 164 games; the mid moved 12.1c on average (SD 16.7c).

| | New | Walk | Engine mode | New minus walk |
|---|---|---|---|---|
| sign(gap) x move | -1.52c [-3.58, +0.71] | -0.95c [-3.08, +1.28] | -1.63c [-3.77, +0.54] | -0.57c [-2.09, +0.95] |
| Slope of move on gap | -0.63 [-1.20, -0.06] | -0.31 [-0.74, +0.11] | -0.69 [-1.38, -0.02] | |
| Mean size of gap | 3.1c | 5.0c | 2.7c | |
| Outcome log loss, ours minus mid | +0.0078 [-0.0075, +0.0208] | +0.0174 [-0.0039, +0.0386] | +0.0056 [-0.0069, +0.0170] | |
| One settled bet at the ask, net | -2.1c [-6.6, +3.2] | -2.6c [-7.4, +2.3] | -0.9c [-5.7, +4.2] | +0.5c [-3.9, +5.7] |

The new engine sits closer to the market than the walk does, and the market did not move toward either.

## What is wired
- `nba_engine/rest_of_game.py`: `draw_rest` (any score and clock), `periods_from_final` (splits an existing full-game draw into quarters
  and halves). Overtime counts in full-game lines, never in periods.
- `board_draws_nba.py`: with `PM_NBA_PERIODS=1` the draws carry periods; full-game numbers do not move, so a half and a full game in one
  combo are correlated by construction. OFF does no extra work. `coverage()` reads the draws it is given.
- From tip, engine mode reproduces the old engine: winner within 0.002, total within 0.008, spread rungs within 0.0154 (the new margin
  shape is not normal). The test tolerance was set at 0.018 after seeing that.
- One slate of 12 games, loaded laptop, 4,000 draws: OFF 1.10 s, 6.9 MB held, 14.1 MB peak; ON 1.54 s, 11.5 MB held, 20.1 MB peak.
  Half-time `draw_rest`, 12 games at 20,000 draws: 0.19 s. Not measured on the box.

**What turning the switch on would do:** `board_draws/producers.py` keeps periods, the draws store keeps them, and `board_draws/price.py`
prices period legs, so `scripts/run_pot_of_gold.py` (shadow, no orders) would price half and quarter legs inside combos. No period series
has a registry cell, so no order path exists for them.

## Ready for the window (nothing applied)
- `registry_periods.patch`: 19 market types (KXNBA{1H,2H,1Q,2Q,3Q,4Q} winner, SPREAD, TOTAL, plus KXNBA1HTEAMTOTAL), T1-T3 cells,
  NOT_IMPLEMENTED. All 19 series exist on Kalshi. `git apply --check` passes; with it applied, the registry, family-rule and silent-arm
  tests pass in a scratch copy. `kalshi_fees.json` lists only the 1H and 1Q series.
- `PREREG_DRAFT_HALFTIME.md`: DRAFT, not frozen.

## Not verified, and limits
- No player, lineup, foul-count or possession state in play: score, clock and pre-game means only.
- The mean calibration that makes engine mode match the old engine was added after the held-out scores had been seen. The scored model
  does not use it.
- Price test (b) uses one-minute candles; a quote two minutes after half time may already hold the news.
- `board_draws/legs.py` still carries a message saying NBA emits no periods (file not owned here).
- The public event-store files were downloaded before the sheet was committed; nothing was computed from them first.
- An early probe of the historical endpoint returned 2026-27 first-half markets (past the seal) with result fields into a scratch file.
  Only tickers were printed, the file was deleted, and `pull.py` drops non-2025-26 markets before writing.

## Re-run
`PYTHONPATH=src python3 12_EXPLORATORY/nba_rest_of_game/score_walk.py` needs the event store (`pull.py`); `price.py score` runs from the
committed `price_games.csv`. After the run, the
scripts' writes were routed through `_fence.safe_out`, so a re-run keeps its cache and game table inside this folder (git-ignored); the
raw cache from this run is in the main checkout's `exp_output/NBA_REST_W176_2/`. Kalshi calls used: about 1,190 of 1,500.
