# Session Handoff - 2026-12-09T01:45Z

<!-- session-meta
task_id: W152.1
tier: STANDARD
timestamp: 2026-12-09T01:45:00Z
commit: 7ae9fae
one_line_summary: W152.1: NHL runner reads a precomputed filter file (no pandas, 194->76 MB), live_v2 fit persisted (133->104 MB); PR #760 held for merge
gg_touched: GG-2066
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (memory gate: evening hourly minimum >= 250 MB)
gap_delta: none measured on the box; Mac fixture NHL runner peak 194.3 -> 76.5 MB, live_v2 132.6 -> 103.5 MB (tests/fixtures/mem_w151_1, w148_2 harness)
pattern_sweep: second pandas reader of the NHL store found via import trace -> nhl_depth.default_store (fixed by reading the precomputed copy); grep of src/ scripts/ tests/ for _nhl_state / nhl_filters_for_row consumers: pam_inputs (own loader, flag off), coverage.py (comment only); nhl_depth NameError registered as GG-2066, not fixed
surface_delta: 0
-->

# W152.1 handoff - NHL filters precomputed, runner without pandas, single-instance lock, live_v2 frozen fit persisted

**Status: PR #760 (draft, targets main, rebased after #755 merged 12-08 10:47Z). READY FOR WINDOW MERGE; CI `guard` passed; CI `test` FAILED 4 of 7,706 (test_repo_mirrored_config_carries_registered_parameters, test_tasks_are_allowlisted_and_the_registry_is_not_flipped_here, test_shipped_env_line_is_commented_off, test_the_switch_is_an_order_switch_not_a_logging_key): all four assert the pre-flip PM_EARNED_LEAF_TAKER / PM_NFL_PER_LEAF_SCOPE env state; main's own `Test Suite` is red at af0636b (the D13 flip), my diff does not touch deploy/. NOT merge-ready until the window fixes those on main; I did not touch them (not my files). Memory targets NOT met (NHL 76.5 vs 60 MB, live_v2 103.5 vs 90 MB).** Session claim row not written (claim_session.sh refuses from a stacked branch, GG-419): the window should add it from a clean checkout.
`vision_pillar`: PLUMBING (the memory gate) | `gap_measure`: open gaps | `gap_delta`: +1 (GG-2066, found, not fixed) | `surface_delta`: 0 (no cron, service, install, crontab or deploy/cron edit; one new file the existing daily refresh writes)
Built OFF: nothing is a flag; the new path is on by default and falls back to today's path whenever its file is missing or stale (counted).

## 1. Is the daily refresh live? Yes (box evidence, not a new task)
RUNTIME_REGISTRY says "paused"; DECISION_LOG 2026-11-18 05:06Z says installed. `state_sizes_read` 20261208T013441Z (01:35Z): `NHL_EVENTS/events_2025.parquet` and `shifts_2025.parquet` are "12.1h old" = rewritten ~13:30Z on 12-07, the 13:29Z cron slot. So the refresh runs daily and the precomputed file will be built. I did not file a new `nhl_event_store_readback` (light, but needs a push to main); the registry `status = "paused"` is stale (not edited: registry edits are the window's).

## 2. Before -> after (Mac, py3.9, ru_maxrss, box-sized fixture `tests/fixtures/mem_w151_1` kind=box; box RSS NOT verified)
| process | phase | before (#755 base) | after |
|---|---|---|---|
| NHL runner | import / load / evaluate | 29.7 / 58.4 / 60.5 | 29.7 / 58.1 / 60.3 |
| NHL runner | write (router + filter state) = peak | **194.3 MB** (331 before #755) | **76.5 MB** |
| NHL runner | pandas / pyarrow loaded | yes / yes | **no / no** |
| live_v2 (season-sized fixture, `w148_2_replay_harness nba-v2`) | peak, 1st run (fits + writes file) | 132.6 | 130.9 |
| live_v2 | peak, file present | 132.6 | **103.5 MB** |
| refresh step, precompute alone (fresh process) | peak | n/a | 161 MB, 11 s for the default window (40 games), 111 s for all 440 |

**Targets: NHL runner <= 60 MB MISSED (76.5); live_v2 <= 90 MB MISSED (103.5).** Why, one line each: NHL: after pandas is gone the floor is the model load (58 MB) and +16-18 MB in the router/ledger JSON reads (tracemalloc: json.decoder 4.7 MB resident, 44.6 MB transient heap peak) in `shadow_route` / `nhl_shadow_eval`, not my files. live_v2: pandas floor 71 MB; what is left is `load_history` for two seasons + `team_game_table`; removing pandas needs `live.load_history`, `ratings.add_ratings` and `live.team_rating` rewritten (live.py, ratings.py: not my files, and their equality is the 148.2 proof). The call that needs pandas: `L.load_history` (parquet read + `team_game_table`) and `L.team_rating` (boolean frame filters).
Refresh step end to end (compile 270 MB + precompute in one process) NOT measured: no raw NHL cache locally. Bound: max(270, precompute 161 + whatever heap the compile leaves). TO RUN below.

## 3. What changed
- `filter_supply.py`: `build_nhl_precomputed` (per-game twelve leaves + `look` table + the depth starter store, atomic JSON `NHL_EVENTS/nhl_filters_precomputed.json`, ~0.4 KB/game: ~1 MB for two seasons, loaded < 15 MB); `nhl_filters_for_row` reads it when the stamp matches (table name/size/mtime + sha of filters.py, factors_w112.py, nhl_depth.py), else the old pandas path, counted (`NHL_PRECOMPUTE_COUNTS`, one stderr JSON line per reason: file_missing / stamp_mismatch / unreadable / game_not_precomputed).
- **Deviation 1 (window):** the file holds games starting within 3 days before the build or later (`since_days`, default 3), not every game: the runner only sees the open board, and a full two-season build is ~2,600 games, ~13 min of a ~160 MB heap at 13:29Z (calibration_engine's 13:5x dip is the box's known minimum). `since_days=None` builds every game; the equality test and the 440-game box-fixture check use it. `look` always carries every game. Older games fall back (counted).
- **Deviation 2 (file outside my list):** `filters/nhl_depth.py` `default_store` (+8 lines, additive): it is a SECOND pandas reader of the same store inside the router, so the filter file alone left pandas + pyarrow loaded. It now reads the precomputed copy first. 152.3 is read-only on that file and nobody else edits it. See GG-2066: that function returns None today because of a NameError; the file carries whatever it returns (null), so behaviour is byte-identical.
- `run_nhl_event_store_refresh.py`: runs the build after the compile; never fails the refresh (`precomputed` in its output line). No new cron.
- `run_nhl_shadow_staked.py` (1b): global `fcntl.flock` on `/tmp/run_nhl_shadow_staked.lock`; a second instance prints one JSON line, appends it to `logs/t3_skips.jsonl` (`runner: nhl_shadow_staked`, `SKIP_LOCKED`; `box_memory_read` counts by runner) and exits 0. Released when `main` returns. **Trade-off to know:** the lock is global, so a T3 run that fires while a T2 run is still going (the 12-07 20Z case) is skipped, not queued: that tier loses that one evaluation slice. The runner is shorter now so overlaps should be rarer; if the skip count is not near zero the window may prefer a bounded wait.
- `live_v2.py` (part 2): `frozen_params(raw)` loads `<raw>/frozen_v2_params.json` when its stamp (every store parquet's path/size/mtime + sha of 6 modules + TRAIN/K/commit) matches, else fits and writes it; prices read `load_history(min_season=SEASON-1)` (team_rating reads only season-1 and season). This is first-use persistence, not "at the point the artifact is produced": the store rebuild is not in my files. The first run after any store/code change still fits once.

## 4. Equality gates (all run)
- NHL order replay, box fixture, whole rows: on_row sha, discrete-decision sha, and every ledger file sha identical before vs after (300 rows, 300 on_row calls). CI golden (small fixture) also matches, both with and without the precomputed file.
- Precomputed vs computed, field for field: 440/440 games on the box-sized fixture (leaves, `look`), 0 mismatches; also on the small fixture in CI (every game).
- live_v2: `rows.jsonl` and `status.json` digests identical on a fit+write run and on a load run; persisted params == fresh `fit_frozen`, same `params_hash`.
- Import proof: `python -X importtime tests/w152_1_import_probe.py <fixture>` prints no `pandas` / `pyarrow` line (test `test_runner_imports_no_pandas_or_pyarrow_on_the_precomputed_path`); the same probe before the change showed pandas 903 ms, pyarrow 199 ms.
- Tests: tests/test_w152_1_nhl_precompute.py (9), tests/test_w152_1_live_v2_frozen.py (2); 298 related NHL/NBA/#755 tests pass. #755 merged 12-08 10:47Z; this branch is rebased onto main (f491151). After the rebase `test_no_param_ledger_reads` flagged four of my own tiny whole-file reads (stamp hashes, the 1 MB filter file, the 2 KB fit): marked `# ledger-read-ok` with reasons; baseline files unchanged (145 / 274); both ledger-read suites pass.

## 5. Rule 2 (Look 2 freeze)
Changed non-test files: filter_supply.py, filters/nhl_depth.py, scripts/run_nhl_event_store_refresh.py, scripts/run_nhl_shadow_staked.py, nba_engine/live_v2.py (+ the gap log and its index). A static import closure of the Look 2 files (50 files by my approximation; 151.1 counted 53) contains none of them. Not touched: io_jsonl, atomic_io, shadow_flat_stake, decision_trees/__init__. Rule 3: no forward rows read or scored (fixtures are synthetic).

## TO RUN (window)
- After the window merges #755 and this PR: `nhl_event_store_refresh_once` (builds the first precomputed file now rather than at 13:29Z; check its output line `precomputed.status == "built"` and its peak with a mem sample), then `mem_sample_read` after one full evening slate. Look for: `NHL_PRECOMPUTE_FALLBACK` lines in logs/nhl_shadow_cron.log (any = the file was stale), and `nhl_shadow_staked` rows in `box_memory_read`'s lock-skip count.
- Every deploy that changes filters.py / factors_w112.py / nhl_depth.py invalidates the file until the next refresh (runner falls back, counted): run the refresh after such a deploy.
## Not verified
Box RSS and evening minima; the refresh step's end-to-end peak; box refresh duration for the 3-day window (Mac: 11 s); that the box's NHL store has the same table set as the fixture (games/box_players/rosters sizes are assumed, as in #755); live_v2's stamp is stable on the box (if anything writes into `raw/schedule|espn_schedule|team_box` each run, the file refits every time and the saving is lost: check `frozen_v2_params.json` mtime after two runs).
