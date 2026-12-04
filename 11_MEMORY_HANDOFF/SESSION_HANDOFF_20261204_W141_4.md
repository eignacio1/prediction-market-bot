<!-- session-meta
task_id: W141.4
tier: STANDARD
timestamp: 2026-12-04T07:40:00Z
commit: 0bcc781
one_line_summary: W141.4: NFL engine v3 challenger rows (conditioned, neutral, board_v2 in one row) written beside the frozen NFL rows from the T1 run, own ledger, flag OFF; real 12-game slate replay clean
gg_touched: GG-2044, GG-2045
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NFL (weather, matchup), D3 NFL challengers, D4 NFL
gap_delta: none today (flag OFF); D1 NFL 0 -> 2 factor classes conditioned on, D3 +1, once the operator turns it on
pattern_sweep: schedule cache assumed to carry lines; swept its readers and board_v2 callers; only nfl_combo_shadow affected (GG-2045)
surface_delta: +1 module, +1 probe (nfl_v3_challenger), +1 snapshot file, +1 build script, +1 default-off switch; no cron, service or workflow
-->

# Handoff W141.4 - NFL v3 challenger (flag OFF)

## What v3 conditions on that v2 doesn't
Forecast weather and matchup crosses inside the simulated plays. v2 has neither.

## Changed
`pregame_shadow/nfl_v3_challenger.py`; T1-only hook in `run_pregame_shadow.py`; silent-arm probe `nfl_v3_challenger`; frozen library `filter_data/nfl_board_library.csv` (force-added, *.csv is ignored).
PREREG EXP-NFLD1-001: s8 added 12-04 before any row. Judged n unchanged (595).
Real replay (12-05 17:05Z): 12 games, 839 rows, 0 skips; v3 stage 74 s; peak RSS 132 MB vs 116 MB off; frozen rows identical.
Finding: conditioned prices sit 0.04-0.07 from market mids (neutral 0.01-0.04); dome games move totals up to 4 points from matchup alone. Not judged.

## Switch
`PM_NFL_ENGINE_V3=on` in deploy/demo_fill.env, then deploy. Operator's call. Note H-EXEC-4 Look 2 (12-08 10:00Z).

## Not verified until a live game
Box run, box RSS/CPU, deploy_truth_read; settle/calibration not registered. Sunday is 12-06, not 12-07 (12-07 is Monday Night). Matchup book 3 weeks stale (GG-2044). Full-suite result: see commit/PR.

Resume: read this, deploy, flip switch if approved, read _attempts.jsonl after the first T1 run.
