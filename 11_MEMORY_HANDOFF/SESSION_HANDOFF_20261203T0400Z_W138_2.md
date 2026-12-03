<!-- session-meta
task_id: W138.2
tier: STANDARD
timestamp: 2026-12-03T04:00:00Z
commit: see PR
one_line_summary: W138.2: router rows can log PAM / archive candidate leaf values (PM_FILTER_LEAVES, off) and the NHL PAM leaf gets its inputs from the NHL event store (pam_inputs.py); flag-off rows byte-identical
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) / D6 layer 3 (leaf values reach the logs so router v2 pooling can see them; NHL PAM leaf has inputs)
gap_measure: D5(b), D6 layer 3
gap_delta: none measured (flags OFF; distance_to_optimum.py not run)
pattern_sweep: grep PM_PAM_SPLITS / PM_ARCHIVE_SPLITS / split_leaves_of / pam_inputs across src tests scripts docs; PM_PAM_SPLITS readers are filter_supply + pam_splits only; weekly.split_leaves_of is the only reader of router.filter_leaves
surface_delta: 0 runtime components (two default-off paths, one module)
-->
# Handoff W138.2 — leaf-logging hook + NHL PAM provider (2026-12-03)

## What now reaches the logs
With `PM_FILTER_LEAVES` on, `route_row` adds `router.filter_leaves = {split name: leaf}` for the PAM and archive candidate splits in the row's `filters`
(`pam_*` names and `arch_def_*@side|total|player`), **"unknown" kept** (None / "" become "unknown"). Tested NBA / NFL / NHL filters are not listed. No candidates
= no key. This is exactly the shape `evidence/weekly.split_leaves_of` reads (it emits `split:filter.<name>`); tested against it. `filter_supply` already kept the
candidate values in `filters`; new there: `filter_leaves_on()` and `candidate_leaves()`.
With `PM_PAM_SPLITS` on, the NHL KXNHLTOTAL leaf `pam_goalie_danger@total` now has inputs: new `decision_trees/pam_inputs.py`, wired as `default_supply()`'s `pam_inputs`
(`None` for every sport but NHL and for NHL series without a PAM cell, so one callable serves NBA and NHL).
- **Goalies:** NHL player ids from `box_players` (no name mapping needed; PAM keys by id). Each team's prior starters (flagged starter, else most TOI), last 10, modal one
  via `nhl_depth.expected_goalie` itself (called, not copied; nhl_depth.py untouched). EXPECTED, not confirmed.
- **danger_mix:** per team, its previous game's top-12 forwards by TOI, their PIT `extra.profile.danger_share` as of the game date, weighted by `extra.volume`
  (window TOI); game mix = mean of the two teams. Needs >= 6 of the 12 with a record (my number: the PREREG gives none) else unknown. EXPECTED (previous lineup).
- **Point in time:** "previous game" = `game_date_et` strictly before the game's date AND started >= 4 h before the row's `ts_utc` (my addition, so a replay sees what a live
  row saw). Missing anything = None -> explicit `unknown` leaf. No Muse file read.
- Store loads lazily on the first registered NHL row, two newest seasons, only `games` + `box_players` columns used, reloaded when a file changes; with PM_PAM_SPLITS off the
  provider returns None without touching the store. Also: `pam_splits.load_pit_cached` (mtime-keyed) so `_with_pam` stops re-reading records.jsonl on every row.

## Flag-off proof
Fixed NHL fixture, `router_fields` JSON sha256 `25dffa5a...b5297e` computed on origin/main (1a11bb5) BEFORE the edit; identical after, for PM_FILTER_LEAVES unset / `0` / `off` / empty
(`tests/test_w138_2_leaf_logging.py::test_flag_off_route_rows_are_byte_identical_to_pre_change`, pinned). Flag on: only `filter_leaves` is added; every other field, the arm included, equal.
Tests: 10 new; 934 related tests pass (route/filter/shadow/pam/nhl/evidence/tree/leaf), asset registry green.

## Share of NHL rows with a known PAM leaf
- **Fixed synthetic slate (in the test): 5 of 9 (55.6%)**. The unknowns are by construction: three games with a team that has no prior game, one with a team whose forwards have no PAM record.
- **Real data, LOCAL snapshot only:** the main checkout's NHL store (files dated 11-02) + the repo's PIT records, 91 played regular-season games 10-20..11-02, one row per game at
  start - 3 h: **76 of 91 known (83.5%)**; all 15 unknowns are a goalie with no PAM record (under the 400-shot rule); none from missing starters or missing forward coverage. Leaves
  spread over all 9 cells (e.g. NEUTRAL|mix_low 16, STRONG|mix_high 14, NEUTRAL|mix_high 11, WEAK|mix_high 5).
- **Box share: UNVERIFIED** (no box task here; 138.1 owns box_tasks.py).

## NOT verified
- Nothing on the box: no real flag-on shadow row, box memory/time of the lazy load, or `kalshi` event tickers vs the store's team codes beyond the `LA/NJ/TB/SJ` aliases `nhl_game_id` already handles.
- The 83.5% is a 2-week October slice on a 11-02 store with records dated 09-30..10-26; it will move as goalie records accrue and as backups start (expected != confirmed, so a backup start is a wrong leaf, not an unknown).
- No row was run through `weekly` with the flag on end to end (only the shape contract); the pooling effect of 9 leaves is the W137.1 calendar, not measured.
- `MIN_FWD_COVERED = 6`, `FINISHED_AFTER_H = 4`, volume weighting are my choices (PREREG silent); the PREREG says "window TOI", `extra.volume` is that.
- Local Python 3.9 cannot import `tomllib`: `tests/test_silent_arms_coverage.py` fails collection here (environment, not this change); CI runs it.
- Full suite left to CI.

## Switch-on line for B-141 (only after 138.3's evidence reader is on the box)
`PM_PAM_SPLITS=on` (+ `PM_ARCHIVE_SPLITS=on` if wanted) AND `PM_FILTER_LEAVES=on` on the shadow writers (they must set `NHL_EVENT_STORE` as today), THEN `PM_SPLIT_POOLING=on` for the weekly run.
Order matters: leaves first, a week of rows, then pooling; check first that `router.filter_leaves` appears on KXNHLTOTAL rows and that its `unknown` share is near the 15-20% above before reading any pooled number.
Do not turn PM_SPLIT_POOLING on without the first two, or the splits look tested and are not.

Pushback: none. Surface: none red touched. Dependencies: 138.3 (evidence reader), 138.1 (a box task to read the box share).
