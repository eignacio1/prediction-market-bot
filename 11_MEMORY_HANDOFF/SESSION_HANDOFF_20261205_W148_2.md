<!-- session-meta
task_id: W148.2
tier: STANDARD
timestamp: 2026-12-06T21:12:00Z
commit: 5ac97db
one_line_summary: W148.2: NHL/passyds/NBA-live peaks cut at the cause (133->31, 109->56, 164->107 MB fixture), outputs identical; PR #742 merged, box minima unread
gg_touched: GG-2060
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (B-149: hourly MemAvailable minima 16Z-23Z >= 250 MB, 0 OOM kills, two slate evenings after deploy)
gap_delta: fixture peak RSS NHL 132.6->30.8, passyds 108.5->56.0 (model hook 822->118), live v1 164->107, v2 173->132 MB (tests/w148_2_replay_harness.py); box minima not read
pattern_sweep: eager package-__init__ imports of heavy libs: grep 'import' in c3_forecasting/c2_feature_store __init__ -> both fixed (lazy); module-scope scipy in quant/ladder -> lazy; whole-column parquet reads in passyds model/schedule and NBA history -> projected/filtered. Not swept: other __init__.py files and other c3 consumers' own pandas use.
surface_delta: 0
-->

# W148.2 handoff - evening memory peaks, cut at the cause (PLUMBING, B-149)

one_line_summary: W148.2: NHL runner, passyds snapshot (+ its model hook) and NBA live v1/v2 stop loading what they never use; outputs byte-identical on fixture replays; box minima NOT yet read
vision_pillar: PLUMBING
gap_measure: hourly MemAvailable minima 16Z-23Z >= 250 MB with 0 OOM kills on the first two slate evenings after deploy (mem_sample_read + box_memory_read)
gap_delta: fixture peaks below (Mac, python 3.9, ru_maxrss; box RSS differs, ratios are the evidence). Box minima: pending.

## Before / after (fixture replay, peak RSS MB; `tests/w148_2_replay_harness.py`, run under origin/main code then this branch)
| process | cause of the peak (measured) | before | after | output |
|---|---|---|---|---|
| run_nhl_shadow_staked | `c3_forecasting/__init__` imported `forecaster` (sklearn + pandas) for every sibling; `nhl_pregame` needs numpy only. `c2_feature_store/__init__` same with `features` (pandas) | 132.6 | 30.8 | 27 rows + 27 `on_row` calls (and the 2nd idempotent pass) sha-identical |
| passyds_prekickoff_snapshot | imported `nfl_forecaster` (pandas + feature builder) and read all ~46 schedule columns; now `nfl_schedule_index` (stdlib, names re-exported) + 6 columns via `ParquetFile.read(use_pandas_metadata=False)` (`pq.read_table` pulls pandas) | 108.5 | 56.0 | snap rows, counters, kickoff identical, real schedule path (est_kickoff 0) |
| passyds_model.Runtime (in-slot runs) | read ~115 columns x 9 seasons all players, then kept QB/REG/11 columns; now the 11 columns + `position==QB`, `season_type==REG` filters in the read | 822.1 | 117.8 | 8 forecasts + cold start identical; `qb_games` / `defense_games` frames sha-identical |
| nba_engine.live (v1) | `quant/ladder` imported scipy.stats + scipy.optimize (+38 MB) for `parse_ts`; now lazy. History: `load_history(min_season=2025)` drops seasons the calibration cannot read | 164.1 | 107.2 | rows.jsonl + status identical |
| nba_engine.live_v2 | same scipy; `min_season = 2023` (add_ratings reads the previous season only) | 173.2 | 132.3 | identical |
Fixture history is 8 seasons; the box store is larger, so `min_season` should save more there (not measured).

## Not changed
No cron line, no order path, no registry entry. `demo_cancel_sweeper` untouched (GG-2060, after Look 2). `live_v3` keeps the full history (v4 factors read more; not proven). NHL cron lines unchanged; the NHL replay covers rows passed to `on_row` (arm_orders feed, H-EXEC-4's population), so the merge does not wait for Look 2.
Tests: `tests/test_w148_2_memory_peaks.py` (9; import weight in a subprocess, kickoff index == full-frame index, Runtime frames == full read, `load_history` window == full history restricted, ladder values pinned from origin/main). Ledger-read baseline: passyds `load_kickoffs` entry pruned (276 -> 275).

## What I did NOT verify
- Anything on the box: deploy, real RSS, hourly minima, OOM kills. The two evening `mem_sample_read` requests are NOT filed: requests run on merge and cannot be time-gated, so filing now would read pre-deploy evenings. File one after `deploy_truth_read` shows this commit on the box, the next after the following slate (24 h apart).
- The real nflverse file schemas (my fixtures are nflverse-shaped; a season file missing a projected column now fails in the read with a different error text, still caught as `model_status=error:...`).
- Full suite: 1,695 passed in the 145 touched-module test files; 1 pre-existing collection error (`tomllib` on py3.9); `test_t280 ... size_bounded_zero_to_full_kelly` failed once in the batch and passed 3/3 in isolation (hypothesis, no Kelly code touched).
- Whether passyds / NBA / NHL still overlap at :02/:22/:42; no minute moved.
Pushback: the dips also include ~210 MB `nba_player_points` T3 and `nba_combo_shadow` (not in this block's list); expect the minima to improve, not to be proven GREEN. Surface: 0 (one new stdlib module, no runtime component). Dependencies: deploy of this PR; Look 2 for GG-2060.
