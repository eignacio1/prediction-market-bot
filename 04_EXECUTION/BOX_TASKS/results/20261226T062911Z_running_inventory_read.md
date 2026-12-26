# Box task `running_inventory_read` — 20261226T062911Z_running_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T062911Z_running_inventory_read.toml`
- note: whole-project review, operator 22:20 PT
- ran: 2026-12-26T06:31:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/running_inventory_read.py`

```
[mem-wait] waited 0s; MemAvailable=535MB floor=250MB max_wait=40s
RUNNING readback 2026-12-26T06:29Z · box ledgers · running = newest row inside B1H's 36 h grace · rows48h = rows in the last 48 h
R1 preparation   engine_model   8 / 26  running · 1 installed not writing · 7 off · 10 UNKNOWN · not counted: 1 out of season, 0 identity-copy
R1 preparation   tree_split     0 / 2   running · 0 installed not writing · 0 off · 2 UNKNOWN
R1 preparation   logging_key    0 / 4   running · 0 installed not writing · 4 off · 0 UNKNOWN
R1 preparation   box_install   21 / 35  running · 2 installed not writing · 7 off · 5 UNKNOWN · not counted: 2 out of season, 0 identity-copy
R1 preparation   muse_intake    0 / 39  running · 0 installed not writing · 35 off · 4 UNKNOWN
R1 incident      cell_runner   62 / 86  running · 21 installed not writing · 3 off · 0 UNKNOWN · not counted: 4 out of season, 4 identity-copy
R1 incident      engine_model   1 / 10  running · 0 installed not writing · 9 off · 0 UNKNOWN
R1 incident      tree_split     0 / 18  running · 2 installed not writing · 11 off · 5 UNKNOWN
R1 incident      logging_key    1 / 15  running · 0 installed not writing · 13 off · 1 UNKNOWN
R1 incident      order_path     3 / 18  running · 4 installed not writing · 6 off · 5 UNKNOWN
R1 incident      box_install   46 / 60  running · 0 installed not writing · 14 off · 0 UNKNOWN
R1 incident      install_key   18 / 35  running · 1 installed not writing · 10 off · 6 UNKNOWN
R1 post_incident logging_key    0 / 8   running · 0 installed not writing · 8 off · 0 UNKNOWN
R1 post_incident order_path     0 / 1   running · 0 installed not writing · 1 off · 0 UNKNOWN
R1 post_incident box_install   30 / 35  running · 0 installed not writing · 5 off · 0 UNKNOWN
C|install:cron|* * * * *|scripts/demo_cancel_sweeper.py|box_install|incident|running|2026-12-26T02:50Z|-|-|-
C|install:cron|* * * * *|scripts/mem_sample.py|box_install|preparation|running|2026-12-26T06:29Z|-|-|-
C|install:cron|* 0-7,17-23 * * *|scripts/run_nba_inplay_shadow.py|box_install|incident|off|-|-|approval|3
C|install:cron|*/15 0-3 * * *|scripts/run_nba_late_reprice.py|box_install|preparation|running|2026-12-26T03:45Z|-|-|-
C|install:cron|*/15 17-23 * * *|scripts/run_nba_late_reprice.py|box_install|preparation|running|2026-12-26T03:45Z|-|-|-
C|install:cron|*/2 17-23,0-6 * * *|scripts/nhl_inplay_shadow.py|box_install|incident|running|2026-12-26T06:28Z|-|-|-
C|install:cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py|box_install|incident|running|2026-12-26T06:28Z|-|-|-
C|install:cron|*/20 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 2 --out exp_output/PRICE_ARCHIVE --series KXMLBGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|*/20 22-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 2 --out exp_output/PRICE_ARCHIVE --series KXMLBGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|*/5 * * * *|scripts/run_exit_manager.py|box_install|incident|off|-|-|switch|2
C|install:cron|*/5 * * * *|scripts/run_scorer_rest_orders.py|box_install|incident|off|-|-|approval|3
C|install:cron|0 10 * * 2|scripts/run_evidence_weekly.py|box_install|post_incident|running|2026-12-22T10:02Z|-|-|-
C|install:cron|0 11 * * *|scripts/run_board_engines.py|box_install|incident|off|-|-|approval|5
C|install:cron|0 11 * * *|src/prediction_market_bot/run_mlb_paper_trade.py|box_install|incident|running|2026-12-25T11:00Z|-|-|-
C|install:cron|0 14 * * *|scripts/run_nhl_shadow_staked.py --band T1 --run-id T1-$(date|box_install|incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|0 14 * * 1|deploy/check_model_freshness.py|box_install|preparation|running|2026-12-21T14:00Z|-|-|-
C|install:cron|0 17 * * *|deploy/healthcheck.sh|box_install|preparation|running|2026-12-25T17:00Z|-|-|-
C|install:cron|0 18 * * *|src/prediction_market_bot/run_paper_trade.py|box_install|incident|running|2026-12-25T18:00Z|-|-|-
C|install:cron|0 23 * * *|src/prediction_market_bot/run_t4_live.py|box_install|incident|running|2026-12-26T04:59Z|-|-|-
C|install:cron|0 6 * * *|src/prediction_market_bot/run_resolve.py|box_install|incident|running|2026-12-26T06:00Z|-|-|-
C|install:cron|0 9 * * *|scripts/nhl_backfill.py --refresh-schedule --seasons 2026|box_install|preparation|running|2026-12-26T06:17Z|-|-|-
C|install:cron|1,11,21,31,41,51 * * * *|scripts/run_nba_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-26T06:21Z|-|-|-
C|install:cron|1,16,31,46 0-3 * * *|src/prediction_market_bot/run_t3_pretip.py|box_install|incident|running|2026-12-26T03:46Z|-|-|-
C|install:cron|1,16,31,46 20-23 * * *|src/prediction_market_bot/run_t3_pretip.py|box_install|incident|running|2026-12-26T03:46Z|-|-|-
C|install:cron|1-56/5 * * * *|scripts/archive_dense_capture.py --mode prints|box_install|post_incident|off|-|-|approval|33
C|install:cron|10 * * * *|scripts/run_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-26T06:10Z|-|-|-
C|install:cron|10 14 * * 1|scripts/run_mlb_calib_monitor.py|box_install|post_incident|running|2026-12-21T14:10Z|-|-|-
C|install:cron|10 14,17,20,23 * 3-10 *|scripts/mlb_board_daily.py|box_install|post_incident|off|-|-|approval|31
C|install:cron|11 */6 * * *|scripts/run_nba_pregame_shadow.py --bands T1|box_install|incident|running|2026-12-26T06:11Z|-|-|-
C|install:cron|11,31,51 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|11,31,51 17-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|12 * * * *|scripts/run_mlb_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-26T06:12Z|-|-|-
C|install:cron|14 */6 * * *|scripts/run_nfl_qb_challenger_shadow.py --bands T1|box_install|incident|running|2026-12-26T06:14Z|-|-|-
C|install:cron|14,24,44,54 * * * *|scripts/run_nba_player_points_shadow.py --bands T3|box_install|incident|running|2026-12-26T06:24Z|-|-|-
C|install:cron|14,44 0-5,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNBAPTS|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|15 * * * *|scripts/nhl_shadow_settle.py|box_install|post_incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|16 * * * *|scripts/run_nba_pregame_shadow.py --bands T2|box_install|incident|running|2026-12-26T06:16Z|-|-|-
C|install:cron|17 14 * * *|scripts/run_disk_retention.py|box_install|preparation|running|2026-12-25T14:18Z|-|-|-
C|install:cron|17 18 * * *|scripts/combo_rfq_demo.py|box_install|incident|running|2026-12-25T18:21Z|-|-|-
C|install:cron|17 9 * * *|scripts/data_offload.py --scope|box_install|preparation|off|-|-|approval|32
C|install:cron|17,47 0-5,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNHLGOAL|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|18 11 * * 0|scripts/nba_player_box_backfill.py --seasons 2026|box_install|preparation|running|2026-12-20T11:18Z|-|-|-
C|install:cron|18 12-16 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|2,12,22,32,42,52 16-23,0-4 * * *|--no-refresh --no-refresh --raw exp_output/NBA_EVENTS/raw --raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-26T02:32Z|-|-|-
C|install:cron|2,17,32,47 0-3 * * *|src/prediction_market_bot/run_t3_mlb_pretip.py|box_install|incident|running|2026-12-26T03:47Z|-|-|-
C|install:cron|2,17,32,47 20-23 * * *|src/prediction_market_bot/run_t3_mlb_pretip.py|box_install|incident|running|2026-12-26T03:47Z|-|-|-
C|install:cron|2,22,42 * * * *|scripts/passyds_prekickoff_snapshot.py|box_install|incident|running|2026-12-26T06:22Z|-|-|-
C|install:cron|2,22,42 6-16 * * *|scripts/archive_dense_capture.py --mode props|box_install|post_incident|off|-|-|approval|33
C|install:cron|20 14 * * 1|scripts/run_band_monitor.py --portfolio logs/paper_portfolio_mlb_t4.json|box_install|post_incident|running|2026-12-21T14:20Z|-|-|-
C|install:cron|21 12-16 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNHLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|21 4,10,16,22 * * *|scripts/run_nba_player_points_shadow.py --bands T1|box_install|incident|running|2026-12-26T04:21Z|-|-|-
C|install:cron|22,52 * * * *|scripts/nfl_injury_snapshot.py|box_install|post_incident|running|2026-12-26T06:22Z|-|-|-
C|install:cron|23 */2 * * 0,1,4,6|scripts/nfl_combo_shadow.py|box_install|incident|off|-|-|approval|28
C|install:cron|23 10 * * *|scripts/run_nba_pregame_shadow_settle.py|box_install|post_incident|running|2026-12-25T10:24Z|-|-|-
C|install:cron|23,53 0-3,17-23 * * *|scripts/archive_market_prices.py --out exp_output/PRICE_ARCHIVE --series KXNFLPASSYDS|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|25 1 * * *|src/prediction_market_bot/run_pregame.py|box_install|incident|running|2026-12-26T01:26Z|-|-|-
C|install:cron|25 11 * * *|scripts/demo_fill_forward_report.py|box_install|incident|running|2026-12-25T11:41Z|-|-|-
C|install:cron|25 17 * * *|scripts/run_t140_check.py|box_install|preparation|running|2026-12-25T17:25Z|-|-|-
C|install:cron|27 * * * *|scripts/run_nba_player_points_shadow.py --bands T2|box_install|incident|running|2026-12-26T06:27Z|-|-|-
C|install:cron|29 13 * * *|scripts/run_nhl_event_store_refresh.py|box_install|preparation|off|-|-|approval|39
C|install:cron|3,13,23,33,43,53 * * * *|scripts/run_mlb_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-26T06:23Z|-|-|-
C|install:cron|3,13,23,33,43,53 16-23,0-4 * * *|--no-refresh --raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-26T02:33Z|-|-|-
C|install:cron|3,18,33,48 * * * *|scripts/nba_lineup_window_capture.py|box_install|preparation|running|2026-12-26T06:18Z|-|-|-
C|install:cron|3-58/5 * * * *|scripts/archive_dense_capture.py --mode games|box_install|post_incident|off|-|-|approval|33
C|install:cron|3-58/5 * * * *|scripts/ops/vps_deploy.sh|box_install|preparation|not_writing|2026-10-11T16:18Z|-|defect|75
C|install:cron|3-58/5 0-5,17-23 * * *|scripts/run_ride_board.py|box_install|incident|running|2026-12-26T05:58Z|-|-|-
C|install:cron|30 1 * * *|src/prediction_market_bot/run_paper_trade.py|box_install|incident|running|2026-12-26T01:30Z|-|-|-
C|install:cron|30 14 * * *|scripts/run_board_engines.py|box_install|incident|running|2026-12-25T14:33Z|-|-|-
C|install:cron|30 19 * * *|src/prediction_market_bot/run_t2_mlb_sameday.py|box_install|incident|running|2026-12-25T19:30Z|-|-|-
C|install:cron|30 6 * * *|src/prediction_market_bot/run_resolve_mlb.py|box_install|incident|running|2026-12-25T06:30Z|-|-|-
C|install:cron|30 8 * * *|src/prediction_market_bot/run_schedule_validator_mlb.py|box_install|preparation|running|2026-12-25T08:30Z|-|-|-
C|install:cron|30 9 * * *|scripts/run_pregame_shadow_settle.py --refresh|box_install|post_incident|running|2026-12-25T09:30Z|-|-|-
C|install:cron|33 12 * * *|cmd:10bda36275|box_install|preparation|running|2026-12-25T15:46Z|-|-|-
C|install:cron|35 10 * * *|scripts/run_nba_player_points_shadow_settle.py|box_install|post_incident|running|2026-12-25T10:35Z|-|-|-
C|install:cron|37 5,22 * * *|scripts/build_picks_sheet.py|box_install|post_incident|running|2026-12-26T05:37Z|-|-|-
C|install:cron|39 * * * *|scripts/run_nba_engine_props_shadow.py|box_install|incident|running|2026-12-26T05:40Z|-|-|-
C|install:cron|4 10 * * *|scripts/nba_player_box_backfill.py --seasons 2027|box_install|preparation|running|2026-12-25T10:04Z|-|-|-
C|install:cron|4,34 0-1 * * *|scripts/run_nhl_shadow_staked.py --band T2 --run-id T2-$(date|box_install|incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|4,34 15-23 * * *|scripts/run_nhl_shadow_staked.py --band T2 --run-id T2-$(date|box_install|incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|40 12 * * *|scripts/nba_cell_autoflip.py|box_install|incident|running|2026-12-25T12:40Z|-|-|-
C|install:cron|41 * * * *|scripts/nba_combo_shadow.py|box_install|incident|running|2026-12-26T05:43Z|-|-|-
C|install:cron|41 0,17,20 * * 0,1,2,5,6|scripts/nfl_multigame_combo_shadow.py|box_install|incident|off|-|-|switch|11
C|install:cron|41 11 * * *|scripts/run_pregame_shadow_settle.py --sport mlb|box_install|post_incident|running|2026-12-25T11:41Z|-|-|-
C|install:cron|41 21 * * 2,3|scripts/source_capture_nfl.py|box_install|preparation|running|2026-12-23T21:41Z|-|-|-
C|install:cron|42 * * * *|scripts/run_props_arm_orders.py|box_install|incident|running|2026-12-26T05:47Z|-|-|-
C|install:cron|44 9 * * *|scripts/run_pregame_shadow_settle.py --ledger-dir exp_output/PREGAME_SHADOW_NFLQB --prefix NFLQB|box_install|post_incident|running|2026-12-25T09:44Z|-|-|-
C|install:cron|45 18 * * *|src/prediction_market_bot/run_mlb_pregame.py|box_install|incident|running|2026-12-25T22:15Z|-|-|-
C|install:cron|46 15 * * *|cmd:10bda36275|box_install|preparation|running|2026-12-25T15:46Z|-|-|-
C|install:cron|47 9 * * *|scripts/nba_backfill.py --seasons 2026|box_install|preparation|running|2026-12-25T09:47Z|-|-|-
C|install:cron|49 13 * * *|scripts/calibration_engine.py|box_install|post_incident|running|2026-12-25T13:55Z|-|-|-
C|install:cron|5 */6 * * *|scripts/run_pregame_shadow.py --bands T1 --refresh|box_install|incident|running|2026-12-26T06:10Z|-|-|-
C|install:cron|5 7 * * *|scripts/run_board_engines.py|box_install|incident|running|2026-12-25T14:33Z|-|-|-
C|install:cron|5,25,45 0-3 * * 1|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 0-3 * * 2|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 0-3 * * 4|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 0-3 * * 5|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 17-23 * * 0|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 17-23 * * 3|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|5,25,45 17-23 * * 6|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNFLGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|50 15 * * *|scripts/engine_vs_kalshi_nightly.py|box_install|post_incident|off|-|-|approval|2
C|install:cron|51 * * * *|scripts/thin_market_depth_capture.py|box_install|incident|running|2026-12-26T05:56Z|-|-|-
C|install:cron|53 * * * *|scripts/run_props_shape_orders.py --window-min 65|box_install|incident|off|-|-|approval|5
C|install:cron|55 17 * * *|src/prediction_market_bot/run_pregame.py|box_install|incident|running|2026-12-25T17:59Z|-|-|-
C|install:cron|55 21,22,23 * * *|scripts/news_burst_capture.py --interval 20 --minutes 30|box_install|incident|off|-|-|approval|47
C|install:cron|6,16,26,36,46,56 0-2 * * *|scripts/run_nhl_shadow_staked.py --band T3 --run-id T3-$(date|box_install|incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|6,16,26,36,46,56 17-23 * * *|scripts/run_nhl_shadow_staked.py --band T3 --run-id T3-$(date|box_install|incident|running|2026-12-26T06:17Z|-|-|-
C|install:cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1|box_install|incident|running|2026-12-26T06:07Z|-|-|-
C|install:cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1 --refresh|box_install|incident|off|-|-|switch|84
C|install:cron|7,17,27,37,47,57 16-23,0-4 * * *|--raw exp_output/NBA_EVENTS/raw|box_install|preparation|running|2026-12-26T04:52Z|-|-|-
C|install:cron|8,18,28,38,48,58 * * * *|scripts/run_pregame_shadow.py --bands T3|box_install|incident|running|2026-12-26T06:28Z|-|-|-
C|install:cron|8,28,48 0-5 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|8,28,48 17-23 * * *|scripts/archive_market_prices.py --depth-sample-per-family 1 --out exp_output/PRICE_ARCHIVE --series KXNBAGAME|box_install|post_incident|running|2026-12-26T05:51Z|-|-|-
C|install:cron|9,29,49 * * * *|scripts/run_engine_arm_orders.py|box_install|incident|off|-|-|switch|5
C|install:cron|9-59/10 * * * *|scripts/run_board_near_start.py|box_install|incident|off|-|-|approval|1
C|install:cron|manual (default OFF, never scheduled)|scripts/board_draws_produce.py|box_install|preparation|off|-|-|switch|8
C|install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py|box_install|preparation|off|-|-|switch|10
C|install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py --board|box_install|preparation|off|-|-|switch|10
C|install:cron|manual (default OFF, never scheduled)|scripts/run_pot_of_gold.py|box_install|incident|off|-|-|switch|8
C|install:systemd|pmbot-web-dashboard.service|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:systemd|t4-mlb.service|box_install|incident|off|-|-|season|182
C|install:systemd|t4-mlb.timer|box_install|incident|off|-|-|switch|182
C|install:workflow|box_tasks.yml|box_install|preparation|running|2026-12-26T06:28Z|-|-|-
C|install:workflow|deploy.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|docs_guard.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|mlb_features_sync.yml|box_install|preparation|out_of_season|-|-|-|-
C|install:workflow|mlb_games_cache_sync.yml|box_install|preparation|out_of_season|-|-|-|-
C|install:workflow|muse_live_refresh.yml|box_install|preparation|running|2026-12-26T03:28Z|-|-|-
C|install:workflow|nba_ir_relay.yml|box_install|preparation|UNKNOWN|-|-|no_path|-
C|install:workflow|nfl_event_store.yml|box_install|preparation|not_writing|2026-12-02T07:23Z|-|defect|23
C|install:workflow|nhl_goalie_probe.yml|box_install|preparation|off|-|-|switch|81
C|install:workflow|post_game_resolve.yml|box_install|preparation|off|-|-|switch|200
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
C|cell:NBA_GAME_TOTAL/T1|cell_runner|incident|not_writing|2026-12-23T12:11Z|0|defect|-
C|cell:NBA_GAME_TOTAL/T2|cell_runner|incident|not_writing|2026-12-23T23:16Z|0|defect|-
C|cell:NBA_GAME_TOTAL/T3|cell_runner|incident|not_writing|2026-12-24T03:11Z|0|defect|-
C|cell:NBA_MONEYLINE/T1|cell_runner|incident|not_writing|2026-12-23T12:11Z|0|defect|-
C|cell:NBA_MONEYLINE/T2|cell_runner|incident|not_writing|2026-12-23T23:16Z|0|defect|-
C|cell:NBA_MONEYLINE/T3|cell_runner|incident|not_writing|2026-12-24T03:11Z|0|defect|-
C|cell:NBA_PLAYER_ASSISTS/T1|cell_runner|incident|running|2026-12-26T05:39Z|4480|-|-
C|cell:NBA_PLAYER_ASSISTS/T2|cell_runner|incident|running|2026-12-25T22:39Z|718|-|-
C|cell:NBA_PLAYER_ASSISTS/T3|cell_runner|incident|running|2026-12-26T02:39Z|196|-|-
C|cell:NBA_PLAYER_POINTS/T1|cell_runner|incident|running|2026-12-26T05:39Z|5204|-|-
C|cell:NBA_PLAYER_POINTS/T2|cell_runner|incident|running|2026-12-25T22:39Z|964|-|-
C|cell:NBA_PLAYER_POINTS/T3|cell_runner|incident|running|2026-12-26T02:39Z|250|-|-
C|cell:NBA_PLAYER_POINTS/T4|cell_runner|incident|off|-|-|approval|-
C|cell:NBA_PLAYER_PRA/T1|cell_runner|incident|not_writing|2026-12-25T07:07Z|117|defect|-
C|cell:NBA_PLAYER_REBOUNDS/T1|cell_runner|incident|running|2026-12-26T05:39Z|5532|-|-
C|cell:NBA_PLAYER_REBOUNDS/T2|cell_runner|incident|running|2026-12-25T22:39Z|1017|-|-
C|cell:NBA_PLAYER_REBOUNDS/T3|cell_runner|incident|running|2026-12-26T02:39Z|268|-|-
C|cell:NBA_PLAYER_THREES/T1|cell_runner|incident|running|2026-12-26T05:39Z|5716|-|-
C|cell:NBA_PLAYER_THREES/T2|cell_runner|incident|running|2026-12-25T22:39Z|1000|-|-
C|cell:NBA_PLAYER_THREES/T3|cell_runner|incident|running|2026-12-26T02:39Z|259|-|-
C|cell:NBA_SAME_GAME_COMBO/T3|cell_runner|incident|running|2026-12-26T02:41Z|3597|-|-
C|cell:NBA_SPREAD/T1|cell_runner|incident|not_writing|2026-12-23T12:11Z|0|defect|-
C|cell:NBA_SPREAD/T2|cell_runner|incident|not_writing|2026-12-23T23:16Z|0|defect|-
C|cell:NBA_SPREAD/T3|cell_runner|incident|not_writing|2026-12-24T03:11Z|0|defect|-
C|cell:NBA_TEAM_TOTAL/T1|cell_runner|incident|not_writing|2026-12-23T12:11Z|0|defect|-
C|cell:NBA_TEAM_TOTAL/T2|cell_runner|incident|not_writing|2026-12-23T23:16Z|0|defect|-
C|cell:NBA_TEAM_TOTAL/T3|cell_runner|incident|not_writing|2026-12-24T03:11Z|0|defect|-
C|cell:NFL_GAME_TOTAL/T1|cell_runner|incident|running|2026-12-26T06:05Z|893|-|-
C|cell:NFL_GAME_TOTAL/T2|cell_runner|incident|running|2026-12-25T21:10Z|304|-|-
C|cell:NFL_GAME_TOTAL/T3|cell_runner|incident|running|2026-12-26T00:58Z|342|-|-
C|cell:NFL_GAME_TOTAL/T4NFL-ARITH|cell_runner|incident|running|2026-12-26T04:14Z|4597|-|-
C|cell:NFL_GAME_TOTAL/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-26T04:14Z|4597|-|-
C|cell:NFL_GAME_TOTAL/T5|cell_runner|incident|running|2026-12-26T04:14Z|978|-|-
C|cell:NFL_MONEYLINE/T1|cell_runner|incident|running|2026-12-26T06:05Z|94|-|-
C|cell:NFL_MONEYLINE/T2|cell_runner|incident|running|2026-12-25T21:10Z|32|-|-
C|cell:NFL_MONEYLINE/T3|cell_runner|incident|running|2026-12-26T00:58Z|36|-|-
C|cell:NFL_MONEYLINE/T4NFL-ARITH|cell_runner|incident|running|2026-12-26T04:04Z|600|-|-
C|cell:NFL_MONEYLINE/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-26T04:04Z|600|-|-
C|cell:NFL_MONEYLINE/T5|cell_runner|incident|running|2026-12-26T04:04Z|186|-|-
C|cell:NFL_PLAYER_ANYTIME_TD/T1|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_ANYTIME_TD/T2|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_PASS_YDS/T1|cell_runner|incident|running|2026-12-26T01:42Z|222|-|-
C|cell:NFL_PLAYER_RECEPTIONS/T1|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_RECEPTIONS/T2|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_REC_YDS/T1|cell_runner|incident|not_writing|2026-12-24T07:05Z|53|defect|-
C|cell:NFL_PLAYER_REC_YDS/T2|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_RUSH_YDS/T1|cell_runner|incident|not_writing|-|0|defect|-
C|cell:NFL_PLAYER_RUSH_YDS/T2|cell_runner|incident|not_writing|2026-12-25T14:32Z|60|defect|-
C|cell:NFL_SPREAD/T1|cell_runner|incident|running|2026-12-26T06:05Z|1196|-|-
C|cell:NFL_SPREAD/T2|cell_runner|incident|running|2026-12-25T21:10Z|408|-|-
C|cell:NFL_SPREAD/T3|cell_runner|incident|running|2026-12-26T00:58Z|460|-|-
C|cell:NFL_SPREAD/T4NFL-ARITH|cell_runner|incident|running|2026-12-26T04:14Z|6529|-|-
C|cell:NFL_SPREAD/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-26T04:14Z|6529|-|-
C|cell:NFL_SPREAD/T5|cell_runner|incident|running|2026-12-26T04:14Z|1466|-|-
C|cell:NFL_TEAM_TOTAL/T1|cell_runner|incident|running|2026-12-26T06:05Z|1237|-|-
C|cell:NFL_TEAM_TOTAL/T2|cell_runner|incident|running|2026-12-25T21:10Z|415|-|-
C|cell:NFL_TEAM_TOTAL/T3|cell_runner|incident|running|2026-12-26T00:58Z|466|-|-
C|cell:NFL_TEAM_TOTAL/T4NFL-ARITH|cell_runner|incident|running|2026-12-26T04:14Z|5742|-|-
C|cell:NFL_TEAM_TOTAL/T4NFL-FLOW|cell_runner|incident|identity_copy|2026-12-26T04:14Z|5742|-|-
C|cell:NFL_TEAM_TOTAL/T5|cell_runner|incident|running|2026-12-26T04:14Z|1066|-|-
C|cell:NHL_GAME_TOTAL/T1|cell_runner|incident|running|2026-12-25T14:00Z|89|-|-
C|cell:NHL_GAME_TOTAL/T2|cell_runner|incident|running|2026-12-22T22:34Z|0|-|-
C|cell:NHL_GAME_TOTAL/T3|cell_runner|incident|running|2026-12-23T02:16Z|0|-|-
C|cell:NHL_GAME_TOTAL/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T05:20Z|0|-|-
C|cell:NHL_GAME_TOTAL/T5|cell_runner|incident|running|2026-12-23T05:20Z|0|-|-
C|cell:NHL_MONEYLINE/T1|cell_runner|incident|running|2026-12-25T14:00Z|20|-|-
C|cell:NHL_MONEYLINE/T2|cell_runner|incident|running|2026-12-22T22:34Z|0|-|-
C|cell:NHL_MONEYLINE/T3|cell_runner|incident|running|2026-12-23T02:16Z|0|-|-
C|cell:NHL_MONEYLINE/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T05:16Z|0|-|-
C|cell:NHL_MONEYLINE/T5|cell_runner|incident|running|2026-12-23T05:16Z|0|-|-
C|cell:NHL_PUCK_LINE/T1|cell_runner|incident|running|2026-12-25T14:00Z|40|-|-
C|cell:NHL_PUCK_LINE/T2|cell_runner|incident|running|2026-12-22T22:34Z|0|-|-
C|cell:NHL_PUCK_LINE/T3|cell_runner|incident|running|2026-12-23T02:16Z|0|-|-
C|cell:NHL_PUCK_LINE/T4NHL-ARITH|cell_runner|incident|running|2026-12-23T05:20Z|0|-|-
C|cell:NHL_PUCK_LINE/T5|cell_runner|incident|running|2026-12-23T05:20Z|0|-|-
C|cell:NHL_TEAM_TOTAL/T1|cell_runner|incident|running|2026-12-25T14:32Z|220|-|-
C|asset:mlb_engine|engine_model|preparation|out_of_season|2026-10-28T23:43Z|0|-|-
C|asset:nba_engine_filters|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:nba_engine_v1|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:nba_engine_v2|engine_model|preparation|running|2026-12-26T05:39Z|25604|-|-
C|asset:nba_engine_v3|engine_model|preparation|not_writing|2026-12-24T03:14Z|0|defect|2
C|asset:nba_engine_v4|engine_model|preparation|UNKNOWN|-|-|-|-
C|asset:nfl_engine|engine_model|preparation|running|2026-12-26T06:05Z|5883|-|-
C|asset:nhl_engine|engine_model|preparation|running|2026-12-26T02:56Z|315|-|-
C|asset:pam_nba_mass_tier|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nba_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nfl_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nfl_wr_mass_tier|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|asset:pam_nhl_pit_archetypes|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_COMBO_SHADOW|engine_model|incident|running|2026-12-26T02:41Z|6048|-|-
C|switch:PM_NBA_AVAILABILITY|engine_model|preparation|off|-|-|switch|5
C|switch:PM_NBA_NO_REPORT_PRICE|engine_model|preparation|off|-|-|switch|2
C|switch:PM_NBA_PERIODS|engine_model|preparation|off|-|-|switch|10
C|switch:PM_NBA_ROSTER_MOVED|engine_model|preparation|off|-|-|switch|2
C|switch:PM_NBA_SEASON_SHIFTS|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_NBA_SHOT_MATCHUP|engine_model|preparation|off|-|-|switch|2
C|switch:PM_NBA_V4|engine_model|preparation|off|-|-|memory|57
C|switch:PM_NBA_V4_PAM|engine_model|preparation|off|-|-|memory|19
C|switch:PM_NBA_WHO_PLAYS|engine_model|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_NFL_COMBO_SHADOW|engine_model|incident|off|-|-|approval|28
C|switch:PM_NFL_ENGINE_V3|engine_model|preparation|running|2026-12-26T06:07Z|3428|-|-
C|switch:PM_NFL_MULTIGAME_COMBO|engine_model|incident|off|-|-|approval|11
C|switch:PM_NFL_SIM_V4|engine_model|incident|off|-|-|switch|26
C|switch:PM_NHL_INPLAY_FLOW|engine_model|incident|off|-|-|switch|21
C|switch:PM_NHL_SCRATCHES|engine_model|incident|off|-|-|switch|2
C|switch:PM_NHL_SHAPE_V2|engine_model|incident|off|-|-|switch|11
C|switch:PM_NHL_TEAM_FORM|engine_model|incident|off|-|-|switch|2
C|switch:PM_NHL_WHO_PLAYS|engine_model|incident|off|-|-|switch|2
C|switch:PM_POT_OF_GOLD|engine_model|incident|off|-|-|approval|8
C|switch:PM_ARM_COST_TABLE|logging_key|post_incident|off|-|-|switch|5
C|switch:PM_BOARD_CHALLENGER|logging_key|incident|running|2026-12-25T19:29Z|7653|-|-
C|switch:PM_BOARD_FACTS|logging_key|post_incident|off|-|-|switch|10
C|switch:PM_BOARD_GAME_QUOTES|logging_key|incident|off|-|-|switch|5
C|switch:PM_BOARD_PLAYER_RUNGS|logging_key|incident|off|-|-|switch|10
C|switch:PM_BOARD_PROP_SHAPES|logging_key|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_ENGINE_ORDER_FAMILIES|logging_key|incident|off|-|-|switch|5
C|switch:PM_FILTER_LEAVES|logging_key|incident|off|-|-|memory|45
C|switch:PM_LEAF_MAP_NEXT|logging_key|post_incident|off|-|-|switch|22
C|switch:PM_MULTIGAME_COMBO|logging_key|incident|off|-|-|switch|32
C|switch:PM_NBA_PROPS_V2|logging_key|preparation|off|-|-|switch|1
C|switch:PM_NBA_SETTLE_KALSHI_FALLBACK|logging_key|post_incident|off|-|-|look|81
C|switch:PM_NFL_AVAILABILITY|logging_key|incident|off|-|-|switch|8
C|switch:PM_NFL_GAME_RATING|logging_key|incident|off|-|-|switch|1
C|switch:PM_NFL_PLAYER_USAGE|logging_key|incident|off|-|-|switch|2
C|switch:PM_NFL_SEASON_STAKES|logging_key|incident|off|-|-|switch|2
C|switch:PM_NHL_PLAYER_DRAWS|logging_key|incident|off|-|-|switch|11
C|switch:PM_NHL_PLAYER_USAGE|logging_key|incident|off|-|-|switch|1
C|switch:PM_PAM_NFL_LOG|logging_key|preparation|off|-|-|switch|67
C|switch:PM_PAPER_STAKE|logging_key|post_incident|off|-|-|switch|2
C|switch:PM_POG_PAIR_PRICE|logging_key|incident|off|-|-|switch|8
C|switch:PM_PROPS_C1|logging_key|preparation|off|-|-|switch|46
C|switch:PM_PROPS_CONTEXT|logging_key|post_incident|off|-|-|switch|3
C|switch:PM_PROPS_TONIGHT|logging_key|preparation|off|-|-|switch|2
C|switch:PM_SLATE_COVERAGE|logging_key|incident|off|-|-|switch|22
C|switch:PM_SPLIT_NET|logging_key|post_incident|off|-|-|switch|4
C|switch:PM_SPLIT_POOLING|logging_key|post_incident|off|-|-|switch|36
C|asset:muse_mlb_bullpen_availability|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_mlb_closing_lines_probables_timing|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_mlb_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_mlb_defense_park_umpire|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_mlb_pam_24_archetypes|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_mlb_pitch_arsenals_hitter_vs_pitcher|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_arena_geometry|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_closing_lines_the_anchor|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_data_speed_rest_rules_garbage_time|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_defense_tracking_hustle|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nba_injury_report_route|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_lineups_on_off|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_matchups_who_guards_whom|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_pam_v4_template|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_play_types_tracking|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_player_team_advanced_clutch|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nba_referees|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nfl_charting_motion_play_action|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_coordinators_play_callers|muse_intake|preparation|off|-|-|no_reader|17
C|asset:muse_nfl_coverage_pressure_personnel|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_kalshi_venue_data_all_four_sports|muse_intake|preparation|off|-|-|no_reader|17
C|asset:muse_nfl_kickers_extra_points_4th_down_models|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_line_history_injury_report_timing|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_market_flow_forward_lines_splits_polymarket|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_officiating_crews|muse_intake|preparation|off|-|-|no_reader|17
C|asset:muse_nfl_pam_67_position_archetypes|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_participation_schedule_geometry|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_qb_game_script_l3|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_split_pairs_for_the_crosses|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nfl_venue_surface_weather|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nhl_closing_lines_the_anchor|muse_intake|preparation|off|-|-|no_reader|17
C|asset:muse_nhl_compound_splits_the_conceptual_layer|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nhl_goalie_starts_workload|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|asset:muse_nhl_late_game_scoring_overtime|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nhl_officials_coaches|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nhl_pam_18_archetypes|muse_intake|preparation|off|-|-|no_reader|53
C|asset:muse_nhl_xg_lines_edge_sources|muse_intake|preparation|UNKNOWN|-|-|no_path|-
C|switch:ARM_BOOK_CAPS|order_path|incident|not_writing|2026-12-26T00:58Z|2|defect|45
C|switch:ARM_ORDERS|order_path|incident|running|2026-12-26T06:07Z|6032|-|-
C|switch:ARM_PLACEMENT_POLICY|order_path|incident|not_writing|2026-12-26T00:58Z|2|defect|78
C|switch:PM_COMBO_RFQ_DEMO|order_path|incident|running|2026-12-25T18:21Z|74|-|-
C|switch:PM_EARNED_LEAF_TAKER|order_path|incident|not_writing|2026-12-26T00:58Z|2|defect|21
C|switch:PM_EXIT_MODE|order_path|incident|off|-|-|switch|2
C|switch:PM_EXIT_STREAMS|order_path|incident|off|-|-|switch|2
C|switch:PM_MAP_ORDERS_OFF|order_path|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_NFL_PER_LEAF_SCOPE|order_path|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_ORDER_PERMIT|order_path|incident|off|-|-|switch|3
C|switch:PM_PLACEMENT_BRANCH|order_path|incident|off|-|-|switch|26
C|switch:PM_POT_OF_GOLD_ARM|order_path|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_PROPS_SHAPE_FAMILIES|order_path|incident|off|-|-|switch|5
C|switch:PM_SAME_GAME_DRAWS|order_path|post_incident|off|-|-|switch|4
C|switch:PM_SCORER_REST|order_path|incident|off|-|-|switch|3
C|switch:SHADOW_FLAT_STAKE|order_path|incident|not_writing|2026-12-26T00:58Z|2|defect|78
C|asset:factor_seats|tree_split|incident|off|-|-|look|36
C|asset:filter_data|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:filter_splits|tree_split|incident|not_writing|2026-12-24T03:14Z|0|defect|2
C|asset:leaf_map|tree_split|incident|not_writing|2026-12-24T03:14Z|0|defect|2
C|asset:muse_snapshots_nhl_vendored|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:nba_team_zone_table|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:nhl_xg_team_games|tree_split|incident|UNKNOWN|-|-|no_path|-
C|asset:reason_weights|tree_split|incident|UNKNOWN|-|-|no_path|-
C|switch:PM_ARCHIVE_SPLITS|tree_split|incident|off|-|-|memory|45
C|switch:PM_MUSE_SNAPSHOT_FAMILIES|tree_split|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_MUSE_SNAPSHOT_VENDOR|tree_split|preparation|UNKNOWN|-|-|no_path|-
C|switch:PM_NBA_ARCHIVE_ZONES|tree_split|incident|off|-|-|switch|19
C|switch:PM_NFL_COVERAGE_SPLITS|tree_split|incident|off|-|-|switch|22
C|switch:PM_NFL_PAM_WR_SPLITS|tree_split|incident|off|-|-|switch|45
C|switch:PM_NFL_PLAYLEVEL|tree_split|incident|off|-|-|look|32
C|switch:PM_NFL_SPLITS|tree_split|incident|off|-|-|look|32
C|switch:PM_NFL_V3_SPLITS|tree_split|incident|off|-|-|memory|20
C|switch:PM_NHL_ARCHIVE_XG|tree_split|incident|off|-|-|switch|17
C|switch:PM_PAM_SPLITS|tree_split|incident|off|-|-|memory|26
C|switch:PM_REASON_SCORE|tree_split|incident|off|-|-|switch|2
C|stream:props_arm_orders|order_path|incident|running|2026-12-26T02:48Z|55|-|-
C|stream:engine_arm_orders|order_path|incident|UNKNOWN|-|-|-|-
C|stream:props_shape_orders|order_path|incident|UNKNOWN|-|-|-|-
C|producer:board_nfl|engine_model|preparation|running|2026-12-25T14:30Z|4|-|-
C|producer:board_nba|engine_model|preparation|running|2026-12-25T14:30Z|4|-|-
C|producer:board_nhl|engine_model|preparation|running|2026-12-25T14:30Z|4|-|-
C|producer:board_challenger|engine_model|preparation|running|2026-12-25T19:29Z|7653|-|-
C|key:archive_cron_install|install_key|incident|running|2026-12-26T05:51Z|-|-|-
C|key:archive_dense_install|install_key|incident|off|-|-|approval|33
C|key:board_engines_install|install_key|incident|running|2026-12-25T14:33Z|-|-|-
C|key:board_near_start_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:capture_install|install_key|incident|running|2026-12-26T05:56Z|-|-|-
C|key:dashboard_memmax_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:data_offload_install|install_key|incident|off|-|-|approval|32
C|key:disk_retention_install|install_key|incident|running|2026-12-25T14:18Z|-|-|-
C|key:engine_arm_orders_install|install_key|incident|off|-|-|approval|5
C|key:engine_vs_kalshi_nightly_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:evidence_weekly_install|install_key|incident|running|2026-12-22T10:02Z|-|-|-
C|key:install_batch_w99_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:mem_sample_install|install_key|incident|not_writing|2026-12-01T00:45Z|-|defect|25
C|key:mlb_board_install|install_key|incident|off|-|-|approval|31
C|key:nba_combo_shadow_install|install_key|incident|running|2026-12-26T05:43Z|-|-|-
C|key:nba_engine_catchup_install|install_key|incident|running|2026-12-26T04:57Z|-|-|-
C|key:nba_engine_cron_install|install_key|incident|running|2026-12-26T04:57Z|-|-|-
C|key:nba_engine_props_shadow_install|install_key|incident|running|2026-12-26T05:40Z|-|-|-
C|key:nba_engine_v3_cron_install|install_key|incident|running|2026-12-26T04:57Z|-|-|-
C|key:nba_inplay_install|install_key|incident|off|-|-|approval|2
C|key:nba_inplay_lineups_install|install_key|incident|off|-|-|approval|2
C|key:nba_late_reprice_install|install_key|incident|UNKNOWN|-|-|no_path|-
C|key:news_burst_capture_install|install_key|incident|off|-|-|approval|47
C|key:nfl_combo_shadow_install|install_key|incident|off|-|-|approval|28
C|key:nfl_inplay_install|install_key|incident|running|2026-12-26T06:28Z|-|-|-
C|key:nfl_inplay_switch_install|install_key|incident|running|2026-12-26T06:28Z|-|-|-
C|key:nhl_event_store_install|install_key|incident|running|2026-12-25T13:39Z|-|-|-
C|key:nhl_inplay_install|install_key|incident|running|2026-12-26T06:28Z|-|-|-
C|key:picks_sheet_cron_install|install_key|incident|running|2026-12-26T05:37Z|-|-|-
C|key:props_arm_orders_install|install_key|incident|running|2026-12-26T05:47Z|-|-|-
C|key:props_shape_orders_install|install_key|incident|off|-|-|approval|5
C|key:ride_board_install|install_key|incident|running|2026-12-26T05:58Z|-|-|-
C|key:scorer_rest_install|install_key|incident|off|-|-|approval|3
C|key:source_capture_install|install_key|incident|running|2026-12-23T21:41Z|-|-|-
C|key:t3_lock_stagger_install|install_key|incident|UNKNOWN|-|-|no_path|-
peak RSS 171 MB

```
