<!-- session-meta
task_id: W151.1
tier: STANDARD
timestamp: 2026-12-08T03:00:00Z
commit: PR #755 (draft, unmerged)
one_line_summary: W151.1: NHL router filter-state read streamed, write-phase peak 331->194 MB on a box-sized fixture, order rows byte-identical; 60 MB and live_v2 90 MB targets NOT met; PR #755 draft, CI unread, held for window merge after Look 2
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (B-149: evening hourly MemAvailable minima >= 250 MB / 280 MB logging keys)
gap_delta: fixture peak NHL runner 330.9 -> 194.0 MB (tests/w151_1_replay_harness.py); live_v2 132.8 -> 132.9 (unchanged, nothing shipped); allowlist 145 -> 145 lines; box minima not read
pattern_sweep: arrow threaded decode + whole-file parquet reads: fixed in filter_supply._nhl_state only. NOT swept: nhl_depth.default_store (+14 MB), other filter_supply parquet readers (NBA/NFL state), live.load_history (use_threads=False tried: no effect)
surface_delta: 0
-->

# W151.1 handoff - memory gate, NHL runner (PLUMBING, B-149). PR #755 DRAFT.

## What changed
`decision_trees/filter_supply.py::_nhl_state.load()`: one row group at a time, `use_threads=False`, arrow-side filter, shift sums done per group in arrow then re-summed in pandas. Only non-test file touched. Not in the Look 2 import closure (computed statically, 53 files; it matches the block's NEVER list). Merge is HELD: window merges after Look 2 (12-08 ~10:30Z). The PR still needs CI read (I did not see it green).

## Before / after (box-sized fixture: 7,041 boxscores ~90 MB, events 9.4 MB, shifts 5.2 MB, 400 games, 300 rows, real model + router + filter supply; ru_maxrss, Mac py3.9)
| phase | before | after |
|---|---|---|
| import / load / evaluate | 32 / 58 / 60 | 30 / 58 / 60 |
| write (router filter state) | 330.9 | 194.0 |
Cause, one sentence: first routed NHL row builds filter state by reading whole events/shifts parquet through threaded arrow decode (~70 MB buffers per file) and a pandas groupby over 1.15M shift rows; W148.2's fixture stubbed the router.
live_v2 (132.8 MB, target 90): not fixed. Floor pandas 71 MB, `load_history` +35 (cause not found; use_threads=False no effect), `fit_frozen` +17 (iterrows over 3 seasons). Consumers of live_v2: live_v3 imports it; none changed, so no re-verification was needed.

## Not met / left
- NHL <= 60 MB: floor is pandas+pyarrow import (73 MB) inside the router state. Needs the NHL filter state precomputed (a compact state file, like the NFL pam_wr_state) or built without pandas. Proposed as the next block.
- live_v2 <= 90 MB: same pandas floor; would need a non-pandas ratings path.
- Allowlist: no entry belonged to the fixed reader (145 -> 145).
- Fixture games/box_players/rosters sizes are assumed (state_sizes_read lists only >=100 KB, top 60 lines).

## TO RUN (window)
- `mem_sample_read` after one full evening slate on the merged build (not before Look 2 merge).

## Not verified
Box RSS and evening minima; CI on PR #755; whether events_2026 exists on the box (clock says season 2026, only 2025 files listed above 100 KB); float-sum equality of the arrow shift sums on real data (exact for integer-second durations, tested on fixture).

## Addendum 2026-12-08 (CI result)
PR #755: first CI run failed (stale `tests/ledger_read_param_baseline.txt` entry; whole-row golden hash differed on CI). Fixed in 7281022: baseline 275 -> 274 (`ledger_read_allowlist.txt` stays 145), golden now compares discrete router/filter/side decisions. **CI green (guard + test, 8m41s); PR marked ready, "READY FOR WINDOW MERGE AFTER LOOK 2".** Earlier "CI unread" lines in this file and the SESSION_CLAIMS row are superseded. The whole-row byte-identity was verified locally only. No claim row was written at session start; generator artifacts (checkpoint pointer, Last-reviewed chain) were skipped on purpose (it would have written a false CLOSED).
