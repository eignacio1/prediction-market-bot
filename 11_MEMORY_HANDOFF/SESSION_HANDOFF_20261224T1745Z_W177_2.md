# Session Handoff — 2026-12-24T17:45Z

<!-- session-meta
task_id: W177.2
tier: STANDARD
timestamp: 2026-12-24T17:45:00Z
commit: 491aa24
one_line_summary: W177.2: one score from 13 reasons failed held out (-3.97c, placebo p 0.97); built OFF, no route changes
gg_touched: GG-2176 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b), D6 layers 3-4
gap_delta: none (the score is not a tested split that passed; 13 reasons weighed once, result file 12_EXPLORATORY/reason_score/result.json)
pattern_sweep: unguarded research writes searched in 12_EXPLORATORY/reason_score (tests/test_exploratory_isolation.py, 469 pass); fixed in facts.py, fit.py, slate.py; no other folder failed
surface_delta: 0 running; +1 switch PM_REASON_SCORE (default OFF, classified), no cron or service
-->

## RESULT
Full: `12_EXPLORATORY/reason_score/RESULT_W177_2.md`. Hypothesis closed (W177.2, parked for R&D).
- Held out (20,172 rows, 1,006 games), top third minus bottom third of score: **-3.97c, 90% [-7.67, -0.35]**; placebo p = 0.97 (`result.json`). In sample +4.70c.
- Without the strongest reason (team rest): -4.09c [-7.84, -0.53].
- One contract a game, top third (335 games): -7.66c [-11.37, -3.86].
- Weights: only line_move +0.056 [0.017, 0.093] and rest_points -0.060 [-0.114, -0.011] exclude zero. Absence is near zero. All weights: RESULT table.
- Built: `reasons.py`, router layer (off: 2,000 saved rows route as main), score on board rows and conviction ranking, `card_2026-03-10.md`. No orders sent.
- Forward draft: 363 filled orders, about 1,350 games; detecting +3c needs about 5,400 games.

## METHODS
M1 ridge with market price as offset; M4 one primary plus placebo; M5 every arm replayed on the same rows; M7. Checked: judged on weighting games (walk-forward folds), one reason wearing many names (spread shares, score without the strongest), game-clustered intervals.
LIBRARY: M1 - report in-sample beside held-out; here +4.7c in sample was -4.0c held out.

## TO RUN
No box keys. Nothing to install.

## OPEN FOR THE WINDOW
- `PREREG_DRAFT_REASON_1.md` is not frozen. Recommendation: do not freeze it.
- Rest weights run against intuition; do not read a card's rest words as support.
- ADR-0077 is RED on doctrine freshness (20 days).
- GG-2176: prepush mislabels pre-existing failures.

## NOT VERIFIED
- Nothing run on the box; no live facts feed, so the layer has never seen a live row.
- March-June was looked at once before by W173.1.
- `facts.py` needs other worktrees' ignored raw files; a fresh clone cannot rebuild the facts.
- No playoff engine price; no lineup timing finer than the report slot.
- Failing on origin/main too: `test_project_served_with_back_link_and_cached`, `test_a_broken_data_file_or_a_leftover_marker_is_refused`.
