# Session Handoff — 2026-12-24T01:38Z

<!-- session-meta
task_id: W176.2
tier: STANDARD
timestamp: 2026-12-24T01:38:00Z
commit: 61085c7
one_line_summary: W176.2: NBA rest-of-game draws beat the walk at 5 of 5 checkpoints, not the price; PM_NBA_PERIODS default OFF.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: NBA engine can now draw halves and quarters (RESULT_W176_2.md); switch OFF, nothing running
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/nba_rest_of_game/RESULT_W176_2.md`, PR #904.

**Segment table** (2022-25; margin SD new/walk): Q1 8.38/7.62, Q2 8.22/7.62, Q3 8.49/7.62, 12:00-6:00 5.84/5.39, 6:00-2:00 4.75/4.40, last 2:00 3.56/3.11. The walk's total is too wide except the last 2:00 (3.68 against 4.70). Down 4-8 at 2:00 scores 6.16 points a minute. A first-half surprise carries -0.21 of margin, 0.04 of total.

**Against the walk** (1,321 games, 2025-26), log loss new minus walk: Q1 -.0059, half -.0041, Q3 -.0071, 6:00 -.0111, 2:00 -.0257; all 90% intervals below zero.

**Price (a)**, first-half rungs, ours minus mid: spread -.0012 [-.0093, .0074] (131 games); total +.0444 [.0073, .0818] (49).
**Price (b)**, half-time winner, move toward us: -1.52c [-3.58, .71]; minus walk -0.57c [-2.09, .95] (164).
H-NBA-HALF-1 and H-NBA-1HRUNG-1: hypothesis closed, parked for R&D.

**Slate** (12 games, 4,000 draws, laptop): OFF 1.10 s / 14.1 MB peak; ON 1.54 s / 20.1 MB.

## METHODS
Possession-level segments fitted 2022-25, 2025-26 held out, game-clustered intervals, plain walk through the same price test. Minutes-as-distribution was not modelled (score and clock only).
LIBRARY: M7 - at NBA half time the winner mid did not move toward a score-and-clock price; a gap there needs information the market lacks.

## TO RUN
Nothing on the box.

## OPEN FOR THE WINDOW
- `registry_periods.patch` (19 period market types, NOT_IMPLEMENTED): apply or not.
- `PREREG_DRAFT_HALFTIME.md` is a DRAFT; needs a live runner and a T4 half-time cell.
- `PM_NBA_PERIODS` ON would let the shadow pot-of-gold price period legs.
- `board_draws/legs.py` still says NBA emits no periods (not my file).

## NOT VERIFIED
- Box memory and time.
- Engine-mode mean calibration and the 0.018 spread tolerance were set after seeing results; the scored model uses neither.
- Half-time test uses one-minute candles.
- One probe returned post-seal 2026-27 markets with result fields; only tickers were printed, the file deleted.
- PRE-EXISTING failure: `test_a_broken_data_file_or_a_leftover_marker_is_refused`.
