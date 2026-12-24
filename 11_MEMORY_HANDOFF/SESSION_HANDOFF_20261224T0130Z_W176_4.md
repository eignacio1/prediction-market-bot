# Session Handoff — 2026-12-24T01:30Z — W176.4

<!-- session-meta
task_id: W176.4
tier: STANDARD
timestamp: 2026-12-24T01:30:00Z
commit: 3187839
one_line_summary: W176.4: NBA prop rows carry type, role, who is out; teammate price test not cleared, so NO_BET logged.
gg_touched: GG-2174
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: none - one NBA points contract traced through seven layers (trace.json); NO_BET, no fill, so no cell counts as wired
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source for all: `12_EXPLORATORY/nba_props_path/RESULT_W176_4.md`.

Share table, points, 2025-26 held out (7,196 rows, 616 games; `results_share.json`):
1. New rule error 40.38 against 45.80 for the old usage-proportional rule: -5.42 [-6.29, -4.57].
2. Against one pooled share: -1.50 [-1.93, -1.09].
3. Role alone does as well (+0.02 [-0.10, +0.15]); player type adds nothing beyond role.
4. Bias +0.06 points against -1.25.
5. Rebounds and assists also improve; threes does not (-0.007 [-0.021, +0.006]).

Price: mid moved toward the table, out games minus control, +0.0057 [-0.048, +0.065]. Not cleared. Net at ask after fee -0.180
[-0.423, +0.051]. Only 62 of 854 sampled player-games had a quote (19 teammate-out, 15 games). Books after news 31c wide against 10c.

Trace: `KXNBAPTS-25DEC19PHINYK-PHITMAXEY0-30`, Embiid out: table 31.7 points, market 0.57/0.60, NO_BET, no order, settled yes
(`trace.json`).

## METHODS
M2 shares fitted 2024-25, judged 2025-26, clustered by game; M5 paired; M7 news by report slot; M14: nothing reads the context yet.
H-PROPS-OUT-1 hypothesis closed (parked for R&D).
LIBRARY: M7 - early-season KXNBAPTS lists about 1-5 players a game, so count quoted rows before sizing a props news test (62 of 854 here).

## TO RUN
1. Set `PM_PROPS_CONTEXT` on the NBA props shadow cron. It adds `context` to each row and changes no order. Standalone proof peaked
   at 191 MB including a 117 MB archive read; added memory inside the cron was not measured, and box memory is not green.

## OPEN FOR THE WINDOW
- Whether to switch the key on, given box memory.
- `HYPOTHESIS_DOCTRINE.md` H-PROPS-CONTEXT-1 (W175.5's row) still says "not wired"; I did not edit it.
- Edited outside my ownership: `decision_trees/logging_switches.py` (key in LOGGING_KEYS), own row in `scripts/running_inventory.py`.
- Muse lineups are the only same-day source seen; 12-23 had none, so every `mate_out` there is unknown.

## NOT VERIFIED
- NFL and NHL context loaders on real stores. The box's cached injury reports.
- `star_out` does not separate tonight's news from a weeks-old absence.
- Jan-Apr 2026 prices and reports (GG-2174).
- Kalshi calls were 1.0 s apart, not 1.5 s (about 350); cache is in this worktree's `exp_output/`.
- The 12-21 lineup rows for BKN list Trey Murphy III; not checked against a roster.
- Two tests fail here and on a clean origin/main checkout: `test_prepush_selects_data_tests.py::test_a_broken_data_file_or_a_leftover_marker_is_refused`
  and `test_generate_project_state.py::TestProjectRoute` (socket timeout). Close-out ran past its 10-minute budget on prepush.
