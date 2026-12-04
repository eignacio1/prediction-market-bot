<!-- session-meta
task_id: W143.2
tier: STANDARD
timestamp: 2026-12-04T19:40:00Z
commit: pending
one_line_summary: W143.2: NBA same-game combo T3 pre-registered (EXP-NBACOMBO-002), rows band-tagged, cell flipped to SHADOW; T1/T2 measured (+4.8 / +42.8 MB/day) and not built because the disk gate refuses any addition
gg_touched: GG-2049
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH
gap_measure: B1 registered cells logging, B4 parlay family (NBA counted where it already logs)
gap_delta: B1 +1 (SHADOW pin 72 -> 73; W143.3 shares the pin, sum on rebase)
pattern_sweep: band-on-read helper bands.row_band is the one derivation; NFL combo already tags at write (W142.1). No other combo writer exists.
surface_delta: 0 (the :41 hourly cron is live; no install, no new cron)
-->

# Handoff W143.2 - NBA combo bands

## Strategic decisions
None from the operator. Logged in DECISION_LOG: T3 SHADOW; T1/T2 not built.

## Changed
- `scripts/nba_combo_shadow.py`: rows carry `band` and `band_model_id` (`nba_combo_shadow_w143_2`). `MODEL_ID`, window (0-180 min) and sampling unchanged.
- `bands.row_band(row)`: band on read for history (no ledger row rewritten). EXP-COMBO-001's T-120 row is in no band; its T-30 row is T3.
- Registry: `(nba_same_game_combo, T3)` -> SHADOW (EXP-NBACOMBO-002). Inserted after the W142.1 NFL comment, because the W142.6 NFL T5 comment is not on main yet; move it on rebase. SHADOW pin 72 -> 73 in `test_pregame_shadow_framework.py`: W143.3 touches the same line, sum on rebase.
- `12_EXPLORATORY/pot_of_gold/COMBO_PREREG_BANDS.md` and a HYPOTHESIS_DOCTRINE row. EXP-COMBO-001 PREREG not edited.

## Rows per band (box ledger, read 12-04 ~19:10Z, 12,224 rows, 42 games, 11-27 to 12-04)
T3 7,808 (1,836 with a quote showing) · None 4,416 (0-15 and 60-180 min) · T1 0 · T2 0. All derived on read; no row has the `band` field until the box pulls this.

## T1 / T2
Not built. Box ledger 3.3 MB/day today; T2 +4.8 MB/day, T1 +42.8 MB/day. Gate: 74 + 30 x (0.50 + 0.013 + extra) = 89.6 (T2), 94.2 (T1), against 80. Existing growth alone is 89 %, so even zero extra fails. Revisit after GG-2049 cuts existing growth below ~0.20 %/day.

## Not verified
- The box has not pulled this commit: no row carries `band` yet, and the T3 flip rests on 7,808 derived rows plus the live cron, not on tagged rows.
- T1/T2 MB/day is from the box ledger and an assumption that rows per run-game at 4-48 h equal the 0-180 min mean (103.6). I did not run a local replay on a slate.
- Scored-row share in T3 (`engine_p` set, no flags, `mc_se <= 0.01`) was not measured.
- Local Python 3.9 has no `tomllib`; `tests/test_silent_arms_coverage.py` can't collect here (fails on a clean checkout too). 397 related tests pass; the full suite is CI's.
