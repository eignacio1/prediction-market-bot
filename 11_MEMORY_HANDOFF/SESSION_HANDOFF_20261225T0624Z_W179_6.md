# Session Handoff — 2026-12-25T06:24Z (W179.6, NFL player usage model)

<!-- session-meta
task_id: W179.6
tier: STANDARD
timestamp: 2026-12-25T06:24:00Z
commit: 3316a52
one_line_summary: W179.6: NFL player usage model built, switch OFF; model passes 3 of 4, simulated game only 2 of 4
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4, D1 (NFL)
gap_delta: player model sq error receptions 3.09 -> 2.78, simulated game 4.17 -> 4.08 (not clear); RESULT_W179_6.md
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0 (one new switch, default OFF, classified in running_inventory.py)
-->

## RESULT
`12_EXPLORATORY/nfl_player_179/RESULT_W179_6.md` (380 games, 2025 and 2026 before 11-01; fit 2021-24). Squared error, today -> new.

| stat | player model | simulated game (switch on) |
|---|---|---|
| receptions | 3.092 -> 2.781 | 4.169 -> 4.077 (not clear) |
| receiving yards | 564.6 -> 523.7 | 850.0 -> 762.3 |
| rushing yards | 371.2 -> 341.7 | 863.4 -> 745.4 |
| passing yards | 5770 -> 5584 (not clear) | 5810.7 -> 5810.7 |

Distance to Kalshi's implied mean (model): receptions .766 -> .552 (clear); receiving 6.64 -> 5.77, rushing 7.73 -> 6.52 (not clear);
passing not measured. Touchdown log loss, 260 rows: old .5305, new .5180, Kalshi .5000 (`td_score.json`).
**Bar (3 of 4) not met on the simulated game. Switch stays OFF.**

Five misses in order: (1) the draws lose the reception gain and lean high (+0.25); (2) quarterbacks; (3) no playoffs / weeks past 18;
(4) touchdowns ignore field position; (5) no opponent allowance by depth.

## METHODS
Shares, then efficiency, each shrunk and kept only if it lowered held-out error (M2); squared error of the mean clustered by game (M1);
prior games and the week's injury report only (M10); a small committed table built off the box (M9). Shares by role lost to proportional.
LIBRARY: M1 - grade the simulated output as well as the model feeding it; here the model passed and the draws did not.

## TO RUN
No box key. Weekly, off the box, only if the window wants the table current (hook text in the RESULT).

## OPEN FOR THE WINDOW
- `draws_adapter.py` (3 lines, model id) is outside this block's ownership row.
- `RUNNING_INVENTORY.json` is stale on main and left as is. A `--write` today fails two tests: `asset:reason_weights` has no evidence
  path, and new switches (this one included) lack rows in `scripts/job_memory_fit.py`.
- The season-stakes table is too old for week 17 until rebuilt; 179.4's file, noted only.

## NOT VERIFIED
Injury timing (2025/26 files unstamped). Box memory and runtime with the switch on. 2025 had been looked at before. The SPEC's "v3
share" column was not built. All-three-switches run used a re-dated copy of the stakes table. The game sheet has not had a football
reader. Loveland and St. Brown move down on limited snaps last game; that may be wrong.
