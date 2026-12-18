<!-- session-meta
task_id: W164.3
tier: STANDARD
timestamp: 2026-12-18T23:30:00Z
one_line_summary: W164.3: batch-candle defect fixed at source, overnight resumable props collector + score as two box keys; nothing collected or re-scored yet
gg_touched: GG-2156 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF (P1: sample size behind 163.2's props result)
gap_measure: PROOF - scoring games behind the NFL props shape result (30 today); the keys are built, the number moves after the box run
gap_delta: none yet (30 -> expected ~300 scoring games after the run, unverified)
pattern_sweep: "batch candles empty for pre-cutoff" -> grep fetch_candles / batch_candles / candlesticks over src scripts tests 12_EXPLORATORY: src has no caller of fetch_candles (tests only); 12_EXPLORATORY/props_parlays/ppl.py batch_candles still has the defect (GG-2156)
surface_delta: 2 allowlisted keys + 1 on-demand transient systemd unit (not a cron, not installed); 0 registry entries
-->

# W164.3 handoff: props collection moves to the box

**Status: built and unit-tested; NOT run on the box. No number from the full sample exists yet.** Operator addendum 12-18 15:01 PT applied: no floor on props.

## 1. The defect and its fix (item 1)
Live read 12-18, game `25DEC01NYGNE`: the batch endpoint gave candles for **0 of 18** PASSYDS markets; with the per-ticker /historical fallback **17 of 18** are quoted (163.2 had 17). 207 fallback calls recovered every empty ticker of that game's 7 families.
- `quant/props_candles.py`: `fetch_candles(..., settled_ts, cutoff_ts, stats)` and new `fill_historical(...)` re-read an empty ticker from /historical unless it is known settled on/after the cutoff (unknown settle time pays the call). `historical_cutoff(fetch)` reads `GET /historical/cutoff` (constant 2026-10-21 if the call fails). 4 new tests with recorded response shapes (pre-cutoff empty batch, post-cutoff empty, unknown settle, cutoff endpoint).
- **Callers (GG-072):** `fetch_candles` in `src/`: none (its own tests only). `fetch_candles_one` (unchanged): `props_parlays/run.py:330`, `quant_w108_props/fetch_props.py:33`, both already on /historical. `quote_at` / `_dollars` readers unchanged. **Still defective:** `12_EXPLORATORY/props_parlays/ppl.py::batch_candles` (162.2) and its `run.py` users. Not edited (report-only folder, other block's); filed as **GG-2156**.

## 2. The collector (item 2) - `12_EXPLORATORY/props_collect/`
Copied from 163.2 (ppl, base_run, shape, engine, score), no cross-folder import; `collect.py` rewritten: sports nfl / nba / nhl, `--shard i/n`, `--sleep` (default 0.12), 429 backoff (props_candles.make_fetch), resume from every `out/<sport>_*of*.jsonl`, event listing cached, **newest first**, chunk <= 3300 s, loops chunks until done or 16:00Z, flock per sport, writes only under `out/` (fence; isolation test passes). `out/status_<sport>.json` is the progress report.
- **Universe:** 2025 regular season from committed `universe_nfl_2025.json` (272, built from the nflverse games table once; the box needs no parquet) + the 2026 season from `data/schedules/nfl_2026.json` every run, **finished games only** (tip + 8 h past), so new games enter as they finish. Today 481 games (272 + 209).
- **Box launcher** `scripts/props_collect_launch.py` (in scripts/ because the exploratory charter forbids subprocess): starts ONE detached `systemd-run` unit `props-collect-nfl-2025`, **MemoryMax=250M, MemorySwapMax=0, nice -n 10**, own flock; a second key run only reports. Refuses to start outside **07Z-16Z** (16Z-04Z blackout, plus 04Z-07Z: the evening memory gate of W163.4, >= 280 MB free each hour 00Z-07Z, must not see this job).
- **Keys:** `props_collect_nfl_2025` (and stretch `props_collect_nba_2025_26`, collect only). NBA universe takes true tips from the box's NBA_EVENTS inputs (`base_run.engine_universe`), 2025-26 regular season; **not run, not verified on the box**. NBA scoring is not built (163.2's score is NFL yards families); the cache feeds whoever owns the NBA engine numbers.
- **Time:** one game costs ~100-250 calls pre-cutoff (live read: 207 fallback calls + ~40 batch/listing, ~125 s at sleep 0.25 incl. the one-off event listing); live-era games (settled after 10-21) need no fallback, ~30-40 calls. Estimate at sleep 0.12 (~8 calls/s): 2025 ~180 games x ~90 s = 4.5 h; 2026 pre-cutoff ~1.5 h; 2026 live-era ~1 h. **~7 h = one night (07Z-16Z), two if Kalshi 429s slow it.** Unverified until run.

## 3. The score (item 3) - key `props_score_nfl`
`score.py` = 163.2's logic, **SEL_WEEK_MAX = 9 restored**: family chosen on 2025 weeks 1-9, scored on 2025 week 10+ and every 2026 game (no floor). `systemd-run --scope MemoryMax=450M`, nice 10. **Refuses unless `status_nfl.json` says `done`** and refuses on an empty selection set (`--allow-partial` overrides, flagged). Engine columns run only if `exp_output/NFL/passyds_cache` exists on the box, else skipped and said so (generic columns only; then engine_rung columns need a local re-run on the box cache, which cannot be returned through the 60 KB result - ask for them to be added to the printed output if wanted). Smoke test on 163.2's 44-game cache: 5,022 held-out rungs, same as 163.2 (1,690 + 3,332); selection empty there, as expected.

## 4. Coverage correction (item 4)
Built into the collector: `status_nfl.json -> recount_162_2_population` = counts only, 162.2's pre-floor population (393 games): with event, with a quoted prop market, with a scoreable ladder, share. It appears in the `props_collect_nfl_2025` result when the run ends. **GG-2156 filed** with the live evidence; it closes when that recount is pasted beside 162.2's 35-40%.

## Window's run order
1. After 07Z (and after the memory gate reads clean): push a request `props_collect_nfl_2025`. It prints STARTED + status. 2. Re-run the same key (same night or the next) to read progress; STARTED again = it had stopped at 16Z, it resumes. 3. When the result shows `"state": "done"`, run `props_score_nfl` once. 4. Paste `recount_162_2_population` into GG-2156. 5. Stretch: `props_collect_nba_2025_26` the same way (first run shows whether NBA inputs load on the box).

## Not verified / risks
- Not run on the box: systemd-run non-scope unit with `-p WorkingDirectory`, `venv/bin/python` path, scipy/pandas on the box venv for score. First key result tells.
- 250M cap: the collector holds all records in memory (~28 KB/game, ~14 MB total) - expected well under; unmeasured.
- Kalshi's settle timestamp is a lower bound via `close_time` when `settlement_ts` is absent: it can only cause an extra call, never a skipped one.
- Scoring 2026 games after the old floor: operator addendum, props are in no frozen test; this does NOT lift the floor for any other population.
