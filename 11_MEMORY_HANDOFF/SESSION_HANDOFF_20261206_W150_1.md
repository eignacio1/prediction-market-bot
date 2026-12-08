# Session Handoff — 2026-12-06T22:38Z (W150.1)

<!-- session-meta
task_id: W150.1
tier: MICRO
timestamp: 2026-12-06T22:38:03Z
commit: 4dc4966
one_line_summary: W150.1: step-back table of every open test's decision date plus pooling/sequential/larger-effect arithmetic; PROOF_CALENDAR regenerated.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3
gap_delta: P3 dates for 34 rows in STEPBACK_W150_1.md (15 decide this season, 19 do not); PROOF_CALENDAR THRU regenerated from the 12-05 box read
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

**Strategic Decisions This Session:** None — implementation-only session.

**Changed:** `12_EXPLORATORY/edge_location/power_ledger/stepback_w150_1.py` (+ json, STEPBACK_W150_1.md), `tests/test_stepback_w150_1.py` (7 pass), `04_EXECUTION/PROOF_CALENDAR.md`. PR #749 (draft, no CI checks, not merged). No PREREG/LOOKS.json/frozen file edited.

**Findings:** leaf sd median 0.30 (83 looks), tau 0.023; pooling moves no date at +0.05; sequential is later at the assumed effect, ~0.37x n only if effect doubles; 2x effect = 1/4 n.

**Not verified:** box blob cut by 60 KB bound (cells intact); H-EXEC-4 lead date 2027-01-01 vs LOOK_1's ~01-12; earned-leaf sd rests on ~1 loss (n 72-146 if loss rate 2.4-5%); 11-23 rows not re-counted; NFL in-play flip 12-06 unchecked; old checkout w120-2-candidate-arms has foreign uncommitted changes, untouched.

**One thing pending:** operator reads STEPBACK_W150_1.md section 1 and picks among options 1-4; merge PR #749.
**Resume:** `gh pr view 749`; read 12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md
