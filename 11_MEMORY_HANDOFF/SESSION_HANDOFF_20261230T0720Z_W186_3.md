# Session Handoff — 2026-12-30T07:20Z

<!-- session-meta
task_id: W186.3
tier: STANDARD
timestamp: 2026-12-30T07:20:00Z
commit: 16501394
one_line_summary: W186.3 NBA settled-player form rule missed its bar (cold stars worse); PM_NBA_SETTLED_FORM stays OFF; trim is the fault
gg_touched: GG-2212
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA)
gap_delta: none (nothing switched on; 0 arms moved on the 12-28 replay, 12_EXPLORATORY/nba_form_186/SLATE.txt)
travelled: nothing decides differently (switch OFF; ON moves 862 engine prices and 0 arms). Points props route on the shape price, so no engine change moves their side. Football and hockey star check cut for time. Next: a trim-only switch with its own judge.
pattern_sweep: n/a (no defect fixed; GG-2212 registered, not fixed)
surface_delta: 0
-->

## RESULT
Not finished: the bar was not met. Source for all numbers: `12_EXPLORATORY/nba_form_186/RESULT_W186_3.md`, `JUDGE.txt`, `SLATE.txt`.
- **Where the fault was:** mostly the draw's blowout trim (about 1.5 points off a star's mean). The declared form rule overshoots cold stars by about 1 point.
- **Miss, points squared, TRIES to rule:** all 41.213 to 41.255; stars 64.202 to 64.397; cold stars 68.556 to 70.133 (+1.577 [-0.100, +3.254]). Against TRIES with trim: all -0.701 [-0.862, -0.541].
- **Stars' tails:** 20+ happened 61.4, said 57.5; 25+ 38.8, 38.1.
- **Minutes:** two sets stay. One set helps points, rebounds, assists and hurts threes (+0.006).
- **Distance to Kalshi (2025-26, seen):** 6.85c to 6.76c; against the trimmed board, 8.70c to 6.76c.
- **Choices moved:** 0 arms; 31 rebounds rows changed candidate side (32 more are float noise, GG-2212).
- **One game:** Jokic 20+ engine price .390 to .575; routed price .737 both ways. Margin and total identical.

## METHODS
M1, M2, M10. One rule declared before the judge, judged once. Checked: weight fit on all used on stars, mean against tails, role change against streak, minutes counted twice, fit dates.
LIBRARY: M10 - check which price a row routes on before judging a player mean; here the engine price does not set a prop's side.

## TO RUN
None. The switch is OFF and has no line in `deploy/board_switches_184.env`.

## OPEN FOR THE WINDOW
- The block assumed a better NBA player mean changes the 13 player cells' choices. Points, assists, threes and PRA rows route on `prop_shape_p`, so it does not.
- Edited outside the block's two files, all behind the OFF switch: `box_sources.py`, `nba_engine_props_v2_forecaster.py`, `who_plays.py`, rows in `running_inventory.py` and `job_memory_fit.py`.

## NOT VERIFIED
- Minutes-restricted and returning players under the minutes raise.
- 2023-24 is partly in sample for the tries coefficients; the trim is approximated in the judge.
- Football and hockey star check: not run.
- Server not touched.
