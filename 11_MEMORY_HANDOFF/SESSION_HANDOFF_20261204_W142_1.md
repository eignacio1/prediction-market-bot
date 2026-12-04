<!-- session-meta
task_id: W142.1
tier: STANDARD
timestamp: 2026-12-04T17:30:00Z
commit: see PR
one_line_summary: W142.1: NFL passing-yards T1 flipped to SHADOW (rows already live); NFL combo T1/T2/T3 pre-registered, band-tagged, GG-2045 fixed in code, left NOT_IMPLEMENTED until the cron is installed
gg_touched: GG-2045
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH
gap_measure: B1 registered cells logging (+1 now: nfl_player_pass_yds T1; +3 on install of nfl_combo_shadow_install), B4 (NFL parlay family on install)
gap_delta: B1 +1 now (72 -> 73 by the registry count after the SHADOW total 71 -> 72); +3 pending the install
pattern_sweep: load_week_stats read every parquet column (150) - only the combo path and fit scripts call it; combo path now passes columns. Schedule-has-lines assumption: only nfl_combo_shadow affected (GG-2045).
surface_delta: 0 (cron already registered, paused; one registry flip, one prereg, one seat line)
-->

# Handoff W142.1 - NFL combo T1/T2/T3 + passing yards T1

## Cells
- **nfl_player_pass_yds T1 -> SHADOW (built, rows exist).** Nothing new to write: `passyds_prekickoff_snapshot.py` is live. Box read 12-04 (read-only ssh): 6,488 rows, 5,857 with `model_p`, slots pre24h 2,898 / pre2h 1,804 / pre30 1,786, 177 events. pre24h is the 12-48 h T1 window. Prereg: THIN_MARKET_PREREGISTRATION_2026-10-20.md (accepted 10-19), unchanged; its HYPOTHESIS_DOCTRINE row (THIN-MARKET) already exists. Not built: a second writer (the existing one is the cell's writer). The player layer's own PASSYDS prices stay disabled (failed the 2025 gate, EXP-NFLCOMBO-002); this cell uses the frozen `passyds_strike_v1`.
- **nfl_same_game_combo T1 / T2 / T3: built in code, NOT flipped.** Cron is paused and not installed, so no row can be written on the box. Registry stays NOT_IMPLEMENTED and flips the turn the first row lands.

## PREREGs
EXP-NFLCOMBO-003, `12_EXPLORATORY/nfl_combos/PREREG_BANDS.md` (+ HYPOTHESIS_DOCTRINE row), committed before any row. Population, test, judged n (250 scored rows per leaf, >= 40 games), modal outcome (coverage only, P ~ 0.95). EXP-NFLCOMBO-001/002 files not edited. Ladder-anchored rows are a separate stratum, never pooled with schedule-anchored rows.

## GG-2045 fix
Default schedule = the box's `schedule_extended.parquet`; no lines in it -> library from frozen `nfl_board_library.csv`, lines from the Kalshi spread/total ladders. Each row has `line_source` and `band`. Window 0-24 h -> 0-48 h (so T1 exists). Existing test `rows(tip_h=48) == []` changed to 60 for that reason.

## Local live replay (12-04 17:00Z, --no-window, paged 400,000 combos, list NOT exhausted)
4,232 same-game combos, 12 of 12 games boarded from ladders, **~353 combos per game**; 338 fully priced (8.0%), 2,751 partially priced; all `no_bet` (no quote showing). Band is None on all rows: Sunday kickoffs were still 49 h out. In-window and in-band rows were NOT produced, so the band tags are tested on fixtures only. Unpriced legs top: PROT variants 6,517, RECYDS gate 3,906, RSHYDS gate 2,095, PASSYDS gate 1,811. Runtime 12.4 min for 1,600 pages.

## Memory (box has 961 MB total, ~600 MB available at the 12-04 read)
Found: the player layer read all 150 parquet columns and cost ~710 MB RSS (813 MB with tracemalloc on). Fixed: `load_week_stats(columns=RUNTIME_COLS)`, test proves an identical roster. After: 363 MB empty-list run, **434 MB RSS / 271 MB python peak on the full replay**, both with tracemalloc on, on a Mac. Not measured on the box. The previous "~250 MB" figure in PREREG.md was stale.

## Install name (operator, not filed)
`nfl_combo_shadow_install` (readback: `nfl_combo_shadow_readback`). Approve after the box is GREEN and after a memory read on the box: 434 MB against ~600 MB available is tight, and the install memory gate (ADR-0079) should decide. Cadence caveat in PREREG_BANDS.md: every 2 h at :23 on Sun/Mon/Thu/Sat misses some T3 windows (e.g. 21:25Z kickoffs); a denser T3 line is a separate change.

## Tests
New `tests/test_w142_1_nfl_combo_bands.py` (7). Updated: combo window test, shadow total 71 -> 72, NFL seat TOML + rendered md. Ran under 3.11: framework, seat, distance_to_optimum, claude_md_now, silent_arms_coverage (76 passed). `test_run_mlb_paper_trade` and friends fail locally on a pyarrow/numpy mismatch in my 3.11 env, unrelated to this change; the full suite was not run here.

## NOT verified
- A box run of the combo shadow (cron not installed); box RSS; rows in bands T1/T2/T3 with real kickoffs (first chance: Sunday 12-06 slate once the cron exists).
- PASSYDS rows' `model_p` quality (counted, not scored; judged n 400 strikes / 60 games unmet).
- The fee multiplier for combos; ML tie rule; full Kalshi combo list (cut at 400,000).
- deploy_truth_read after merge (see PR).
