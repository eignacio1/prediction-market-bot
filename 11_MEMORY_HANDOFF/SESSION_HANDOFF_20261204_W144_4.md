<!-- session-meta
task_id: W144.4
tier: STANDARD
timestamp: 2026-12-05T07:40:00Z
commit: f711aaa
one_line_summary: W144.4: NBA-only multi-game combos pre-registered (EXP-NBAMULTI-001) and logged to their own ledger / MODEL_ID behind PM_MULTIGAME_COMBO (OFF); multigame_combo T3 NOT flipped because no row exists yet (PR #714 merged)
gg_touched: GG-2036, GG-2049
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1 / B4 (pot-of-gold parlay family)
gap_delta: none yet (B1 +1 when the first row lands and T3 flips); SHADOW pin unchanged
pattern_sweep: same_game() would IndexError on a KXNBA event ticker with no '-'; new multigame_games() is guarded, same_game left untouched. No other writer pages combos.
surface_delta: 0 (the :41 cron is live; the new side is behind a switch that is OFF)
-->

# Handoff W144.4 - NBA-only multi-game combos

## Strategic Decisions This Session
| Decision | Where |
|---|---|
| Registry NOT flipped: SHADOW with no row would claim logging that is not happening | DECISION_LOG 12-04 W144.4 |

## Changed (PR #714, merged f7becfc)
- `scripts/nba_combo_shadow.py`: multi-game side (guarded grammar, product of per-game joints, T3 on earliest leg, cached draws only, 1 MB/day and 250 KB/run cap); same-game rows byte-identical (golden test). Own ledger `NBA_MULTIGAME_COMBO.jsonl`, MODEL_ID `nba_multigame_combo_w144_4`.
- `MULTIGAME_PREREG.md`, HYPOTHESIS_DOCTRINE row, 20 tests. Full local suite 7,088 passed (2 files cannot collect on Python 3.9).
- Measured: >= 29,414 open NBA-only multi-game combos in 100,000 seen (floor); mean row 1,693 B (~590 rows/day at cap).

## One thing pending
Box pulls the commit, window uncomments `PM_MULTIGAME_COMBO=on` in deploy/demo_fill.env, first :41 run writes rows; then flip (MULTIGAME_COMBO, T3) to SHADOW with `superseding_reference="EXP-NBAMULTI-001"`, SHADOW pin +1, and update the NOT_IMPLEMENTED test.

## Not verified
Writer never ran on a real slate (engine_p share, undrawn share, MB/day); deploy_truth_read not run; existing writer pages only 80,000 of >100,000 open combos (worth a GG).

Resume: git log origin/main | grep W144.4
