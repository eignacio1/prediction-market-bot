# W175.3 memory fit

## Expert sheet

- Discipline: capacity planning on a small fixed server (site reliability). Terms: peak RSS, MemAvailable floor, headroom, co-residency, serialize (flock), deadline / band.
- Method: read less first, then one-at-a-time through the existing `big_lock`, then move the minute. Rejected: cgroup / `timeout` caps (they kill a job halfway) and a bigger limit.
- Evidence: identical output on a fixture before and after; peak on the box beats a Mac figure; every Mac figure is marked "Mac".
- Reference class: W172.7 (same box, same method): Mac savings of 20-60 MB per job; the bar was still not met.
- Failure modes here: (1) a Mac peak trusted on the box; (2) a job moved past the games it exists for; (3) a lock waiter times out and runs anyway, so two big jobs still meet.
- Data: per-minute sampler minima with the top two processes. Lack: each job's own box peak and the third-largest process. Proxy: largest RSS seen at a low.

## Plan

1. List every hour under 280 MB since 12-15 with its two processes; count the pairs.
2. Fix `run_evidence_weekly.py`, `demo_fill_forward_report.py`, `run_pregame_shadow.py`; diagnose the other three.
3. Replay the sampler record with the new sizes (an estimate: only two processes per low are known).
4. `scripts/job_memory_fit.py`: peak and hours in, fits / does not fit out, 200 MB spare, last 7 days.

## Answer

**The bar is not met.** Worst hour in the last 7 days: 64 MB measured (12-22 10Z, weekly run alone), 128 MB in the replay (18Z, two NBA pregame processes). 11 hours of 24 stay under 280 MB in the replay: 00-02, 04, 17-23. Nothing here is on the box yet: the code needs a deploy and the two changed cron lines a reinstall.

**What fits now** (W171.3 order; "fits" = 200 MB spare in the lowest hour):

| # | piece | answer |
|---|---|---|
| 1 | board draws (`run_board_engines`) | Installed today at 07:05Z and 14:30Z (20:19Z readback; no run yet). **Does not fit by this rule:** NFL step 226 MB (Mac) + parent against lows of 362 / 338 leaves about 121 / 97 MB. An NHL-sized step (168, box) fits 05, 08, 12-13Z, not 07 or 14. Read the first two runs' low. |
| 2 | board challenger + `PM_BOARD_CHALLENGER` | Fits 07Z and 14Z (84 MB, Mac). Whether it has anything to challenge without #1 was not checked. |
| 4 | engine arm orders + `PM_ENGINE_ORDER_FAMILIES` | 149 MB (proxy) fits only 05, 07-08, 12-13Z (also 03, 10 after the fixes). The line runs all day, so it needs its hours cut: check that against H-ENGINE-ORDERS-1 first. |
| 6 | `PM_MULTIGAME_COMBO` | +21 MB (Mac): fits 03-09, 12-16Z, not the evening hours. |
| 3, 5 | props shape, NHL in-play flow | Switches inside running jobs; added MB never measured. |

**The six memory-gated switches** (`PM_FILTER_LEAVES`, `PM_ARCHIVE_SPLITS`, `PM_PAM_SPLITS`, `PM_NFL_V3_SPLITS`, `PM_NBA_V4`, `PM_NBA_V4_PAM`): **none fits as an all-day switch.** The jobs they run in see hours already under 200 MB (00-01, 17-22Z) before they add anything. In the other hours the room is 6-228 MB and each switch's added MB is unmeasured. They still wait on two things: a per-switch box measurement, and the evening pile-up.

## Pile-ups (since 12-15: 49 hourly lows under 280 MB)

Jobs present: pregame 18, NBA combo 14, thin capture 12, `nba_engine.live` 7, `live_v3` 6, NHL staked 6. Pairs: `live` + pregame 7, pregame + thin 5, `live_v3` + thin 4; then combo with pregame / NHL staked / player points, 3 each. Full list: `python3 scripts/job_memory_fit.py --pairs`.

## Fixed

| job | change | MB, Mac fixture | box |
|---|---|---|---|
| `run_evidence_weekly.py` | one market type at a time; slim rows; `big_lock` wait 30 min; counted SKIP_LOCKED | 719 -> 149 | was 626; measure |
| `demo_fill_forward_report.py` | packed cache, streamed sides; `big_lock` wait 15 min; flock + counted SKIP_LOCKED | 235 -> 155 | was 317 (up to 388); estimate 210-256, **not shown under 200** |
| `run_pregame_shadow.py` | exposure gate streams the order history instead of holding it (`exposure_gate.py`, also used by the arm and ride orders) | -31 on 90,000 rows | was 150-187; measure |

Output is identical on fixtures (tests/test_w175_3_memory_fit.py).

## The other three: diagnosis and the one change

- **`thin_market_depth_capture.py`** (up to 230): it takes `big_lock` but waits only 90 s, the shortest on the box, then may run anyway. Change: wait 600 s; a snapshot ten minutes late is still that hour's.
- **`nba_combo_shadow.py`** (up to 205 recently, 381 once): already locked; it loads all open combos and reads the whole box-score store each hour. Change: keep only tonight's teams from the store.
- **`nba_engine.live` / `live_v2`** (up to 146 / 217): every 10 minutes under their own flock only, no `big_lock`. Change: take `big_lock` at both entry points.

Why two locked jobs still meet is inferred (a lock timeout runs anyway); the box logs' `BIG_LOCK_TIMEOUT` counts were not read.

## Replay

Estimate. Each sampled low gains what its two named processes no longer hold (weekly capped at 150, forward x 0.66, pregame -31). No credit for locks or moved minutes; a third process is invisible.

| hour Z | low before | low after (estimate) | who is there after |
|---|---|---|---|
| 00 | 185 (12-23) | 185 | nba_combo_shadow.py 205 + thin_market_depth_capture.py 141 |
| 01 | 167 (12-22) | 167 | run_nhl_shadow_staked.py 139 + web_dashboard.py 136 |
| 02 | 220 (12-22) | 220 | thin_market_depth_capture.py 230 + run_nba_player_points_shadow.py 171 |
| 03 | 346 (12-22) | 377 | - |
| 04 | 230 (12-19) | 230 | run_accept.py 255 + nba_engine.live_v2 141 |
| 05 | 386 (12-18) | 386 | - |
| 06 | 304 (12-19) | 304 | - |
| 07 | 362 (12-18) | 362 | - |
| 08 | 369 (12-18) | 369 | - |
| 09 | 312 (12-19) | 312 | - |
| 10 | 64 (12-22) | 397 | - |
| 11 | 217 (12-21) | 325 | - |
| 12 | 428 (12-18) | 428 | - |
| 13 | 414 (12-21) | 414 | - |
| 14 | 338 (12-20) | 338 | - |
| 15 | 322 (12-20) | 322 | - |
| 16 | 316 (12-22) | 316 | - |
| 17 | 139 (12-21) | 170 | run_pregame_shadow.py 117 + thin_market_depth_capture.py 133 |
| 18 | 128 (12-19) | 128 | run_nba_pregame_shadow.py 165 + run_nba_pregame_shadow.py 164 |
| 19 | 170 (12-19) | 201 | thin_market_depth_capture.py 128 + run_pregame_shadow.py 93 |
| 20 | 124 (12-21) | 155 | run_pregame_shadow.py 147 + thin_market_depth_capture.py 137 |
| 21 | 141 (12-21) | 172 | run_pregame_shadow.py 139 + nba_combo_shadow.py 127 |
| 22 | 123 (12-21) | 154 | run_pregame_shadow.py 136 + nba_engine.live 122 |
| 23 | 206 (12-20) | 215 | run_nba_player_points_shadow.py 170 + nba_combo_shadow.py 121 |

## What fits, every piece

`python3 scripts/job_memory_fit.py`. Ad hoc: `--peak 150 --hours 7,14`. "Mac" figures are not box memory. The weekly job's own 10Z hour is in the "measured" column.

| piece | MB (source) | runs | fits, measured | fits, after W175.3 (estimate) |
|---|---|---|---|---|
| board_draws_produce.py | 168 (box, NHL dry run) | 07, 14Z | does not fit | does not fit |
| run_board_challenger.py | 84 (Mac) | 07, 14Z | fits | fits |
| PM_BOARD_CHALLENGER | 84 (Mac, the challenge step) | 07, 14Z | fits | fits |
| PM_PROPS_SHAPE_FAMILIES | ? (props_shape_orders, hourly) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_BOARD_PROP_SHAPES | ? (board challenger) | 07, 14Z | 07, 14Z only if it adds <= 138-162 MB | 07, 14Z only if it adds <= 138-162 MB |
| run_engine_arm_orders.py | 149 (box proxy: run_props_arm_orders) | all hours | fits 05, 07-08, 12-13Z only | fits 03, 05, 07-08, 10, 12-13Z only |
| PM_ENGINE_ORDER_FAMILIES | 149 (box proxy: run_props_arm_orders) | all hours | fits 05, 07-08, 12-13Z only | fits 03, 05, 07-08, 10, 12-13Z only |
| PM_NHL_INPLAY_FLOW | ? (nhl_inplay_shadow (box 187)) | 00-06, 17-23Z | does not fit 00-01, 17-22Z; 02-06, 23Z only if it adds <= 6-186 MB | does not fit 00-01, 17-18, 20-22Z; 02-06, 19, 23Z only if it adds <= 1-186 MB |
| PM_MULTIGAME_COMBO | 21 (Mac) | all hours | fits 03-09, 12-16Z only | fits 03-16Z only |
| PM_FILTER_LEAVES | ? (pregame runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_ARCHIVE_SPLITS | ? (pregame runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_PAM_SPLITS | ? (pregame runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_NFL_V3_SPLITS | ? (run_pregame_shadow) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_NBA_V4 | ? (nba_engine.live_v3 (box 169)) | 00-04, 16-23Z | does not fit 00-01, 17-22Z; 02-04, 16, 23Z only if it adds <= 6-146 MB | does not fit 00-01, 17-18, 20-22Z; 02-04, 16, 19, 23Z only if it adds <= 1-177 MB |
| PM_NBA_V4_PAM | ? (nba_engine.live_v3 (box 169)) | 00-04, 16-23Z | does not fit 00-01, 17-22Z; 02-04, 16, 23Z only if it adds <= 6-146 MB | does not fit 00-01, 17-18, 20-22Z; 02-04, 16, 19, 23Z only if it adds <= 1-177 MB |
| run_board_challenger.py --board | 84 (Mac) | 21Z | does not fit | does not fit |
| run_pot_of_gold.py | ? (never measured) | 21Z | does not fit | does not fit |
| nfl_multigame_combo_shadow.py | ? (never measured) | 00, 17, 20Z | does not fit | does not fit |
| run_mlb_pregame_shadow.py --bands T1 --refresh | ? (never measured; MLB idle) | 00, 06, 12, 18Z | size needed: room 104 MB at 06, 12Z | size needed: room 104 MB at 06, 12Z |
| PM_NHL_PLAYER_DRAWS | ? (board engines (W174.5, after W171.3)) | 07, 14Z | 07, 14Z only if it adds <= 138-162 MB | 07, 14Z only if it adds <= 138-162 MB |
| PM_NBA_AVAILABILITY | ? (board engines) | 07, 14Z | 07, 14Z only if it adds <= 138-162 MB | 07, 14Z only if it adds <= 138-162 MB |
| PM_NFL_AVAILABILITY | ? (board engines) | 07, 14Z | 07, 14Z only if it adds <= 138-162 MB | 07, 14Z only if it adds <= 138-162 MB |
| PM_BOARD_PLAYER_RUNGS | ? (board challenger) | 07, 14Z | 07, 14Z only if it adds <= 138-162 MB | 07, 14Z only if it adds <= 138-162 MB |
| PM_ARM_COST_TABLE | ? (shadow runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_LEAF_MAP_NEXT | ? (shadow runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_PLACEMENT_BRANCH | ? (shadow runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_SAME_GAME_DRAWS | ? (shadow runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_SPLIT_NET | ? (shadow runners) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_SPLIT_POOLING | ? (weekly evidence run) | 10Z | does not fit | 10Z only if it adds <= 197-197 MB |
| PM_PAM_NFL_LOG | ? (run_pregame_shadow) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_NBA_ARCHIVE_ZONES | ? (NBA pregame runner) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_NFL_COVERAGE_SPLITS | ? (run_pregame_shadow) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| PM_NFL_PAM_WR_SPLITS | ? (run_pregame_shadow) | all hours | does not fit 00-01, 10, 17-22Z; 02-09, 11-16, 23Z only if it adds <= 6-228 MB | does not fit 00-01, 17-18, 20-22Z; 02-16, 19, 23Z only if it adds <= 1-228 MB |
| t4-mlb.timer | retire (W171.3): not memory | none | - | - |
| post_game_resolve.yml | retire (W171.3): runs on GitHub | none | - | - |
| nhl_goalie_probe.yml | runs on GitHub: no box memory | none | - | - |
| PM_SLATE_COVERAGE | retire (W171.3) | none | - | - |
| PM_PROPS_C1 | retire (W171.3) | none | - | - |
| PM_NHL_ARCHIVE_XG | retire (W171.3) | none | - | - |
| run_board_engines.py 07:05Z | 241 (Mac: NFL produce 226 + the parent) | 07Z | does not fit | does not fit |
| run_board_engines.py 11:00Z | 241 (Mac: NFL produce 226 + the parent) | 11Z | does not fit | does not fit |
| run_board_engines.py 14:30Z | 241 (Mac: NFL produce 226 + the parent) | 14Z | does not fit | does not fit |
