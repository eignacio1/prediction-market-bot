# Session Handoff — 2026-12-23T04:04Z

<!-- session-meta
task_id: W172.3
tier: MICRO
timestamp: 2026-12-23T04:04:00Z
commit: e5a6dde
one_line_summary: W172.3 in-game overshoot: fade -1.46c, follow -2.56c net on 4,266 jumps; 0 of 96 cells pass
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1, P2 (SW-12 goal 1)
gap_delta: one EXPLORATORY answer added, DESK-JUMP hypothesis closed (12_EXPLORATORY/inplay_overshoot/RESULT_W172_3.md); no registered cell or verdict count changed
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
After an in-game move of 8c or more, game-winner prices did not overshoot. Judge games (after 7/1), held to settlement, net of touch and
taker fee, 90% game-clustered intervals: fade **-1.46c [-2.49, -0.48]**, follow **-2.56c [-3.53, -1.52]**, 4,266 jumps, 1,536 games,
smallest detectable 1.53c. After the jump the mid averaged 59.0% and that side won 58.7%. 96 cells, 3 chosen on fit, 0 survive.
Source: `12_EXPLORATORY/inplay_overshoot/RESULT_W172_3.md`, `results.json`, `jumps.csv`. DESK-JUMP: hypothesis closed, parked for R&D.

## METHODS
M7 event study, M1 calibration after the move, M4 one primary test with BH on the rest. Checked: fit / judge split by date, one judge
look; clustered by game; net at a price quoted after the jump; family count reported. SPEC committed before any jump was computed
(8ffb50f, fee addendum 8dec955).

## TO RUN
Nothing. No box key, no install, no switch.

## OPEN FOR THE WINDOW
- No decision needed.
- Other Wave 172 blocks also add DESK rows to HYPOTHESIS_DOCTRINE.md and theses.toml: on conflict keep all rows.
- The 20c+ fade is positive on fit and judge (+0.54c [-4.27, +5.62], 192 games) but too small a sample to show a 7c effect. Not a candidate.

## NOT VERIFIED
Depth and fills; anything faster than one minute; game clock and score; markets other than game winner; start times only where stored
(spot check in SPEC.md). NFL has no fit games. MLB and 2025-26 NBA / NHL are random subsets. `score.py` takes about 28 minutes (pure
Python bootstrap). Raw pulls are local and out of git.
