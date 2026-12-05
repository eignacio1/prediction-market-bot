# Session handoff — W148.5 (B1H: NFL T5 flip readiness + ledger map)

**Last reviewed:** 2026-12-05. PR #741 (draft until CI is read). Purpose: BREADTH (B1H). vision_pillar: BREADTH. gap_measure: B1H. gap_delta: **0 writing cells today**
(63 / 129 stays); +4 when T5 writes (63 → 67), +4 more only if the ARITH decision is yes (→ 71). surface_delta: +0 live components (one read-only box task, one offline script).
pattern_sweep: lower-case ledger names swept across `src/ scripts/ tests/`: only `distance_to_optimum.cell_ledger` was case-exact (silent_arms globs `*.jsonl`).

## Per cell: count and cause (box distance_read 12-05 17:13Z, old code)
- **ARITH x4**: B1H "no rows". Cause of silence in season: ESPN scoreboard 403 since 12-04 01:15Z, pass logs BLIND (GG-2037). **But the "no rows" itself is not verified:**
  the runner files rows lower case (`nfl_moneyline_T4NFL-ARITH.jsonl`), the B1H map looked up the enum name in upper case, and the existing test fixture used upper case too,
  so the test could not see it. On the Linux box that never matches. ESPN-era rows (11-26 .. 12-03) may exist and read "stale" now. The W146.3 handoff's "no file, consistent with GG-2037" rested on the same lookup.
- **FLOW x4**: identity copies, never counted (unchanged).
- **T5 x4**: NOT_IMPLEMENTED; source and timer env unset. Not in the writing count.

## Dry run (`scripts/nfl_t5_dryrun.py`; real `run_pass_apisports`, synthetic API-Sports scoreboard from nflverse play-by-play, simulated clock)
- 11-29 Sunday was **10 games** (the 13 in the block is the 12-06 board: 12 Sunday + 1 Monday): **56 calls (29 + 27 across two UTC days)**, 5,040 T5 rows (ML 144 / spread 1,800 / total 1,368 / team total 1,728); slower games (3h25): 59 calls, 5,460 rows. 11-30 MNF: 19-20 calls, 490-560 rows.
  Max in one UTC day: 30 of 100 (soft stop 80, hard 90). Rows are an upper bound (market shape from Kalshi's public API, 12-06 slate pre-game, all quoted 0.40/0.44).
- Peak RSS **58 MB (Mac, py3.9)**; box not measured. Box MemAvailable hourly minimum 17-21Z was 35-256 MB (12-01..02), and the Sunday Q4 window is 20:30-21:10Z.
- No code fix was needed for T5 rows to appear. Flip lines (commented, none applied): `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md` section 3.

## Decision written for Earl (queue, Needs your decision)
ARITH on API-Sports: 2-min cadence = 180 / 168 calls a day vs hard cap 90 (impossible); 6-min = 60 / 56 fits. A new pre-registration (different state, coarser cadence, own n clock), not an edit to the sha-pinned 001. Window recommends yes as a dated addendum.

## B1H map (this PR; from the writers' code, NOT from the box)
Lower-case NFL in-play names; NBA combo = one file filtered by `row_band` (T3 only logging cell); pass-yds T1 = `slot == pre24h` in the newest 3 daily files; MLB hits = "out of season" (not counted, not silent) while MLB has no game in the window.
New classification column "out of season". New read-only box task **`b1h_ledger_listing_read`** (not requested yet: the box is outside-16Z-04Z only and it is 22Z+ now). **Window action: file the request after 04Z 12-06**, read it, and correct the map from it.

## B1H before / after
Before (box 17:13Z): 63 writing / 129 · 0 stale · 10 no rows · 0 unverifiable · 4 identity-copy. After (code): writing count unchanged by construction; categories will move once the box reads them (ARITH no rows → stale if rows exist; combo T3, pass-yds T1, MLB hits ×4 leave "no rows"). **Not read on the box after this PR.**

## What I did NOT verify
- The timer's unit, API-Sports' lag and a real in-play `live=all` body (dry run is synthetic and circular on the unit).
- The box RSS of a pass and whether a ~60 MB process in the 20:30-21:10Z Sunday window is safe.
- Any file name, row field or path in the new maps against the box. The combo / pass-yds mappings and the lower-case claim come from the writers' code and tests, not a listing.
- Whether re-running `nfl_inplay_install` with a changed env is covered by the 11-25 approval (window / Earl's call).
- Tests: full suite on Python 3.9 here (no `tomllib`: `test_w143_5_disk_rate` and the silent-arms coverage test need CI's 3.11). Result below.
- GG-2059 (new): the silent-arm probe would stay green on `apisports_capture.jsonl` alone; not fixed (rebase on #737 first).
