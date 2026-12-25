# Session Handoff — 2026-12-25T05:50Z — W179.1 NBA price

<!-- session-meta
task_id: W179.1
tier: STANDARD
timestamp: 2026-12-25T05:50:00Z
commit: 9086303
one_line_summary: W179.1 NBA price joined: distance to Kalshi 4.60 to 3.78 pts on 896 games; all OFF; PR #924
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: NBA margin RMS to Kalshi 4.595 -> 3.784 pts, offline, switch off (12_EXPLORATORY/nba_price_179/after.json @ 9086303); nothing newly running
pattern_sweep: n/a (no live defect fixed; server total gap was coefficient vintage, fixed under the switch)
surface_delta: 0
-->

## RESULT
`12_EXPLORATORY/nba_price_179/RESULT_W179_1.md`. PR #924, ships OFF.

**Distance to Kalshi before and after: 4.60 to 3.78** points (896 games of 2025-26, margin only; `after.json`, `parts.json`). Form is worth
0.39, stakes 0.34, back-to-back 0.05, player value 0. Margin passes the results rule (-4.04, -5.74 to -2.39); total passes (-15.54,
-19.73 to -11.37). Live against offline, 50 games: same feed 50/50, ESPN feed 49/50 (one total off by 0.054).

**The five biggest things our price still misses, in order, with sizes** (points; overlapping): which team 2.13 (t 9.2), strength from
this season's margins 0.84 (t 5.0), time of season 0.82 (t 4.9), who is out 0.62 (t 3.7), size of favourite 0.62 (t 3.7). Only the first
clearly helps on later games.

Bets the new price opens: not tested (add-in).

## METHODS
M10 one-input substitution for parity; M2 joint margin and total weights, leave one season out, date bootstrap. Checked: double-counted
absences (news column), switched-off pieces returning 0, coefficient vintage, ruler never a fitting target. `HYPOTHESIS_DOCTRINE`: no line
(no pre-registration).

LIBRARY: M10 - a frozen model file and the backtest table can come from different training years; compare coefficient vintage before code.

## TO RUN
1. `board_nba_late_reprice_run`: `peak_mb` under 90.
2. `engine_vs_kalshi_nightly_run`: `peak_mb` under 90, and the line.
Then the switch list in the result file. No new install.

## OPEN FOR THE WINDOW
- Before `PM_NBA_SEASON_SHIFTS=on`: re-run `build_residuals_179.py` for games since 12-23; box score file current through last night.
  The switch also loads season coefficients (totals up about 1.9).
- Next NBA build: roster state per team (WAS, SAC, MEM, BKN, MIL, DAL sit below us on Kalshi).
- Possible February crash, older than this wave: the props box parser raises on all-star sides. Not checked against the box's fetch.

## NOT VERIFIED
Anything on the box; Linux memory; a real-game peak (this Mac ran empty inputs only). Rest reads as rested if last night is not in the box
file. 2025-26 has been looked at many times.
