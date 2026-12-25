# Session Handoff — 2026-12-25T00:29Z

<!-- session-meta
task_id: W178.2
tier: STANDARD
timestamp: 2026-12-25T00:29:00Z
commit: 068ff1b
one_line_summary: W178.2: season-stakes shift failed by a hair (margin -2.23 [-4.67, +0.007]); built, adds nothing, parked
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: none (a new factor class is built and judged, but no tested split passed)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one module, nothing calls it, APPLY False; no cron, service or switch)
-->

## RESULT
Full: `12_EXPLORATORY/nba_season_stakes/RESULT_W178_2.md`. Hypothesis closed (H-STAKES-NBA-1, parked for R&D).
- **Pass rule: FAIL.** 1,429 games after the 50th, 2022-23 to 2024-25: squared error **-2.23 [-4.67, +0.007]**; by season +2.47, -5.29, -3.84 (`fit_output.json`). Too small to see, not nothing there.
- Average miss where a state applied, before → after: 10.29→10.44, 11.08→10.82, 11.60→11.41; 2025-26 (seen before) 12.36→12.21.
- Shut-down teams against the engine: +0.27, -3.05, -6.35, -5.77 points. It grew to 2025 and held.
- 2025-26 late games: engine RMSE 15.14, shifted 14.96, Kalshi 13.94.
- Totals worse: +5.75 [+0.05, +11.79].
- 24 December: all 30 teams PLAYING (`teams_today.txt`). First flip not before **2027-02-12**.
- Live call equals offline states on 2,426 games, 0 mismatches (`parity.py`); 6 tests pass.

## METHODS
M2: one ridge-shrunk weight per state (k 42), weights from other seasons. M5: one declared version, spec and step-3 list committed before scores; the pilot had compared about eight. Checked: standings or trades dated on or after the game, injuries counted as quitting (not separable; disclosed), redefinition after scores (none). The block glosses M12 and M5 differently from the library titles.
LIBRARY: M2 - a 25 to 60 case situational flag can show a 6-point team miss and still not move a season's squared error past its interval.

## TO RUN
No box keys. Nothing to install.

## OPEN FOR THE WINDOW
- 178.4: `shift.csv.gz` is non-zero although this piece failed alone. Give totals zero weight. If the summed shift is switched on, `season_stakes.APPLY` must be set True and W_MARGIN set to the joint weighting, or this part stays zero.
- The 2027 "3-2-1" draft lottery removes the bottom-three reward; 2023-26 effects may overstate 2026-27.

## NOT VERIFIED
- Never run on real 2026-27 box rows or on the box; ESPN box reads can be stale (GG-2033).
- `residuals` (178.4) does not exist yet.
- Two-way status and draft-pick protections: no free dated source, left out.
- Step-3 list was read by eye; Dallas resting in April 2023 is not caught.
- Failing on origin/main too (re-run there 12-24): `test_project_served_with_back_link_and_cached`, `test_a_broken_data_file_or_a_leftover_marker_is_refused`.
