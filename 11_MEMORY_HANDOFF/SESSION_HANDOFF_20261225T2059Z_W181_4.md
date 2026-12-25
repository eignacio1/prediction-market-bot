# Session Handoff — 2026-12-25T20:59Z

<!-- session-meta
task_id: W181.4
tier: STANDARD
timestamp: 2026-12-25T20:59:00Z
commit: 5d73996
one_line_summary: W181.4 compound splits: NFL passes narrowly, NBA shuffle check failed; nothing to build branches on; module OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5
gap_delta: none (no tested split wired into a tree; one hypothesis scored, RESULT_W181_4.md)
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0 (one unimported module, no cron / service / workflow)
-->

## RESULT
Held-out slope of the player's miss on the combinations' correction, over single facts (12_EXPLORATORY/compound_181/JUDGE.json):
- NFL 0.72 [0.05, 1.38], shuffled facts 0/20. Passes as declared, weakly: 2024 slope 0.01; 2025 and 2026 not clear alone; Holm passes only because NBA's invalid test took the 0.025 step.
- NBA 1.35 [0.92, 1.74], shuffled facts 7/20: check failed, unanswered.
- Rows judged: NFL 18,916 (7,692 player games), NBA 73,636 (18,409). NHL, MLB: no saved rows here.
- Power: NFL finds a planted 3c pattern half the time; NBA's power figures are unusable.

## METHODS
M4, M2, M1, M10: ridge on single facts, then shrunk depth 2-4 trees on its residual; judged once on the last season; same-night fact shuffle; planted patterns. Checked: neighbouring leaves (not single leaves), single facts explaining it, finding and judging on one season, false positives. The false-positive check fired on NBA.

LIBRARY: M4 - a same-night fact shuffle is not a null when some facts are alike for a whole night and the price drifts over the season; level by night in the declared judge and confirm the shuffled median is near zero.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
No approval needed. My recommendation: keep matchup facts inside the price as single facts; wire nothing into a tree until a forward 2026-27 season clears with a night-levelled judge. H-DEPTH-COMPOUND-1 is registered (PR #938).

## NOT VERIFIED
- Kalshi's last pre-game price beside the NFL correction: not run.
- Why NBA's shuffle fired (calendar drift suspected).
- No unit test for compound.py (tests/ not owned); only export equality (name.py).
- Judge seasons were read by earlier waves.
- The judged run wrote tables to a scratch folder; output paths were changed afterwards to pass the fence, and the analysis was not re-run.
- prepush_check CLEAN reports 60 tests of modules that read a changed file as cut.
