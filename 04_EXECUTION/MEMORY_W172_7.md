# W172.7 — box memory, lock lines, two traps, and W160.3 landed

**Date:** 2026-12-22 PT. **Measure:** PLUMBING (RUNNING R1 / R2; D4 for MLB). **Method:** M9. **No install, no switch turned on, no request to any data site.**

**Bar: NOT MET.** The gate is 280 MB free at every hour 00Z-07Z. On the newest busy evening (12-22) the projection still fails at 00Z (game due), 01Z (game due), 02Z and 04Z.
Every "after" figure below is from Mac fixtures or arithmetic on box samples. **Nothing here is measured on the box.**

## By process

| Process | Box peak seen (MB) | Change | Effect, and how it was measured |
|---|---|---|---|
| `nba_engine` live, v2, v3 | ~145 | History, calibration and id maps load only when a chosen event has a quote | Pass with nothing due: stops at import (~72 MB on the Mac). Pass with a quote: unchanged |
| `run_pregame_shadow.py` | 150-185 | Forecaster built on first use (`LazyForecaster`) | Pass with nothing due: ~73 MB import peak (Mac). Due pass: unchanged |
| `run_nhl_shadow_staked.py` | 139 | Same | Pass with nothing due: ~40-75 MB (Mac import peaks). Due pass: unchanged |
| `thin_market_depth_capture.py` | up to 230 | Each listing page filtered and projected as it arrives | Fixture 87 → 66 MB; output byte-identical (sha `57c5bebbe5facf50`) |
| `scripts/web_dashboard.py` | 136 | Large JSON read line by line, dropping the big array | Fixture 141 → 84 MB (0.14 → 0.5 s); output byte-identical (sha `17dd5de7d5db156a`) |

Rows: the lazy loads change when inputs are read, not what is computed. Covered by the existing NBA / NHL / NFL shadow tests and `tests/test_w172_7_lazy_load.py`.
The NBA v3 injury snapshot is still appended every pass. `status.json` is still written every pass; on a pass that skips the load it carries the previous parameters and says so (`params_carried`).
The dashboard is a service: it holds the new code only after it restarts.

## Projected minimum, hour by hour

Box samples give only the top two processes, so each "after" adds the saving to the measured minimum. That is an upper bound: once a process shrinks, the next one can set the minimum.

| Hour | Measured (day) | Top two then | Projected, a game due | Projected, nothing due | Verdict |
|---|---|---|---|---|---|
| 00Z | 216 (12-22) | combo 159, NHL staked 135 | ~276 (combo −60, already on main from W171.3) | up to ~370 | **fails by ~4 when NHL is due** |
| 01Z | 167 (12-22) | NHL staked 139, dashboard 136 | ~224 (dashboard −57) | up to ~320 | **fails** |
| 02Z | 220 (12-22) | thin capture 230, NBA player points 171 | ~241-275 (thin −21 absolute to −55 by fixture ratio) | same | **fails** |
| 03Z | 346 (12-22) | | 346 or more | | passes |
| 04Z | 240 (12-22) | `exec_backfill_net_read` 288, ride board 117 | 240 | | **fails**; the top one is a by-hand box read, not a cron |
| 05Z-07Z | 296 or more (12-21; 12-22 not yet sampled) | | 296 or more | | passes |

**What is left in the failing hours:** the NBA combo writer (~99 MB after W171.3, Mac fixture), NHL staked on a due pass (139), NBA player points (171), thin capture (the rest of its peak),
the dashboard (~80), the ride board (117). `run_accept`, `run_pregame.py` and `exec_backfill_net_read` topped earlier evenings and were not in this block.

**Cron minutes not moved.** Combo, NHL staked, pregame shadow, thin capture, player points, ride board and `run_pregame` already take the shared `big_lock` before their heavy imports.
Two of them resident at once therefore means (inference) a holder ran past the waiter's limit (90-240 s, plus up to 300 s while memory is short). A new minute does not shorten a holder, and a moved
line needs a box reinstall. To confirm: count `BIG_LOCK_TIMEOUT` lines in the box logs for 00Z-02Z. The `nba_engine` live arms do not take the lock; adding it could delay a pre-tip read by minutes, so it was not added.

## Lock lines (GG-1774)

`deploy/` has exactly two `flock -w` lines: `nba_engine_v3` and `nba_engine_catchup`. Both now write one `SKIP_LOCKED` line to `logs/t3_skips.jsonl` on giving up. A test fails any future `flock -w` line that does not.

**The box still runs the old lines.** Deploy does not rewrite the crontab, and running either installer alone would append a second copy. Each needs uninstall then install
(`nba_engine_v3_cron_uninstall` / `_install`, `nba_engine_catchup_uninstall` / `_install`), each approved by name, on a green surface budget.
Not verified: that the box's two lines sit inside those installers' BEGIN/END blocks.

## The two traps

- **GG-2080:** `nfl_inplay_install.py` now replaces its cron block. New allowlisted task `nfl_inplay_switch_install`. The stage-1 patch now holds only the registry and cron lines.
- **GG-2059:** the in-play silence probe ignores `apisports_capture.jsonl` as well as `pass_log.jsonl`, so captures alone no longer read as priced rows.

## Un-blinding H-INPLAY-NFL-1

The recorder has written nothing since 12-04 because ESPN refuses the box (GG-2037). To restart it: on a green evening (every hour at 280 MB or more), apply `flip_1_capture.patch` and approve
`nfl_inplay_switch_install` by name, which switches the source to API-Sports and records captures only. After one game, read the timer unit from the captures; stage 2 sets it (that prices the Q4 T5 cells,
not this hypothesis); stage 3 turns on ARITH for this hypothesis. Each stage takes its own green evening and readback. **The FLOW half stays blind**: no permitted source gives down, distance or possession.
The look needs 40 games and 300 priceable rows per cell. By the runbook calendar, stage 3 needs to be on by about the 12-27 slate to reach 40 games in the regular season (estimate);
later, it is unlikely before next season. Not verified: the timer unit, API-Sports' lag, the key on the box, memory with polling on.

## What W160.3 (PR #800) added

- MLB engine: park factors, strikeout / total-base / home-run / RBI draws, first-five scores, a bullpen-fatigue hook, and a shared-board draw emitter. A 2,429-game backtest and its draft pre-registration.
- **Finding: the engine prices 2026 totals about 7 points low and batter props (hits, total bases, strikeouts) about 3 points high** (GG-2085). Park and bullpen effects are within noise. The Kalshi price join was not run.
- **Today's forecasts are unchanged:** park and fatigue are off unless passed in. Against main on synthetic inputs, 120 simulator arrays over 20 games and the play-data inputs were identical; only new keys were added.
- Main had touched `board_draws/adapters.py` since (the NBA docstring only, W161.1); nothing replaced the MLB work. `RESULT_W160_3.md` §6 calls the emitter a stand-in; the code uses the shared `GameDraws` contract.

## To run

`mem_sample_read` a day after this deploys, after an evening with NBA and NHL games. Then compare 00Z-07Z with the table above.
