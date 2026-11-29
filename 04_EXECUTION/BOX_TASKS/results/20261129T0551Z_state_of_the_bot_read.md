# Box task `state_of_the_bot_read` — 20261129T0551Z_state_of_the_bot_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0551Z_state_of_the_bot_read.toml`
- note: W133.1 step 7
- ran: 2026-11-29T06:01:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/state_of_the_bot.py`

```
# STATE OF THE BOT - read 2026-11-29T05:53:56Z

Measured by `scripts/state_of_the_bot.py` (read-only) on host `earlgrey` (the box when run by the box task). Checkout: `359b6710 2026-11-28T21:51:14-08:00 Box task request: 20261129T0551Z_state_of_the_bot_read (W133.1)`. No line below is written from memory;
a section that could not be read says so. Data epoch for orders: 2026-11-06T01:03:42Z.

## NBA

**Arms logging** (rows with a timestamp; silent-arms status)

| arm | status | games in window | rows 24h | rows 7d | last row |
|---|---|---|---|---|---|
| nba_engine_v1 | ok | 5 | 510 | 4590 | 2026-11-29T00:32Z |
| nba_engine_v2 | ok | 5 | 510 | 4590 | 2026-11-29T00:32Z |
| nba_engine_v3 | ok | 5 | 510 | 4590 | 2026-11-29T00:33Z |
| nba_preseason_shadow | idle | 0 | 0 | 0 | n/a |
| nba_shadow | ok | 5 | 4038 | 35855 | 2026-11-29T01:14Z |
| nba_player_points_shadow | ok | 5 | 1737 | 15836 | 2026-11-29T01:14Z |
| nba_player_points_minutes_shadow | ok | 5 | 453 | 4143 | 2026-11-29T01:14Z |
| nba_props_exp047 | ok | 5 | 9426 | 68377 | 2026-11-29T05:39Z |
| nba_props_exp047_c1 | idle | 0 | 0 | 0 | n/a |
| nba_props_exp047_c2 | ok | 5 | 9425 | 35586 | 2026-11-29T05:39Z |
| nba_props_exp047_s | ok | 5 | 9430 | 20680 | 2026-11-29T05:39Z |
| nba_combo_shadow | ok | 5 | 1130 | 3322 | 2026-11-29T00:41Z |
| combo_rfq_demo | silent | 5 | 0 | 29 | 2026-11-26T18:18Z |

**Demo orders** (arm-order log, post-epoch)

| arm | orders 24h/7d/epoch | would 7d | skips 7d | refused epoch |
|---|---|---|---|---|
| ERROR | 0/0/0 | 0 | 0 | 0 |
| FADE | 4/85/649 | 0 | 33 | 0 |
| MODEL_FADE | 92/457/993 | 0 | 204 | 45 |
| MOMENTUM | 22/178/760 | 0 | 135 | 0 |
| NO_BET | 0/0/0 | 0 | 34353 | 0 |
| RIDE | 55/180/701 | 0 | 197 | 2 |
- fills (complete join, all sides): 264 filled of 3103 placed (full 259, partial 5; 0 unresolved - older than the venue's fill horizon, not counted unfilled); fill rate +0.085 on n=3103; settled 264; P&L per filled contract +0.069 before / +0.059 after fees on 740.0 contracts; win rate fills +0.515 (n=264) vs non-fills +0.438 (n=2834)
- **D6** 7/28 cells wired through 7 layers (cells per layer 15/12/12/9/7/8/8)

## NFL

**Arms logging** (rows with a timestamp; silent-arms status)

| arm | status | games in window | rows 24h | rows 7d | last row |
|---|---|---|---|---|---|
| nfl_shadow | idle | 0 | 2887 | 17124 | 2026-11-29T00:05Z |
| nfl_qb_challenger | idle | 0 | 80 | 192 | 2026-11-29T00:14Z |
| nfl_passyds_snap | idle | 0 | 894 | 2204 | 2026-11-29T02:02Z |

**Demo orders** (arm-order log, post-epoch)

| arm | orders 24h/7d/epoch | would 7d | skips 7d | refused epoch |
|---|---|---|---|---|
| ERROR | 0/0/0 | 0 | 0 | 0 |
| FADE | 0/0/15 | 0 | 0 | 0 |
| MOMENTUM | 0/0/1 | 0 | 0 | 0 |
| NO_BET | 0/0/0 | 0 | 17124 | 0 |
| RIDE | 0/0/47 | 0 | 0 | 0 |
- fills (complete join, all sides): 16 filled of 63 placed (full 16, partial 0; 0 unresolved - older than the venue's fill horizon, not counted unfilled); fill rate +0.254 on n=63; settled 16; P&L per filled contract +0.052 before / +0.041 after fees on 26.0 contracts; win rate fills +0.750 (n=16) vs non-fills +0.681 (n=47)
- **D6** 5/32 cells wired through 7 layers (cells per layer 13/12/12/9/9/9/5)

## NHL

**Arms logging** (rows with a timestamp; silent-arms status)

| arm | status | games in window | rows 24h | rows 7d | last row |
|---|---|---|---|---|---|
| nhl_shadow | ok | 13 | 456 | 2363 | 2026-11-29T02:36Z |
| nhl_inplay_shadow | idle | 0 | 0 | 0 | n/a |

**Demo orders** (arm-order log, post-epoch)

| arm | orders 24h/7d/epoch | would 7d | skips 7d | refused epoch |
|---|---|---|---|---|
| ERROR | 0/0/0 | 0 | 0 | 0 |
| FADE | 5/11/55 | 0 | 8 | 0 |
| MODEL_FADE | 15/65/147 | 0 | 31 | 0 |
| MOMENTUM | 0/7/42 | 0 | 0 | 0 |
| NO_BET | 0/0/0 | 0 | 1895 | 0 |
| RIDE | 32/153/446 | 0 | 128 | 0 |
| UNROUTED | 0/0/0 | 0 | 0 | 0 |
- fills (complete join, all sides): 3 filled of 690 placed (full 3, partial 0; 0 unresolved - older than the venue's fill horizon, not counted unfilled); fill rate +0.004 on n=690; settled 3; P&L per filled contract -0.223 before / -0.239 after fees on 6.0 contracts; win rate fills +0.333 (n=3) vs non-fills +0.641 (n=677)
- **D6** 7/21 cells wired through 7 layers (cells per layer 9/9/9/9/7/8/8)

## MLB

**Arms logging** (rows with a timestamp; silent-arms status)

| arm | status | games in window | rows 24h | rows 7d | last row |
|---|---|---|---|---|---|
| mlb_shadow | idle | 0 | 0 | 0 | n/a |
| t1_mlb | idle | 0 | n/a | n/a | 2026-11-28T22:15:46.938000+00:00 |
| t4_mlb | idle | 0 | n/a | n/a | 2026-10-29T03:10:34.714537+00:00 |

**Demo orders** (arm-order log, post-epoch)

- no arm-order rows for this sport
- **D6** 0/42 cells wired through 7 layers (cells per layer 3/12/0/3/0/0/0)

## Cross-sport arms (ride board, arm-order router)

**Arms logging** (rows with a timestamp; silent-arms status)

| arm | status | games in window | rows 24h | rows 7d | last row |
|---|---|---|---|---|---|
| ride_board | ok | 18 | 21851 | 172779 | 2026-11-29T05:53Z |
| arm_orders | ok | 18 | n/a | n/a | 2026-11-29T02:37:18+00:00 |

**Demo orders** (arm-order log, post-epoch)

- no arm-order rows for this sport
- fills (complete join, all sides): 283 filled of 3856 placed (full 278, partial 5; 0 unresolved - older than the venue's fill horizon, not counted unfilled); fill rate +0.073 on n=3856; settled 283; P&L per filled contract +0.066 before / +0.056 after fees on 772.0 contracts; win rate fills +0.526 (n=283) vs non-fills +0.480 (n=3558)
- D6: not computed (sport not in read)

## Fill join (E1/E2/E3, every post-epoch demo order)

Venue fills pulled 49662 (complete=True); settlements 10199 (complete=True). Oldest fill the venue still returns: 2026-05-19T01:09:00Z (newer than the epoch: False); orders older than that horizon, unresolvable: 0 of 3856.

| book (sport/family/arm/side) | placed | filled | rate (n) | settled | P&L/contract pre / post fee | win fills (n) vs non-fills (n) |
|---|---|---|---|---|---|---|
| NBA/total/MODEL_FADE/yes | 693 | 6 | +0.009 (693) | 6 | +0.362 / +0.350 | +0.667 (6) vs +0.298 (682) |
| NBA/spread/FADE/yes | 393 | 38 | +0.097 (393) | 38 | +0.102 / +0.095 | +0.210 (38) vs +0.144 (355) |
| NBA/spread/RIDE/no | 339 | 21 | +0.062 (339) | 21 | +0.078 / +0.064 | +0.762 (21) vs +0.887 (318) |
| NBA/spread/MOMENTUM/yes | 235 | 73 | +0.311 (235) | 73 | +0.083 / +0.073 | +0.438 (73) vs +0.321 (162) |
| NHL/total/RIDE/yes | 213 | 0 | +0.000 (213) | 0 | n/a / n/a | n/a (0) vs +0.894 (208) |
| NBA/team_total/MOMENTUM/no | 204 | 0 | +0.000 (204) | 0 | n/a / n/a | n/a (0) vs +0.524 (204) |
| NBA/total/MOMENTUM/no | 184 | 36 | +0.196 (184) | 36 | +0.045 / +0.037 | +0.833 (36) vs +0.547 (148) |
| NBA/spread/MODEL_FADE/yes | 158 | 22 | +0.139 (158) | 22 | -0.156 / -0.167 | +0.136 (22) vs +0.169 (136) |
| NHL/total/RIDE/no | 130 | 0 | +0.000 (130) | 0 | n/a / n/a | n/a (0) vs +0.724 (127) |
| NBA/team_total/RIDE/no | 112 | 0 | +0.000 (112) | 0 | n/a / n/a | n/a (0) vs +0.812 (112) |

D6 overall: **19/129** read 2026-11-29T05:53:56Z (161679 arm-order rows, 299018 ledger rows).

## Installs pending (registry status = paused: built, registered, not running)

- `cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1 --refresh` - MLB game-market pre-game shadow arm: evaluates and logs forecasts for its band, no orders (T1).
- `systemd|t4-mlb.timer` - Timer unit for t4-mlb; enabled but dead since 2026-07-04, the service runs persistently instead.
- `workflow|nhl_goalie_probe.yml` - Read-only probe every 10 minutes in the NHL evening window timing when api-web.nhle.com first shows a confirmed starting goalie (EXP-036 T3); appends to the dat
- `workflow|post_game_resolve.yml` - Post-game resolve job; schedule paused since 2026-07-29 (T-399), manual dispatch only.
- `cron|55 21,22,23 * * *|scripts/news_burst_capture.py --interval 20 --minutes 30` - W107.2 B-060: 30-min ~20 s top-of-book burst of open NBA game-line markets around the injury-report publish window, to measure a news lag the 20-min archive can
- `cron|47 * * * *|scripts/run_props_arm_orders.py` - EXP-NBAPROPS-002 / W130.2: flat $1 DEMO orders for the 14 kept NBA props leaves (ADR-0072 placement, kelly 0, demo host only, own caps $51 per event / $408 per 
- `cron|29 13 * * *|scripts/run_nhl_event_store_refresh.py` - W116.3 / B-092 (GG-1953): daily refresh of the NHL event store (current + previous season; resumable fetch of public NHL API games, streamed two-season compile,
- `cron|17 14 * * *|scripts/run_disk_retention.py` - W118.4 / B-102: daily disk retention -- gzip-compress (sha256 round trip, never delete) old evidence files whose readers read .gz (KALSHI_HISTORY raw stores, mi
- `cron|2,22,42 6-16 * * *|scripts/archive_dense_capture.py --mode props` - W124.4 dense capture (props from first listing, 06-16 UTC gap). PROOF P3: W123 H1/H3/H4 could not be judged on thin data. Public Kalshi endpoints, no orders. PA
- `cron|3-58/5 * * * *|scripts/archive_dense_capture.py --mode games` - W124.4 dense capture (5-min game-family snapshots in the 3 h before start). PROOF P3: W123 H1/H3/H4 could not be judged on thin data. Public Kalshi endpoints, n
- `cron|1-56/5 * * * *|scripts/archive_dense_capture.py --mode prints` - W124.4 dense capture (public trade prints forward). PROOF P3: W123 H1/H3/H4 could not be judged on thin data. Public Kalshi endpoints, no orders. PAUSED until t
- `cron|0 10 * * 2|scripts/run_evidence_weekly.py` - W121.1: weekly evidence look (Tuesday 10:00 UTC cut) -- per-leaf per-arm pooled posterior and e-process for v1 and every candidate map, carried forward from the
- `cron|23 */2 * * 0,1,4,6|scripts/nfl_combo_shadow.py` - W133.4 pot-of-gold combo arm, NFL: prices every open Kalshi NFL same-game combo from the NFL board's exact joint (margin, total) and logs model P, market P, edg
- `cron|17 9 * * *|scripts/data_offload.py --scope` - W128.5 data offload: MoneyPuck, NHL API (goalie logs, officials), Baseball Savant CSVs and MLB boxscores fetched by the server instead of Muse chunks. DEPTH D4 
- `cron|10 14,17,20,23 * 3-10 *|scripts/mlb_board_daily.py` - W129.3 MLB daily board: prices the day's slate with the MLB engine from SYNCED off-box inputs (no network) so shadow rows carry engine_p / engine_gap (EXP-MLBEN
- `cron|*/2 17-23,0-6 * * *|scripts/nhl_inplay_shadow.py` - W129.7: NHL in-play shadow pricer (T4NHL-ARITH). Polls the NHL public live feed every 2 minutes in the game window, prices the open Kalshi NHL game / spread / t
- `cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py` - W130.1: NFL in-play shadow pricer (T4NFL-ARITH and T4NFL-FLOW). Polls the ESPN live plays feed every 2 minutes in the game window, prices the open Kalshi NFL ga

## Last wave's verdicts (first_look_verdicts_read.py, newest engine JSON)

~~~
engine file: engine_20261128T135335Z.json  generated: 2026-11-28T13:49:01Z
summary: {"cells": 49, "logging": 49, "with_outcomes": 46, "reached_look": 25}
cells with a released verdict: 25 of 49

cell | n | d-Brier vs market [95% CI] | d-Brier vs climatology [95% CI] | verdict | next look
NFL_NFL_GAME_TOTAL_T1 | 60 | -0.0161 [-0.0294, -0.0027] | +0.0024 [-0.0079, +0.0128] | RULED_OUT | first look reached
NFL_NFL_GAME_TOTAL_T2 | 60 | -0.0157 [-0.0299, -0.0011] | +0.0024 [-0.0073, +0.0131] | RULED_OUT | first look reached
NFL_NFL_GAME_TOTAL_T3 | 60 | -0.0140 [-0.0279, +0.0007] | +0.0023 [-0.0074, +0.0128] | SHADOW | first look reached
NFL_NFL_MONEYLINE_T1 | 60 | -0.0061 [-0.0343, +0.0254] | +0.0174 [-0.0150, +0.0476] | SHADOW | first look reached
NFL_NFL_MONEYLINE_T2 | 60 | -0.0070 [-0.0360, +0.0250] | +0.0174 [-0.0166, +0.0487] | SHADOW | first look reached
NFL_NFL_MONEYLINE_T3 | 60 | -0.0075 [-0.0364, +0.0239] | +0.0174 [-0.0166, +0.0487] | SHADOW | first look reached
NFL_NFL_SPREAD_T1 | 60 | -0.0076 [-0.0217, +0.0078] | +0.0049 [-0.0112, +0.0200] | SHADOW | first look reached
NFL_NFL_SPREAD_T2 | 60 | -0.0084 [-0.0232, +0.0078] | +0.0049 [-0.0113, +0.0202] | SHADOW | first look reached
NFL_NFL_SPREAD_T3 | 60 | -0.0080 [-0.0231, +0.0082] | +0.0061 [-0.0105, +0.0212] | SHADOW | first look reached
NFL_NFL_TEAM_TOTAL_T1 | 60 | -0.0071 [-0.0148, +0.0009] | +0.0023 [-0.0052, +0.0092] | SHADOW | first look reached
NFL_NFL_TEAM_TOTAL_T2 | 60 | -0.0076 [-0.0151, +0.0006] | +0.0023 [-0.0054, +0.0096] | SHADOW | first look reached
NFL_NFL_TEAM_TOTAL_T3 | 60 | -0.0070 [-0.0148, +0.0015] | +0.0030 [-0.0052, +0.0107] | SHADOW | first look reached
NFLQB_NFL_MONEYLINE_T1 | 60 | -0.0096 [-0.0296, +0.0122] | +0.0446 [+0.0150, +0.0744] | SHADOW | first look reached
NBA_NBA_GAME_TOTAL_T1 | 150 | -0.0037 [-0.0122, +0.0040] | +0.0107 [-0.0107, +0.0310] | SHADOW | first look reached
NBA_NBA_GAME_TOTAL_T2 | 150 | -0.0113 [-0.0194, -0.0035] | +0.0090 [-0.0115, +0.0310] | RULED_OUT | first look reached
NBA_NBA_GAME_TOTAL_T3 | 150 | -0.0140 [-0.0238, -0.0042] | +0.0179 [-0.0020, +0.0380] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T1 | 150 | -0.0226 [-0.0456, -0.0001] | +0.0375 [+0.0062, +0.0672] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T2 | 150 | -0.0267 [-0.0472, -0.0067] | +0.0400 [+0.0098, +0.0702] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T3 | 150 | -0.0274 [-0.0483, -0.0075] | +0.0423 [+0.0118, +0.0720] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T1 | 150 | -0.0138 [-0.0257, -0.0024] | +0.0132 [-0.0052, +0.0323] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T2 | 150 | -0.0186 [-0.0295, -0.0075] | +0.0124 [-0.0058, +0.0303] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T3 | 150 | -0.0155 [-0.0260, -0.0047] | +0.0175 [-0.0009, +0.0364] | RULED_OUT | first look reached
NBA_NBA_TEAM_TOTAL_T1 | 150 | -0.0037 [-0.0114, +0.0045] | +0.0126 [-0.0029, +0.0274] | SHADOW | first look reached
NBA_NBA_TEAM_TOTAL_T2 | 150 | -0.0111 [-0.0173, -0.0047
~~~

## Red signals

- arm SILENT: NBA combo RFQ demo execution (W130.3) is SILENT: 5 game(s) started in the last 12h but no rows for 59.6h (last row 2026-11-26 18:18Z)
- health: [FAIL] mlb_board_arm_date: NOT ARMED: opening day 2026-05-12 (schedule_cache), arm-by 2026-05-05, today 2026-11-28; approve mlb_board_install
- box: SURFACE BUDGET RED: healthcheck: UNHEALTHY: 1 fault(s), 0 warning(s); SILENT ARM NBA combo RFQ demo execution (W130.3): NBA combo RFQ demo execution (W130.3) is SILENT: 5 game(s) started in the last 12h but no rows for 59.7h (last row 2026-

## Raw health / budget / deploy reads

~~~
=== VPS Health Check (W72.3) ===
[FAIL] mlb_board_arm_date: NOT ARMED: opening day 2026-05-12 (schedule_cache), arm-by 2026-05-05, today 2026-11-28; approve mlb_board_install
=== UNHEALTHY: 1 fault(s), 0 warning(s) ===

as of 2026-11-29T06:00:54Z · box HEAD 3e7614ac · 97 live components (+0 registry-live NOT installed, excluded) · 0 unreviewed · 0 stale/down/behind · no alarm: 0 unexplained, 9 with a written reason
  registry vs box: 0 installed-but-unmirrored · 0 mirrored-but-not-installed · units 0/0
  healthcheck: UNHEALTHY: 1 fault(s), 0 warning(s) · deploy: docs_only @ 2026-11-29T05:58:02Z
  systemd|pmbot-web-dashboard.service    active/running   run f4eba139 · 0.0h behind HEAD · restarts 0
  systemd|t4-mlb.service                 active/running   run f4eba139 · 0.0h behind HEAD · restarts 0
  SURFACE BUDGET RED: healthcheck: UNHEALTHY: 1 fault(s), 0 warning(s); SILENT ARM NBA combo RFQ demo execution (W130.3): NBA combo RFQ demo execution (W130.3) is SILENT: 5 game(s) started in the last 12h but no rows for 59.7h (last row 2026-11-26 18:18Z)

DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-11-29T05:58:02Z
  OK box HEAD 3e7614ac = origin/main
  OK t4-mlb runs box HEAD code (3e7614ac; started 2026-11-29T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (3e7614ac; started 2026-11-29T05:18:45Z)
~~~


```
