<!-- session-meta
task_id: W165.3
tier: STANDARD
timestamp: 2026-12-19T05:30:00Z
commit: see PR
one_line_summary: W165.3: the four 04Z box keys that returned nothing fixed at their causes (wrong props dir, no NFL ladder in the archive's off-hours, coverage cache never cleared, 3300 s budget under a 900 s timeout); box_keys_smoke added; NOT yet run on the box
gg_touched: GG-2161 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING (R1 / DEPTH D6: the 04Z chain returns numbers)
gap_measure: PLUMBING (four box keys that produced nothing -> each has a fix and a test; box rerun pending)
gap_delta: +1 open GG (GG-2161); 0 closed
pattern_sweep: wrong props dir -> grep NBA_ENGINE_PROPS across src scripts 12_EXPLORATORY tests deploy .claude: two code uses (board_draws_produce default, board_anchor/engine_draws), both fixed, no doc restates it; unbounded quotes._DAY_CACHE -> grep clear_cache / quotes_at callers: acceptance.py already cleared per day, coverage.py did not (fixed); props run.py budget over the box timeout -> grep "--budget-s" in box_tasks: props_parlays_coverage_read still passes 3300 (see Open)
surface_delta: 0 (one read-only box key, box_keys_smoke; no cron, no service)
-->

# W165.3 handoff: four box keys that returned nothing on the 12-19 04Z run

**Status: fixed in code and tests (20 new, 112 passing with the neighbouring suites). Nothing has run on the box.** Each cause below is read from the code and the result files; the two I could not see on the box are marked INFERRED.

## Per path: cause and fix
| key | cause | fix |
|---|---|---|
| `board_draws_nba_dry` (built 0, `no_tip: 31`) | **Not the 16Z-04Z window.** `no_tip` means the tip feed had no entry for any of the 31 open events; an already-tipped game would read `outside_window`. `--props-raw` defaulted to `exp_output/NBA_ENGINE_PROPS`, a directory nothing writes; the props runner writes `tips.json` / `box.json` to `data/raw/nba_props`. So `tips.json` never loaded. `board_anchor/engine_draws.py` had the same path. | Default now `data/raw/nba_props` in both. `--next-slate` added (earliest ticker date with no game tipped yet, as_of now, no horizon; a part-tipped date is passed over; dates ordered by time, not text). The dry keys for nba / nfl / nhl pass it. The live producer's schedule is unchanged. |
| `board_draws_nfl_dry` (`no_ladder` x2) | The archiver is correct. `deploy/cron.conf` runs the NFL archive only Sun / Wed / Sat 17-23Z and Mon / Tue / Thu / Fri 0-3Z, so at 04Z Saturday the newest rung is ~24 h old and `ladders_at` accepts 45 min. | `--next-slate` accepts the newest rung up to 36 h and stamps `ladder_age_s`; the live producer keeps 45 min. **GG-2161 opened** for the schedule gap itself (the live producer has the same hole before 17Z on a game day). |
| `board_anchor_accept_nba` / `_nfl` (exit 255, no output) | `board_anchor/coverage.py` walked games unsorted (all NBA, then all NFL) and never cleared `quotes._DAY_CACHE`, which keeps each parsed ~100 MB archive day. `acceptance.py` clears it per day; coverage did not. Both runs died at 90-100 s with nothing printed, which fits a memory kill inside the 400 MB scope. **INFERRED**: I cannot reproduce the box's data here, and a scope OOM normally reads 137, not 255. Also found by running it locally: `acceptance.py` crashed on `np.max([])` when no game was built. | coverage sorts by day and clears per day. `run_accept.py` now prints every failure (stages with RSS, a traceback on stdout for any exception, a line on SIGTERM, faulthandler). `acceptance.py` prints progress every 20 games and stops with a `MemoryError` message at 340 MB (before the 400 MB scope), and reports instead of crashing on zero built games. If the next run still dies silently, the last `[run_accept]` / `[accept]` line says where. |
| `props_parlays_score_read` (exit 124) | The key passed `--budget-s 3300` and the box allows 900 s (`TIMEOUT_S`). The runner could never reach its own budget; it was cut at 15 min, not 25. | `--deadline-s 720`: one wall clock for the whole run, shared by every phase. Games were already checkpointed one per line; the combo listing is now checkpointed per series and the combo sample per ticker. A run that stops on the deadline prints `STATUS: INCOMPLETE` with what is left and scores nothing partial; the run that finishes prints `STATUS: COMPLETE`. |

## Window reruns after merge (outside 16Z-04Z, one request per push)
1. `board_draws_nba_dry` and `board_draws_nfl_dry`: expect `games > 0`; NFL built games carry `ladder_age_s` in their stamps.
2. `board_anchor_accept_nba` then `_nfl`: expect output, either a result or a printed reason.
3. `props_parlays_score_read`: repeat until it prints `STATUS: COMPLETE` (nights, not minutes; the first run mostly fills the cache).
4. Stretch, `box_keys_smoke`: one request, six keys at 25 s each; prints exit code, meaning, bytes, seconds, last line. 124 = alive at the cut. It does not run `--limit 1` (the keys take no common flag); it time-boxes each key instead.

## Open / for 165.4 and the window
- **GG-2161 needs a cron line** (NFL archive pull 12-16Z on game days). `deploy/cron.conf` is 165.4's file; I did not touch it.
- `props_parlays_coverage_read` still passes `--budget-s 3300` and will hit the same 900 s timeout. Not in this block's four keys; the fix is the same flag (`--deadline-s 720`) and the coverage command shares `run.py`. Say if you want it changed.
- `box_tasks.py` is shared with 165.1 / 165.2: I changed only the props score line, the three `_dry` lines and added `box_keys_smoke`.
- The claim row committed locally (`claim_session.sh` could not push: unstaged changes made its rebase fail); it rides this PR.
