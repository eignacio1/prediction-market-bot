# Box task `running_inventory_read` — 20261223T041546Z_running_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T041546Z_running_inventory_read.toml`
- note: SW-12: R1/R2 readback after Wave 171
- ran: 2026-12-23T04:18:53Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/running_inventory_read.py`

```
[mem-wait] waited 0s; MemAvailable=470MB floor=250MB max_wait=40s
RUNNING readback 2026-12-23T04:16Z · box ledgers · running = newest row inside B1H's 36 h grace · rows48h = rows in the last 48 h
R1 preparation   engine_model   5 / 20  running · 0 installed not writing · 3 off · 12 UNKNOWN · not counted: 1 out of season, 0 identity-copy
R1 preparation   tree_split     0 / 2   running · 0 installed not writing · 2 off · 0 UNKNOWN
R1 preparation   logging_key    0 / 2   running · 0 installed not writing · 2 off · 0 UNKNOWN
R1 preparation   box_install   19 / 33  running · 2 installed not writing · 7 off · 5 UNKNOWN · not counted: 2 out of season, 0 identity-copy
R1 preparation   muse_intake    0 / 39  running · 0 installed not writing · 35 off · 4 UNKNOWN
R1 incident      cell_runner   65 / 72  running · 4 installed not writing · 3 off · 0 UNKNOWN · not counted: 4 out of season, 4 identity-copy
R1 incident      engine_model   1 / 5   running · 0 installed not writing · 4 off · 0 UNKNOWN
R1 incident      tree_split     2 / 16  running · 0 installed not writing · 10 off · 4 UNKNOWN
R1 incident      logging_key    0 / 8   running · 0 installed not writing · 8 off · 0 UNKNOWN
R1 incident      order_path     4 / 13  running · 3 installed not writing · 2 off · 4 UNKNOWN
R1 incident      box_install   44 / 56  running · 0 installed not writing · 12 off · 0 UNKNOWN
R1 incident      install_key   16 / 28  running · 1 installed not writing · 8 off · 3 UNKNOWN
R1 post_incident logging_key    0 / 4   running · 0 installed not writing · 4 off · 0 UNKNOWN
R1 post_incident box_install   30 / 34  running · 0 installed not writing · 4 off · 0 UNKNOWN
C|install:cron|* * * * *|scripts/demo_cancel_sweeper.py|box_install|incident|running|2026-12-23T00:17Z|-|-|-
C|install:cron|* * * * *|scripts/mem_sample.py|box_install|preparation|running|2026-12-23T04:16Z|-|-|-
C|install:cron|*/2 17-23,0-6 * * *|scripts/nhl_inplay_shadow.py|box_install|incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py|box_install|incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|*/20 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 2 --out exp_output/PRICE_ARCHIVE --series KXMLBGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|*/20 22-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 2 --out exp_output/PRICE_ARCHIVE --series KXMLBGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|0 10 * * 2|scripts/run_evidence_weekly.py|box_install|post_incident|running|2026-12-22T10:02Z|-|-|-
C|install:cron|0 11 * * *|scripts/run_board_engines.py|box_install|incident|off|-|-|approval|2
C|install:cron|0 11 * * *|src/prediction_market_bot/run_mlb_paper_trade.py|box_install|incident|running|2026-12-22T11:00Z|-|-|-
C|install:cron|0 14 * * *|scripts/run_nhl_shadow_staked.py --band T1 --run-id T1-$(date|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|0 14 * * 1|deploy/check_model_freshness.py|box_install|preparation|running|2026-12-21T14:00Z|-|-|-
C|install:cron|0 17 * * *|deploy/healthcheck.sh|box_install|preparation|running|2026-12-22T17:00Z|-|-|-
C|install:cron|0 18 * * *|src/prediction_market_bot/run_paper_trade.py|box_install|incident|running|2026-12-22T18:00Z|-|-|-
C|install:cron|0 23 * * *|src/prediction_market_bot/run_t4_live.py|box_install|incident|running|2026-12-23T04:15Z|-|-|-
C|install:cron|0 6 * * *|src/prediction_market_bot/run_resolve.py|box_install|incident|running|2026-12-22T06:00Z|-|-|-
C|install:cron|0 9 * * *|scripts/nhl_backfill.py --refresh-schedule --seasons 2026|box_install|preparation|running|2026-12-23T03:18Z|-|-|-
C|install:cron|1,11,21,31,41,51 * * * *|scripts/run_nba_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-23T04:11Z|-|-|-
C|install:cron|1,16,31,46 0-3 * * *|src/prediction_market_bot/run_t3_pretip.py|box_install|incident|running|2026-12-23T03:46Z|-|-|-
C|install:cron|1,16,31,46 20-23 * * *|src/prediction_market_bot/run_t3_pretip.py|box_install|incident|running|2026-12-23T03:46Z|-|-|-
C|install:cron|1-56/5 * * * *|scripts/archive_dense_capture.py --mode prints|box_install|post_incident|off|-|-|approval|30
C|install:cron|10 * * * *|scripts/run_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-23T04:10Z|-|-|-
C|install:cron|10 14 * * 1|scripts/run_mlb_calib_monitor.py|box_install|post_incident|running|2026-12-21T14:10Z|-|-|-
C|install:cron|10 14,17,20,23 * 3-10 *|scripts/mlb_board_daily.py|box_install|post_incident|off|-|-|approval|28
C|install:cron|11 */6 * * *|scripts/run_nba_pregame_shadow.py --bands T1|box_install|incident|running|2026-12-23T01:28Z|-|-|-
C|install:cron|11,31,51 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|11,31,51 17-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|12 * * * *|scripts/run_mlb_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-23T04:12Z|-|-|-
C|install:cron|14 */6 * * *|scripts/run_nfl_qb_challenger_shadow.py --bands T1|box_install|incident|running|2026-12-23T00:14Z|-|-|-
C|install:cron|14,24,44,54 * * * *|scripts/run_nba_player_points_shadow.py --bands T3|box_install|incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|14,44 0-5,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNBAPTS|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|15 * * * *|scripts/nhl_shadow_settle.py|box_install|post_incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|16 * * * *|scripts/run_nba_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|17 14 * * *|scripts/run_disk_retention.py|box_install|preparation|running|2026-12-22T14:17Z|-|-|-
C|install:cron|17 18 * * *|scripts/combo_rfq_demo.py|box_install|incident|running|2026-12-22T18:23Z|-|-|-
C|install:cron|17 9 * * *|scripts/data_offload.py --scope|box_install|preparation|off|-|-|approval|29
C|install:cron|17,47 0-5,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNHLGOAL|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|18 11 * * 0|scripts/nba_player_box_backfill.py --seasons 2026|box_install|preparation|running|2026-12-20T11:18Z|-|-|-
C|install:cron|18 12-16 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|2,12,22,32,42,52 16-23,0-4 * * *|--no-refresh --no-refresh --raw exp_output/NBA_EVENTS/raw --raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-23T02:32Z|-|-|-
C|install:cron|2,17,32,47 0-3 * * *|src/prediction_market_bot/run_t3_mlb_pretip.py|box_install|incident|running|2026-12-23T03:47Z|-|-|-
C|install:cron|2,17,32,47 20-23 * * *|src/prediction_market_bot/run_t3_mlb_pretip.py|box_install|incident|running|2026-12-23T03:47Z|-|-|-
C|install:cron|2,22,42 * * * *|scripts/passyds_prekickoff_snapshot.py|box_install|incident|running|2026-12-23T04:02Z|-|-|-
C|install:cron|2,22,42 6-16 * * *|scripts/archive_dense_capture.py --mode props|box_install|post_incident|off|-|-|approval|30
C|install:cron|20 14 * * 1|scripts/run_band_monitor.py --portfolio logs/paper_portfolio_mlb_t4.json|box_install|post_incident|running|2026-12-21T14:20Z|-|-|-
C|install:cron|21 12-16 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|21 4,10,16,22 * * *|scripts/run_nba_player_points_shadow.py --bands T1|box_install|incident|running|2026-12-22T22:27Z|-|-|-
C|install:cron|22,52 * * * *|scripts/nfl_injury_snapshot.py|box_install|post_incident|running|2026-12-23T03:52Z|-|-|-
C|install:cron|23 */2 * * 0,1,4,6|scripts/nfl_combo_shadow.py|box_install|incident|off|-|-|approval|25
C|install:cron|23 10 * * *|scripts/run_nba_pregame_shadow_settle.py|box_install|post_incident|running|2026-12-22T10:23Z|-|-|-
C|install:cron|23,53 0-3,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNFLPASSYDS|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|25 1 * * *|src/prediction_market_bot/run_pregame.py|box_install|incident|running|2026-12-23T01:26Z|-|-|-
C|install:cron|25 11 * * *|scripts/demo_fill_forward_report.py|box_install|incident|running|2026-12-22T11:43Z|-|-|-
C|install:cron|25 17 * * *|scripts/run_t140_check.py|box_install|preparation|running|2026-12-22T17:25Z|-|-|-
C|install:cron|27 * * * *|scripts/run_nba_player_points_shadow.py --bands T2|box_install|incident|running|2026-12-23T03:27Z|-|-|-
C|install:cron|29 13 * * *|scripts/run_nhl_event_store_refresh.py|box_install|preparation|off|-|-|approval|36
C|install:cron|3,13,23,33,43,53 * * * *|scripts/run_mlb_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-23T04:13Z|-|-|-
C|install:cron|3,13,23,33,43,53 16-23,0-4 * * *|--no-refresh --raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-23T02:33Z|-|-|-
C|install:cron|3,18,33,48 * * * *|scripts/nba_lineup_window_capture.py|box_install|preparation|running|2026-12-23T04:03Z|-|-|-
C|install:cron|3-58/5 * * * *|scripts/archive_dense_capture.py --mode games|box_install|post_incident|off|-|-|approval|30
C|install:cron|3-58/5 * * * *|scripts/ops/vps_deploy.sh|box_install|preparation|not_writing|2026-10-11T16:18Z|-|defect|72
C|install:cron|3-58/5 0-5,17-23 * * *|scripts/run_ride_board.py|box_install|incident|running|2026-12-23T04:13Z|-|-|-
C|install:cron|30 1 * * *|src/prediction_market_bot/run_paper_trade.py|box_install|incident|running|2026-12-23T01:30Z|-|-|-
C|install:cron|30 14 * * *|scripts/run_board_engines.py|box_install|incident|off|-|-|approval|2
C|install:cron|30 19 * * *|src/prediction_market_bot/run_t2_mlb_sameday.py|box_install|incident|running|2026-12-22T19:30Z|-|-|-
C|install:cron|30 6 * * *|src/prediction_market_bot/run_resolve_mlb.py|box_install|incident|running|2026-12-22T06:30Z|-|-|-
C|install:cron|30 8 * * *|src/prediction_market_bot/run_schedule_validator_mlb.py|box_install|preparation|running|2026-12-22T08:30Z|-|-|-
C|install:cron|30 9 * * *|scripts/run_pregame_shadow_settle.py --refresh|box_install|post_incident|running|2026-12-22T09:30Z|-|-|-
C|install:cron|33 12 * * *|cmd:10bda36275|box_install|preparation|running|2026-12-22T15:46Z|-|-|-
C|install:cron|35 10 * * *|scripts/run_nba_player_points_shadow_settle.py|box_install|post_incident|running|2026-12-22T10:35Z|-|-|-
C|install:cron|37 5,22 * * *|scripts/build_picks_sheet.py|box_install|post_incident|running|2026-12-22T22:38Z|-|-|-
C|install:cron|39 * * * *|scripts/run_nba_engine_props_shadow.py|box_install|incident|running|2026-12-23T03:40Z|-|-|-
C|install:cron|4 10 * * *|scripts/nba_player_box_backfill.py --seasons 2027|box_install|preparation|running|2026-12-22T10:04Z|-|-|-
C|install:cron|4,34 0-1 * * *|scripts/run_nhl_shadow_staked.py --band T2 --run-id T2-$(date|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|4,34 15-23 * * *|scripts/run_nhl_shadow_staked.py --band T2 --run-id T2-$(date|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|40 12 * * *|scripts/nba_cell_autoflip.py|box_install|incident|running|2026-12-22T12:40Z|-|-|-
C|install:cron|41 * * * *|scripts/nba_combo_shadow.py|box_install|incident|running|2026-12-23T03:44Z|-|-|-
C|install:cron|41 0,17,20 * * 0,1,2,5,6|scripts/nfl_multigame_combo_shadow.py|box_install|incident|off|-|-|switch|8
C|install:cron|41 11 * * *|scripts/run_pregame_shadow_settle.py --sport mlb|box_install|post_incident|running|2026-12-22T11:41Z|-|-|-
C|install:cron|41 21 * * 2,3|scripts/source_capture_nfl.py|box_install|preparation|running|2026-12-22T21:41Z|-|-|-
C|install:cron|44 9 * * *|scripts/run_pregame_shadow_settle.py --ledger-dir exp_output/PREGAME_SHADOW_NFLQB --prefix NFLQB|box_install|post_incident|running|2026-12-22T09:44Z|-|-|-
C|install:cron|45 18 * * *|src/prediction_market_bot/run_mlb_pregame.py|box_install|incident|running|2026-12-22T22:15Z|-|-|-
C|install:cron|46 15 * * *|cmd:10bda36275|box_install|preparation|running|2026-12-22T15:46Z|-|-|-
C|install:cron|47 * * * *|scripts/run_props_arm_orders.py|box_install|incident|running|2026-12-23T03:47Z|-|-|-
C|install:cron|47 9 * * *|scripts/nba_backfill.py --seasons 2026|box_install|preparation|running|2026-12-22T09:47Z|-|-|-
C|install:cron|49 13 * * *|scripts/calibration_engine.py|box_install|post_incident|running|2026-12-22T13:55Z|-|-|-
C|install:cron|5 */6 * * *|scripts/run_pregame_shadow.py --bands T1 --refresh|box_install|incident|running|2026-12-23T00:05Z|-|-|-
C|install:cron|5 7 * * *|scripts/run_board_engines.py|box_install|incident|off|-|-|approval|2
C|install:cron|5,25,45 0-3 * * 1|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 0-3 * * 2|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 0-3 * * 4|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 0-3 * * 5|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 17-23 * * 0|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 17-23 * * 3|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|5,25,45 17-23 * * 6|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|51 * * * *|scripts/thin_market_depth_capture.py|box_install|incident|running|2026-12-23T03:55Z|-|-|-
C|install:cron|53 * * * *|scripts/run_props_shape_orders.py --window-min 65|box_install|incident|off|-|-|approval|2
C|install:cron|55 17 * * *|src/prediction_market_bot/run_pregame.py|box_install|incident|running|2026-12-22T18:00Z|-|-|-
C|install:cron|55 21,22,23 * * *|scripts/news_burst_capture.py --interval 20 --minutes 30|box_install|incident|off|-|-|approval|44
C|install:cron|6,16,26,36,46,56 0-2 * * *|scripts/run_nhl_shadow_staked.py --band T3 --run-id T3-$(date|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|6,16,26,36,46,56 17-23 * * *|scripts/run_nhl_shadow_staked.py --band T3 --run-id T3-$(date|box_install|incident|running|2026-12-23T03:18Z|-|-|-
C|install:cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1|box_install|incident|running|2026-12-23T00:07Z|-|-|-
C|install:cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1 --refresh|box_install|incident|off|-|-|switch|81
C|install:cron|7,17,27,37,47,57 16-23,0-4 * * *|--raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-23T04:12Z|-|-|-
C|install:cron|8,18,28,38,48,58 * * * *|scripts/run_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-23T04:08Z|-|-|-
C|install:cron|8,28,48 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|8,28,48 17-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-23T04:14Z|-|-|-
C|install:cron|9,29,49 * * * *|scripts/run_engine_arm_orders.py|box_install|incident|off|-|-|switch|2
C|install:cron|manual (default OFF, never scheduled)|scripts/board_draws_produce.py|box_install|preparation|off|-|-|switch|5
C|install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py|box_install|preparation|off|-|-|switch|7
C|install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py --board|box_install|preparation|off|-|-|switch|7
C|install:cron|manual (default OFF, never scheduled)|scripts/run_pot_of_gold.py|box_install|incident|off|-|-|switch|5
C|install:systemd|pmbot-web-dashboard.service|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:systemd|t4-mlb.service|box_install|incident|off|-|-|season|179
C|install:systemd|t4-mlb.timer|box_install|incident|off|-|-|switch|179
C|install:workflow|box_tasks.yml|box_install|preparation|running|2026-12-22T21:53Z|-|-|-
C|install:workflow|deploy.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|docs_guard.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|mlb_features_sync.yml|box_install|preparation|out_of_season|-|-|-|-
C|install:workflow|mlb_games_cache_sync.yml|box_install|preparation|out_of_season|-|-|-|-
C|install:workflow|muse_live_refresh.yml|box_install|preparation|running|2026-12-22T12:08Z|-|-|-
C|install:workflow|nba_ir_relay.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|nfl_event_store.yml|box_install|preparation|not_writing|2026-12-02T07:23Z|-|defect|20
C|install:workflow|nhl_goalie_probe.yml|box_install|preparation|off|-|-|switch|78
C|install:workflow|post_game_resolve.yml|box_install|preparation|off|-|-|switch|197
C|install:workflow|tests.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|cell:MLB_GAME_TOTAL/T1|cell_runner|incident|running|2026-10-28T06:07Z|0|-|-
C|cell:MLB_GAME_TOTAL/T2|cell_runner|incident|running|2026-10-28T19:12Z|0|-|-
C|cell:MLB_GAME_TOTAL/T3|cell_runner|incident|running|2026-10-28T23:43Z|0|-|-
C|cell:MLB_MONEYLINE/T1|cell_runner|incident|running|2026-10-28T06:07Z|0|-|-
C|cell:MLB_MONEYLINE/T2|cell_runner|incident|running|2026-10-28T19:12Z|0|-|-
C|cell:MLB_MONEYLINE/T3|cell_runner|incident|running|2026-10-28T23:43Z|0|-|-
C|cell:MLB_PLAYER_PROP_HITS/T1|cell_runner|incident|out_of_season|-|-|-|-
C|cell:MLB_PLAYER_PROP_HITS/T2|cell_runner|incident|out_of_season|-|-|-|-
C|cell:MLB_PLAYER_PROP_HITS/T3|cell_runner|incident|out_of_season|-|-|-|-
C|cell:MLB_PLAYER_PROP_HITS/T4M-ARITH|cell_runner|incident|off|-|-|defect|-
C|cell:MLB_PLAYER_PROP_HITS/T4M-FLOW|cell_runner|incident|off|-|-|defect|-
C|cell:MLB_PLAYER_PROP_HITS/T4M-PROJ|cell_runner|incident|out_of_season|-|-|-|-
C|cell:MLB_RUN_LINE/T1|cell_runner|incident|running|2026-10-28T06:07Z|0|-|-
C|cell:MLB_RUN_LINE/T2|cell_runner|incident|running|2026-10-28T19:12Z|0|-|-
C|cell:MLB_RUN_LINE/T3|cell_runner|incident|running|2026-10-28T23:43Z|0|-|-
C|cell:MLB_TEAM_TOTAL/T1|cell_runner|incident|running|2026-10-28T06:07Z|0|-|-
C|cell:MLB_TEAM_TOTAL/T2|cell_runner|incident|running|2026-10-28T19:12Z|0|-|-
C|cell:MLB_TEAM_TOTAL/T3|cell_runner|incident|running|2026-10-28T23:33Z|0|-|-
C|cell:NBA_GAME_TOTAL/T1|cell_runner|incident|running|2026-12-23T00:15Z|899|-|-
C|cell:NBA_GAME_TOTAL/T2|cell_runner|incident|running|2026-12-22T23:20Z|783|-|-
C|cell:NBA_GAME_TOTAL/T3|cell_runner|incident|running|2026-12-23T03:01Z|455|-|-
C|cell:NBA_MONEYLINE/T1|cell_runner|incident|running|2026-12-23T00:15Z|194|-|-
C|cell:NBA_MONEYLINE/T2|cell_runner|incident|running|2026-12-22T23:20Z|54|-|-
C|cell:NBA_MONEYLINE/T3|cell_runner|incident|running|2026-12-23T03:01Z|32|-|-
C|cell:NBA_PLAYER_ASSISTS/T1|cell_runner|incident|running|2026-12-23T03:39Z|2615|-|-
C|cell:NBA_PLAYER_ASSISTS/T2|cell_runner|incident|running|2026-12-22T22:39Z|1803|-|-
C|cell:NBA_PLAYER_ASSISTS/T3|cell_runner|incident|running|2026-12-23T02:39Z|369|-|-
C|cell:NBA_PLAYER_POINTS/T1|cell_runner|incident|running|2026-12-23T03:39Z|3564|-|-
C|cell:NBA_PLAYER_POINTS/T2|cell_runner|incident|running|2026-12-22T22:39Z|4001|-|-
C|cell:NBA_PLAYER_POINTS/T3|cell_runner|incident|running|2026-12-23T02:58Z|1663|-|-
C|cell:NBA_PLAYER_POINTS/T4|cell_runner|incident|off|-|-|approval|-
C|cell:NBA_PLAYER_REBOUNDS/T1|cell_runner|incident|running|2026-12-23T03:39Z|3226|-|-
C|cell:NBA_PLAYER_REBOUNDS/T2|cell_runner|incident|running|2026-12-22T22:39Z|2250|-|-
C|cell:NBA_PLAYER_REBOUNDS/T3|cell_runner|incident|running|2026-12-23T02:39Z|489|-|-
C|cell:NBA_PLAYER_THREES/T1|cell_runner|incident|running|2026-12-23T03:39Z|3523|-|-
C|cell:NBA_PLAYER_THREES/T2|cell_runner|incident|running|2026-12-22T22:39Z|2341|-|-
C|cell:NBA_PLAYER_THREES/T3|cell_runner|incident|running|2026-12-23T02:39Z|492|-|-
C|cell:NBA_SAME_GAME_COMBO/T3|cell_runner|incident|running|2026-12-23T02:45Z|2010|-|-
C|cell:NBA_SPREAD/T1|cell_runner|incident|running|2026-12-23T00:15Z|924|-|-
C|cell:NBA_SPREAD/T2|cell_runner|incident|running|2026-12-22T23:20Z|891|-|-
C|cell:NBA_SPREAD/T3|cell_runner|incident|running|2026-12-23T03:01Z|528|-|-
C|cell:NBA_TEAM_TOTAL/T1|cell_runner|incident|running|2026-12-23T00:15Z|1140|-|-
C|cell:NBA_TEAM_TOTAL/T2|cell_runner|incident|running|2026-12-22T23:20Z|1026|-|-
C|cell:NBA_TEAM_TOTAL/T3|cell_runner|incident|running|2026-12-23T03:01Z|567|-|-
C|cell:NFL_GAME_TOTAL/T1|cell_runner|incident|running|2026-12-21T12:05Z|38|-|-
C|cell:NFL_GAME_TOTAL/T2|cell_runner|incident|running|2026-12-21T21:14Z|76|-|-
C|cell:NFL_GAME_TOTAL/T3|cell_runner|incident|running|2026-12-22T00:43Z|57|-|-
C|cell:NFL_GAME_TOTAL/T4NFL-ARITH|cell_runner|incident|not_writing|2026-12-01T04:14Z|0|memory|-
C|cell:NFL_GAME_TOTAL/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-01T04:14Z|0|-|-
C|cell:NFL_MONEYLINE/T1|cell_runner|incident|running|2026-12-21T12:05Z|4|-|-
C|cell:NFL_MONEYLINE/T2|cell_runner|incident|running|2026-12-21T21:14Z|8|-|-
C|cell:NFL_MONEYLINE/T3|cell_runner|incident|running|2026-12-22T00:43Z|6|-|-
C|cell:NFL_MONEYLINE/T4NFL-ARITH|cell_runner|incident|not_writing|2026-12-01T03:52Z|0|memory|-
C|cell:NFL_MONEYLINE/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-01T03:52Z|0|-|-
C|cell:NFL_PLAYER_PASS_YDS/T1|cell_runner|incident|running|2026-12-21T02:02Z|0|-|-
C|cell:NFL_SPREAD/T1|cell_runner|incident|running|2026-12-21T12:05Z|52|-|-
C|cell:NFL_SPREAD/T2|cell_runner|incident|running|2026-12-21T21:14Z|104|-|-
C|cell:NFL_SPREAD/T3|cell_runner|incident|running|2026-12-22T00:43Z|78|-|-
C|cell:NFL_SPREAD/T4NFL-ARITH|cell_runner|incident|not_writing|2026-12-01T04:14Z|0|memory|-
C|cell:NFL_SPREAD/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-01T04:14Z|0|-|-
C|cell:NFL_TEAM_TOTAL/T1|cell_runner|incident|running|2026-12-21T12:05Z|48|-|-
C|cell:NFL_TEAM_TOTAL/T2|cell_runner|incident|running|2026-12-21T21:14Z|96|-|-
C|cell:NFL_TEAM_TOTAL/T3|cell_runner|incident|running|2026-12-22T00:43Z|69|-|-
C|cell:NFL_TEAM_TOTAL/T4NFL-ARITH|cell_runner|incident|not_writing|2026-12-01T04:16Z|0|memory|-
C|cell:NFL_TEAM_TOTAL/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-01T04:16Z|0|-|-
C|cell:NHL_GAME_TOTAL/T1|cell_runner|incident|running|2026-12-22T14:00Z|124|-|-
C|cell:NHL_GAME_TOTAL/T2|cell_runner|incident|running|2026-12-22T22:34Z|632|-|-
C|cell:NHL_GAME_TOTAL/T3|cell_runner|incident|running|2026-12-23T02:16Z|338|-|-
C|cell:NHL_GAME_TOTAL/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T04:14Z|5595|-|-
C|cell:NHL_GAME_TOTAL/T5|cell_runner|incident|running|2026-12-23T03:44Z|159|-|-
C|cell:NHL_MONEYLINE/T1|cell_runner|incident|running|2026-12-22T14:00Z|28|-|-
C|cell:NHL_MONEYLINE/T2|cell_runner|incident|running|2026-12-22T22:34Z|144|-|-
C|cell:NHL_MONEYLINE/T3|cell_runner|incident|running|2026-12-23T02:16Z|78|-|-
C|cell:NHL_MONEYLINE/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T04:14Z|1581|-|-
C|cell:NHL_MONEYLINE/T5|cell_runner|incident|running|2026-12-23T03:34Z|81|-|-
C|cell:NHL_PUCK_LINE/T1|cell_runner|incident|running|2026-12-22T14:00Z|56|-|-
C|cell:NHL_PUCK_LINE/T2|cell_runner|incident|running|2026-12-22T22:34Z|288|-|-
C|cell:NHL_PUCK_LINE/T3|cell_runner|incident|running|2026-12-23T02:16Z|156|-|-
C|cell:NHL_PUCK_LINE/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T04:14Z|4844|-|-
C|cell:NHL_PUCK_LINE/T5|cell_runner|incident|running|2026-12-23T03:44Z|148|-|-
C|asset:mlb_engine|engine_model|preparation|out_of_season|2026-10-28T23:43Z|0|-|-
C|asset:nba_engine_filters|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:nba_engine_v1|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:nba_engine_v2|engine_model|preparation|running|2026-12-23T03:39Z|22765|-|-
C|asset:nba_engine_v3|engine_model|preparation|running|2026-12-23T03:01Z|11064|-|-
C|asset:nba_engine_v4|engine_model|preparation|UNKNOWN|-|-|-|-
C|asset:nfl_engine|engine_model|preparation|running|2026-12-22T00:43Z|636|-|-
C|asset:nhl_engine|engine_model|preparation|running|2026-12-23T02:59Z|1940|-|-
C|asset:pam_nba_mass_tier|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nba_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nfl_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nfl_wr_mass_tier|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nhl_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_COMBO_SHADOW|engine_model|incident|running|2026-12-23T02:45Z|6928|-|-
C|switch:PM_NBA_AVAILABILITY|engine_model|preparation|off|-|-|switch|2
C|switch:PM_NBA_V4|engine_model|preparation|off|-|-|memory|54
C|switch:PM_NBA_V4_PAM|engine_model|preparation|off|-|-|memory|16
C|switch:PM_NFL_COMBO_SHADOW|engine_model|incident|off|-|-|approval|25
C|switch:PM_NFL_ENGINE_V3|engine_model|preparation|running|2026-12-23T00:05Z|150|-|-
C|switch:PM_NFL_MULTIGAME_COMBO|engine_model|incident|off|-|-|approval|8
C|switch:PM_NHL_INPLAY_FLOW|engine_model|incident|off|-|-|switch|18
C|switch:PM_POT_OF_GOLD|engine_model|incident|off|-|-|approval|5
C|switch:PM_ARM_COST_TABLE|logging_key|post_incident|off|-|-|switch|2
C|switch:PM_BOARD_CHALLENGER|logging_key|incident|off|-|-|switch|7
C|switch:PM_BOARD_PLAYER_RUNGS|logging_key|incident|off|-|-|switch|7
C|switch:PM_BOARD_PROP_SHAPES|logging_key|incident|off|-|-|switch|2
C|switch:PM_ENGINE_ORDER_FAMILIES|logging_key|incident|off|-|-|switch|2
C|switch:PM_FILTER_LEAVES|logging_key|incident|off|-|-|memory|42
C|switch:PM_LEAF_MAP_NEXT|logging_key|post_incident|off|-|-|switch|19
C|switch:PM_MULTIGAME_COMBO|logging_key|incident|off|-|-|switch|29
C|switch:PM_NBA_SETTLE_KALSHI_FALLBACK|logging_key|post_incident|off|-|-|look|78
C|switch:PM_NFL_AVAILABILITY|logging_key|incident|off|-|-|switch|5
C|switch:PM_PAM_NFL_LOG|logging_key|preparation|off|-|-|switch|64
C|switch:PM_PROPS_C1|logging_key|preparation|off|-|-|switch|43
C|switch:PM_SLATE_COVERAGE|logging_key|incident|off|-|-|switch|19
C|switch:PM_SPLIT_POOLING|logging_key|post_incident|off|-|-|switch|33
C|asset:muse_mlb_bullpen_availability|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_mlb_closing_lines_probables_timing|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_mlb_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_mlb_defense_park_umpire|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_mlb_pam_24_archetypes|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_mlb_pitch_arsenals_hitter_vs_pitcher|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_arena_geometry|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_closing_lines_the_anchor|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_data_speed_rest_rules_garbage_time|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_defense_tracking_hustle|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nba_injury_report_route|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_lineups_on_off|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_matchups_who_guards_whom|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_pam_v4_template|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_play_types_tracking|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_player_team_advanced_clutch|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nba_referees|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nfl_charting_motion_play_action|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_coordinators_play_callers|muse_intake|preparation|off|-|-|no_reader|14
C|asset:muse_nfl_coverage_pressure_personnel|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_kalshi_venue_data_all_four_sports|muse_intake|preparation|off|-|-|no_reader|14
C|asset:muse_nfl_kickers_extra_points_4th_down_models|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_line_history_injury_report_timing|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_market_flow_forward_lines_splits_polymarket|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_officiating_crews|muse_intake|preparation|off|-|-|no_reader|14
C|asset:muse_nfl_pam_67_position_archetypes|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_participation_schedule_geometry|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_qb_game_script_l3|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_split_pairs_for_the_crosses|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nfl_venue_surface_weather|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nhl_closing_lines_the_anchor|muse_intake|preparation|off|-|-|no_reader|14
C|asset:muse_nhl_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nhl_goalie_starts_workload|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nhl_late_game_scoring_overtime|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nhl_officials_coaches|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nhl_pam_18_archetypes|muse_intake|preparation|off|-|-|no_reader|50
C|asset:muse_nhl_xg_lines_edge_sources|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|switch:ARM_BOOK_CAPS|order_path|incident|running|2026-12-23T03:18Z|2453|-|-
C|switch:ARM_ORDERS|order_path|incident|running|2026-12-23T03:18Z|13544|-|-
C|switch:ARM_PLACEMENT_POLICY|order_path|incident|not_writing|2026-12-23T01:57Z|768|defect|75
C|switch:PM_COMBO_RFQ_DEMO|order_path|incident|running|2026-12-22T18:23Z|74|-|-
C|switch:PM_EARNED_LEAF_TAKER|order_path|incident|not_writing|2026-12-22T00:43Z|1|defect|18
C|switch:PM_NFL_PER_LEAF_SCOPE|order_path|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_PLACEMENT_BRANCH|order_path|incident|off|-|-|switch|23
C|switch:PM_POT_OF_GOLD_ARM|order_path|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_PROPS_SHAPE_FAMILIES|order_path|incident|off|-|-|switch|2
C|switch:SHADOW_FLAT_STAKE|order_path|incident|running|2026-12-23T03:18Z|1636|-|-
C|asset:factor_seats|tree_split|incident|off|-|-|look|33
C|asset:filter_data|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:filter_splits|tree_split|incident|running|2026-12-23T03:01Z|11064|-|-
C|asset:leaf_map|tree_split|incident|running|2026-12-23T03:01Z|11064|-|-
C|asset:muse_snapshots_nhl_vendored|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:nba_team_zone_table|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:nhl_xg_team_games|tree_split|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_ARCHIVE_SPLITS|tree_split|incident|off|-|-|memory|42
C|switch:PM_MUSE_SNAPSHOT_FAMILIES|tree_split|preparation|off|-|-|approval|15
C|switch:PM_MUSE_SNAPSHOT_VENDOR|tree_split|preparation|off|-|-|approval|15
C|switch:PM_NBA_ARCHIVE_ZONES|tree_split|incident|off|-|-|switch|16
C|switch:PM_NFL_COVERAGE_SPLITS|tree_split|incident|off|-|-|switch|19
C|switch:PM_NFL_PAM_WR_SPLITS|tree_split|incident|off|-|-|switch|42
C|switch:PM_NFL_PLAYLEVEL|tree_split|incident|off|-|-|look|29
C|switch:PM_NFL_SPLITS|tree_split|incident|off|-|-|look|29
C|switch:PM_NFL_V3_SPLITS|tree_split|incident|off|-|-|memory|17
C|switch:PM_NHL_ARCHIVE_XG|tree_split|incident|off|-|-|switch|14
C|switch:PM_PAM_SPLITS|tree_split|incident|off|-|-|memory|23
C|stream:props_arm_orders|order_path|incident|not_writing|-|0|defect|-
C|stream:engine_arm_orders|order_path|incident|UNKNOWN|-|-|-|-
C|stream:props_shape_orders|order_path|incident|UNKNOWN|-|-|-|-
C|producer:board_nfl|engine_model|preparation|UNKNOWN|-|-|-|-
C|producer:board_nba|engine_model|preparation|UNKNOWN|-|-|-|-
C|producer:board_nhl|engine_model|preparation|UNKNOWN|-|-|-|-
C|producer:board_challenger|engine_model|preparation|UNKNOWN|-|-|-|-
C|key:archive_cron_install|install_key|incident|running|2026-12-23T04:14Z|-|-|-
C|key:archive_dense_install|install_key|incident|off|-|-|approval|30
C|key:board_engines_install|install_key|incident|off|-|-|approval|2
C|key:capture_install|install_key|incident|running|2026-12-23T03:55Z|-|-|-
C|key:dashboard_memmax_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:data_offload_install|install_key|incident|off|-|-|approval|29
C|key:disk_retention_install|install_key|incident|running|2026-12-22T14:17Z|-|-|-
C|key:engine_arm_orders_install|install_key|incident|off|-|-|approval|2
C|key:evidence_weekly_install|install_key|incident|running|2026-12-22T10:02Z|-|-|-
C|key:install_batch_w99_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:mem_sample_install|install_key|incident|not_writing|2026-12-01T00:45Z|-|defect|22
C|key:mlb_board_install|install_key|incident|off|-|-|approval|28
C|key:nba_combo_shadow_install|install_key|incident|running|2026-12-23T03:44Z|-|-|-
C|key:nba_engine_catchup_install|install_key|incident|running|2026-12-23T04:13Z|-|-|-
C|key:nba_engine_cron_install|install_key|incident|running|2026-12-23T04:13Z|-|-|-
C|key:nba_engine_props_shadow_install|install_key|incident|running|2026-12-23T03:40Z|-|-|-
C|key:nba_engine_v3_cron_install|install_key|incident|running|2026-12-23T04:13Z|-|-|-
C|key:news_burst_capture_install|install_key|incident|off|-|-|approval|44
C|key:nfl_combo_shadow_install|install_key|incident|off|-|-|approval|25
C|key:nfl_inplay_install|install_key|incident|running|2026-12-23T04:14Z|-|-|-
C|key:nhl_event_store_install|install_key|incident|running|2026-12-22T13:41Z|-|-|-
C|key:nhl_inplay_install|install_key|incident|running|2026-12-23T04:14Z|-|-|-
C|key:picks_sheet_cron_install|install_key|incident|running|2026-12-22T22:38Z|-|-|-
C|key:props_arm_orders_install|install_key|incident|running|2026-12-23T03:47Z|-|-|-
C|key:props_shape_orders_install|install_key|incident|off|-|-|approval|2
C|key:ride_board_install|install_key|incident|running|2026-12-23T04:13Z|-|-|-
C|key:source_capture_install|install_key|incident|running|2026-12-22T21:41Z|-|-|-
C|key:t3_lock_stagger_install|install_key|incident|UNKNOWN|-|-|no_path|-
peak RSS 188 MB

```
