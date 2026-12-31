# Session Handoff — 2026-12-31T01:20Z

<!-- session-meta
task_id: W188.2
tier: STANDARD
timestamp: 2026-12-31T01:20:00Z
commit: 486a8dbe
one_line_summary: W188.2: football resting unders short (+0.29c, 224 games, needs 722); baseball not run, data terms; nothing on
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none (no order; E2 unchanged)
travelled: 12 lessons rows for NFL receptions, receiving-yard and rushing-yard unders, all passed false, so the wait arm answers on none; one slate 2026-10-04, 0 rest orders before and after. Baseball and NBA unchanged.
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
- Q2, football unders, judged once: **+0.29c an order**, error 1.44c, 90% lower bound -1.57c, Holm p 0.84, 224 games, 1,441 orders, filled 68% (worst) / 80% (best), halves +1.25c / +0.92c. **Short**: about 722 games for 2c.
- Best place in line: -1.04c [-3.14, +0.94].
- Q1, baseball: **not run, data terms**.
- No choices file, no forward-record text. Choices moved: 0.
- Left for seals: `KXNFLPASSYDS` (frozen tests), the games 186.4 scored, all NBA.
- Kalshi calls 5,961 of 20,000; raw 29 MB.
Sources: `12_EXPLORATORY/resting_second_look_188/` (RESULT_W188_2.md, RESULT.json, CHECK.json, slate.json).

## METHODS
M3, M4, M9, M10: 184.3's rule unchanged, one average a game, Holm over two with Q1 entered as p=1, fill at worst and best queue place, kinds and price ranges beside only. Checked: legs of one game treated as dependent; no kind chosen after reading; 200 settlements against nflverse (191 compared, 0 differ).
LIBRARY: M4 - cutting date halves inside each kind lets one game sit in both halves, so both halves can exceed the pooled figure.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- MLB terms (GG-2219, registered by W188.5): besides its two workflows, `src/` MLB run scripts, `mlb_ingestion.py`, scripts and `deploy/cron.conf` also call statsapi. 186.4 collected from it.
- One MLB schedule file and 245 box scores, pulled before the stop, sit unused in this worktree's `_raw/`. Delete or keep is the operator's call.
- "Retail overpays for the over" is not shown in three sports: NBA only.

## NOT VERIFIED
Queue place and depth; box results from nflverse only; 186.4's baseball numbers not re-checked; no server run. Prepush runs on Python 3.9 here with `PYTHONDONTWRITEBYTECODE=1`: `test_off_is_written_as_false` fails for want of `tomllib` (main too), and `test_copies`' Python-cache test fails on this Mac without that setting. The copy step in `collect.py` was rewritten for the isolation test after the pull and not re-run.
