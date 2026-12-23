# Session Handoff — 2026-12-23T21:10Z (W175.1)

<!-- session-meta
task_id: W175.1
tier: STANDARD
timestamp: 2026-12-23T21:10:00Z
commit: a6e4581
one_line_summary: W175.1: NFL prop rows carry price, quote, NO_BET arm and settle on value paid; 12 cells await first box rows
gg_touched: GG-2170
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, B4
gap_delta: none on B1/B4 (patches unapplied); 6,144 NFL rows from a saved slate on the Mac, RESULT_W175_1.md
pattern_sweep: tip lookup / team code: JAC->JAX and postseason tips fixed in the chain (box_sources.py); no-roster crash fixed in draws_adapter.py; binary-only outcome reader also in board_forward/forward_score.py (not changed)
surface_delta: 0
-->

## RESULT
`12_EXPLORATORY/nfl_props_live/RESULT_W175_1.md`; saved slate 12-23, run on the Mac.

| Stat | Contracts seen | Priced by engine | Missed |
|---|---|---|---|
| Anytime TD | 540 | 328 | 212 |
| Rec yards | 1,215 | 1,037 | 178 |
| Receptions | 281 | 246 | 35 |
| Rush yards | 524 | 340 | 184 |

TD log loss, 133 judge games: mid .5085, raw engine .5389, anchored .5391. Raw minus mid +.0305 (.0060 to .0535): worse than the market.
Peak memory: challenger 121.5 MB; producer 289.8 MB against a 300 MB cap.

## METHODS
M2/M1: log loss clustered by game, alternate games fit/judge; anchored leg used closing lines. M7/M14: candidate arms priced at the side paying them; existing ROUTES rows hash-pinned. Edited outside listed ownership: `box_sources.py`, `nfl_engine/draws_adapter.py`, `tests/test_w166_1_prop_shape_route.py`, new `scripts/run_nfl_slate.py`.
LIBRARY: M2 - one rung per player makes a tilt to the contract's own mid circular; score against the mid unanchored.

## TO RUN
1. Merge and get the code onto the box before the 07:05Z run.
2. `board_engines_read`: NFL rows by stat, `players_missed`, producer status, whether `exp_output/NFL/passyds_cache` exists.

## OPEN FOR THE WINDOW
- After T1/T2 rows exist, apply `registry_t1_t2.patch`; `registry_t3.patch` only after a T3 row. Either breaks 4 tests in `test_w159_5_flip_patches`: regenerate the flip_2 chain in the same change.
- Sunday 17:00Z games get T1 only while the 11:00Z line is held. No scheduled run reaches T3.
- Freeze or reject `PREREG_DRAFT.md` (first look 2027-11-15).

## NOT VERIFIED
Anything on the box; settlement of a live NFL contract; `forward_score.py` drops did-not-play rows.
