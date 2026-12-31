# Session Handoff — 2026-12-31T03:45:57Z (W189.3)

<!-- session-meta
task_id: W189.3
tier: STANDARD
timestamp: 2026-12-31T03:45:57Z
commit: 652915d7
one_line_summary: W189.3: 15 in-game cells can log a lean from our saved game, OFF; our football start scores worse than the line's
gg_touched: GG-2225
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: none running (PM_GAME_PATH off); 15 cells have the in-play step built (RESULT_W189_3.md); D6 not recomputed
travelled: 15 football and hockey in-game cells answer from the saved game; 3 football total cells out; 0 decide differently until the switch is on; NBA's in-game recorder can use the same part when it has cells
pattern_sweep: in-play total without the OT goal: grep p_total_over src/ scripts/ -> the live use is c3_forecasting/nhl_inplay.py:83 (frozen test, GG-2225, not edited)
surface_delta: 0 (no new cron or service; when on, one small note file per saved game under the draws folder)
-->

## RESULT
Built, OFF. Source for all numbers: `12_EXPLORATORY/path_inplay_189/RESULT_W189_3.md`.
- Cells: 15 joined; 3 football total x ARITH / FLOW / T5 out. Old rows unchanged with the switch on or off.
- **Our football start is worse** than the market line's, 100 games 2025: winner log loss +.038 [+.006, +.074] at kickoff, +.022 [+.003, +.041] at half. Hockey cannot be told apart at any of 5 checkpoints.
- First minute, 20 games a sport: winner .0000. **Bar not met** on football spread (21 of 600 over 3c) and team total (105 of 480). Hockey met. Last minute = result (football 1200/1200, hockey 0 of 214 off).
- Leans moved (made-up quotes) when pre-game is pushed: football 594 of 1200, hockey 71 of 160. No shadow or demo decision changes while off.
- A pass: later passes 0.2 s; first pass after a new saved game 1.7 to 2.35 s (over the 1 s bar); memory +3 to +5 MB. Mac only.

## METHODS
M2: our saved game gives the start (margin, or two goal rates); the frozen in-game curves are imported unedited. M10: first and last minute checks, then each past season read once, whole-game bootstrap. Checked: look-ahead (walk-forward numbers only; a late saved game is refused), stale quote after a score, overtime counting.

LIBRARY: M2 - solve an in-game start once per saved game and keep it on disk; each cron pass is a new process.

## TO RUN
Nothing until the switch lines exist (below). Then `nfl_inplay_switch_install` (by name) and a replacing hockey install (by name); readbacks `nfl_inplay_rows_read`, `nhl_inplay_readback`: one row with `game_decision`.

## OPEN FOR THE WINDOW
- Turning on needs `PM_GAME_PATH=inplay` on `deploy/cron.nfl_inplay` and `cron.nhl_inplay`. `scripts/nhl_inplay_install.py` only appends, so it must learn to replace first.
- Football start scored worse: whether to switch football on at all.
- GG-2225: the frozen hockey in-game total omits the overtime goal.

## NOT VERIFIED
No server run, box row or real in-game quote. No fill or live outcome read. Past hockey saved games were rebuilt at a 20,000 sample. A goalie or quarterback who leaves mid-game stays in the start.
