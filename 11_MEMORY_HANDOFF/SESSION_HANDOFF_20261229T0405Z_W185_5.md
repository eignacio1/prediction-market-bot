# Session Handoff — 2026-12-29T04:05Z

<!-- session-meta
task_id: W185.5
tier: STANDARD
timestamp: 2026-12-29T04:05:00Z
commit: a9e2b676
one_line_summary: W185.5: arm worth can now move with nightly results, inside fixed bounds; built OFF, PR #969
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION, PROOF
gap_measure: E1, P1
gap_delta: none (switch OFF, nothing runs; replay only, RESULT_W185_5.md)
travelled: down to 23 cells' arms (13 NBA player, 9 NFL player, 1 NHL team total), all NO_BET today; across by shared pooling; back up: results to choice (OFF), fill rates to a file nothing reads. Next: the 33 game-line cells through line_answers.py
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/learn_nightly_185/RESULT_W185_5.md`.
- Replay, 2026 NBA, 142 nights: moving +1.87c an order (7,712) against frozen +1.15c (10,967); difference +0.72c, 90% [0.36, 1.11]. Nearly all from one switch-off (points over, 01-11).
- Planted -2c: off within 30 nights in 70 of 100 runs (median 22, 9 in 10 by 49). Zero: 21 of 100 (median 63). Unlucky stays on in 94 of 100.
- Reaches 23 cells; game lines not reached.
- All five order streams write a fill line; `arm_orders` only before 11-20.

## METHODS
Capped, discounted blend for the worth; a running loss count (CUSUM) for off and on. Rejected: a sampling bandit (explores with orders, untraceable). Failure modes checked: chasing one week (1c cap), bad luck (planted), a dead arm (slow, reported), untraceable change (tickers on every row). Not retraining (Hard Rule 4): no model, frozen test or book changes.
LIBRARY: M4 - a switch-off needs its own running count; a capped blended worth alone can stay positive while the arm is losing.

## TO RUN
1. `results_back_run`: proves real ledger rows become nightly evidence, and memory holds.
2. `fills_back_nightly_run` (prints only): proves the four logs join under the 200 MB cap.

Installing either needs approval by name.

## OPEN FOR THE WINDOW
- Do not switch `PM_FRESH_WORTH` on while 185.1 needs games from 11-01 untouched.
- Game lines need `line_answers.py` to read `FRESH.today`.
- `results_back` waits on server memory.

## NOT VERIFIED
- Server memory for either job; neither has run on real rows.
- Stream logs not read; row format taken from the writing code.
- Settled rows per cell not counted.
- Neighbour pooling not scored on its own.
- A pre-push run on the earlier head showed one pre-existing failure, `test_off_is_written_as_false`; it passes alone on this head.
