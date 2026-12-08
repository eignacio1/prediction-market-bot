# Session handoff W151.3 — PROOF P3: standing power and earliest decision date

<!-- session-meta
task_id: W151.3
tier: MICRO
timestamp: 2026-12-08T04:58:00Z
commit: 016708c
one_line_summary: W151.3: POWER row (earliest decision + detectable |net|) in distance_read, newest-read THRU, power notes on 6 look files; PR 751 green.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3
gap_delta: POWER row new: 13 of 34 open tests can decide this season (stepback_w150_1 table @ 12-05 box read); 6 look files / 648 entries carry a power note
pattern_sweep: grep PROOF_CALENDAR / proof_calendar_read in src/ scripts/ tests/ docs -> only distance_to_optimum.THRU reads the calendar, no stem selector existed; CI ledger-read rule hit the new small-file reads, annotated
surface_delta: 0
-->


vision_pillar: PROOF (P3)
gap_measure: P3 evidence for B-198 (unit of testing): every open test's earliest decision date and detectable |net|, recomputed on every distance_read
gap_delta: POWER row new (13 of 34 open tests can decide this season, as of the 12-05 box read); 6 look artifacts / 648 entries carry a power note (614 with a stated power); LEAF_MAP_V2_FWD_LOOKS has 0 entries so its note is empty
surface_delta: 0 (no cron, service, switch or box task; one new read-only script, built OFF in the sense that nothing runs it on a schedule)
pattern_sweep: grepped src/ scripts/ tests/ for other readers of PROOF_CALENDAR.md and of the proof_calendar_read stem; only distance_to_optimum.THRU reads the calendar; no other selector exists
Look 2 freeze: files changed = scripts/proof_calendar.py, scripts/distance_to_optimum.py, scripts/look_power_note.py, tests, look_notes/. None is imported (directly) by exec_fills.py, look_1_run.py, arm_orders_read.py, demo_fill_forward_report.py, demo_fill_markout_collector.py, inference.py, _fence.py (grep checked; transitive imports not traced).

## Why THRU read STALE (31 d)
The block's theory (result-stem selection picks 20261105T0200Z_w1002d) is not what the code does: no selector existed. THRU read only the committed
04_EXECUTION/PROOF_CALENDAR.md. The 12-06 20:51Z box read ran before the 12-05 regeneration was committed (12-07 00:55Z), so the box checkout still
held the 11-05 file. Fix: `proof_calendar.py --input newest` (newest by the blob's own `generated`, never by stem; also accepts a box result .md) and
THRU renders in memory from a newer on-disk read when one exists. Regenerated PROOF_CALENDAR.md from `--input newest` is byte-identical to the committed one (12-05 read).
Residual: freshness is still bounded by the last proof_calendar_read; nothing new runs on the box (rule 5).

## Per-sport lines (distance_to_optimum POWER, run 12-08)
NFL: 5 of 12 open tests decide this season; first 12-08; scored looks last 4 wk: 45 (11.2/wk)
NBA: 7 of 14 open tests decide this season; first 12-16; scored looks last 4 wk: 33 (8.2/wk)
NHL: 1 of 2 open tests decide this season; first 12-14; scored looks last 4 wk: 5 (1.2/wk)
MLB: 0 of 2 open tests decide this season; none dated; scored looks last 4 wk: 0 (0.0/wk)
ALL (cross-sport): 0 of 4 open tests decide this season; none dated; scored looks last 4 wk: 0 (0.0/wk)

## Look power notes
`scripts/look_power_note.py` -> 12_EXPLORATORY/edge_location/power_ledger/look_notes/ (INDEX.md). Covered: look_1_result.json, look_1_obf.json (H-EXEC-4 Look 1),
LEAF_MAP_FORWARD_LOOKS.json, leaf_key_fav lookback, mlb_lookback results, nfl first-look expectations results. Empty: LEAF_MAP_V2_FWD_LOOKS.json.
Not covered (reasons in INDEX.md): LOOK_1.md prose, nfl_first_look W98-101 md tables, callers_kalshi_look, nfl_pam / coverage split counts, mlb_2026_lookback leaf map.
Reads n and spread only (interval width, published sd, or the PREREG 0.5 ceiling with design factor 2); never a mean, net or verdict.

## Not verified
- "Judged tests per week" counts scored leaf/family looks from `scored_at`; engine-cell and H-EXEC-4 looks carry no machine date, so they are not in it.
- "n now" for hand-carried rows is as of the date shown on its row, not live; carried calendar rows have no n now.
- Rows with no sd in a PREREG or measurement print "no |net| stated" rather than a guess.
- Not run: the full CI suite; transitive imports of the freeze list.

TO RUN: distance_read (window) - first read with POWER and the newest-read THRU; also proof_calendar_read (heavy, window, outside 16Z-04Z) so the calendar is fresher than 12-05.
