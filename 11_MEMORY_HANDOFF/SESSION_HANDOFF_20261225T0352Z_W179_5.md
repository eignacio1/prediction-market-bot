# Session Handoff — 2026-12-25T03:52Z — W179.5 (MLB price)

<!-- session-meta
task_id: W179.5
tier: STANDARD
timestamp: 2026-12-25T03:52:00Z
commit: 063acce
one_line_summary: W179.5: MLB under-lean was base-running; distance to Kalshi total 1.295 to .957 runs; park is the top miss left
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (MLB)
gap_delta: RMS distance to Kalshi, 2026, run margin .601 to .440, total 1.295 to .957 (12_EXPLORATORY/mlb_price_179/ruler.json); challenger only
pattern_sweep: fixed runner rules live in mlb_engine/sim.py, pinned by EXP-MLBENGINE-SPLIT-2027 and not edited; new loop is in team_form_mlb.py
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/mlb_price_179/RESULT_W179_5.md`.
- **Cause of the lean:** fixed base-running rules. Measured transitions add about 1.0 run a game (2026: old 8.08, new 9.09, real 8.96).
- **Distance to Kalshi before and after:** margin .601 to .440, total 1.295 to .957 runs RMS (level refit alone: .513 / .999).
- Brier gap to Kalshi (second use of the judge quotes): total .0032 to .0015, winner .0042 to .0035.
- Against results the pass rule passes both ways, but so does a level refit; beyond level not distinguishable.
- **The five biggest things our price still misses, in order, with sizes** (runs per 1 sd): 1 same park, total .40; 2 time of season, total .15
  (sign flips); 3 starter speed change, total .08 (sign flips); 4 same team, margin .08; 5 starter rest, total .07 (weak).

## METHODS
M2, M10, M3, M1: one joint fit, season held out both ways, date-clustered intervals, level refit beside it. Checked: same-day look-ahead,
re-level read as skill, price as input.
LIBRARY: M10 - in MLB, check run conversion (same PA odds, measured transitions) before adding factors; grade on price distance beside results.

## TO RUN
Nothing on the box.

## OPEN FOR THE WINDOW
- Park: top miss, not built (block excluded it; W160.3 tested it on the old base-running). Reopen or not.
- March list (RESULT, nine items, due 2027-03-18): a challenger pre-registration and a runner are not written.

## NOT VERIFIED
2026 quote reads are second use. Lineups as played; no weather; 2024 in-sample; no home field in the loop; spread / team totals not read for
the declared version; server memory not measured.
