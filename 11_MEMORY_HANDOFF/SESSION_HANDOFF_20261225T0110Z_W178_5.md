# Session Handoff — 2026-12-25T01:10Z (W178.5)

<!-- session-meta
task_id: W178.5
tier: STANDARD
timestamp: 2026-12-25T01:10:00Z
commit: b37bc53
one_line_summary: W178.5: NHL skater absences fail the winner rule (-0.00092, CI crosses zero); total improves; switch stays OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: NHL availability tested on 5,248 games and wired behind an OFF switch; not applied (12_EXPLORATORY/nhl_who_plays/RESULT_W178_5.md)
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0 running; +1 OFF switch PM_NHL_WHO_PLAYS
-->

## RESULT
2022-23 to 2025-26, 5,248 games, weight fitted on other seasons (`RESULT_W178_5.md`, `RUN.md`):
- Winner log loss -0.00092 [-0.00212, +0.00022]: **FAIL** (interval includes zero). Below zero in 4 of 4 seasons.
- Total log loss -0.00178 [-0.00322, -0.00034]. 2025-26 apart: winner -0.00122 [-0.00392, +0.00151].
- Smallest winner gain these games could show: 0.00165. Too small to prove there, not shown absent.
- Stars with b = 1.8 can outweigh a goalie (42 of 1,069 skaters above the goalie 95th percentile).
- No fall-off after the deadline. The engine's winner gain over flat falls yearly: .033, .024, .019, .009.

**Muse's hockey jobs:** lines (Dec 26-28) can stop, no reader. Injuries (Dec 26-28) can stop for the board; three days test nothing. Keep them only to collect a full season. Goalies: keep.

## METHODS
Ridge RAPM plus shrunk finishing (M2), absence net of what team ratings hold, leave-one-season-out, date-clustered bootstrap. M10: frozen coefficients reproduced exactly. M12: values use earlier seasons only; "out" means missed the previous game and this one.
LIBRARY: M2 availability - price an absence net of the ratings and report a goals-likelihood reading beside the winner test.

## TO RUN
Nothing on the box. Hook for `box_sources.py` (W178.4's file): in `NhlBoxSource.nhl` import `for_game` from `nhl_engine.who_plays_nhl` and add `"who_out": for_game(rows.root, int(m["season"]), home, away, date, as_of)` to the returned dict. `produce_nhl` already forwards it.

## OPEN FOR THE WINDOW
- Tell Muse (via Monday's message, or sooner) which jobs stop, if the operator agrees.
- The yearly fall in the NHL engine's winner gain deserves its own look. So does the `l25` form line: +0.48 [+0.30, +0.67].
- `hypothesis_registry_check.py` warns that EXP-NFLINPLAY-004 (from main) has no registry row. Not mine.

## NOT VERIFIED
- No past injury reports; live "out" also names players who played last game, unlike the tested set.
- A long-absent player left off Muse's list reads as back. Muse's team and status spellings are unseen.
- Live minutes use last-10 total ice time times vintage shares.
- Box hook unwired; switch never run on the box.
- `test_prepush_selects_data_tests.py::test_a_broken_data_file_or_a_leftover_marker_is_refused` fails here and on origin/main (local Python 3.9 lacks `tomllib`).
