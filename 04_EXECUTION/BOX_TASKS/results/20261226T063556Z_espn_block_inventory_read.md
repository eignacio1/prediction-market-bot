# Box task `espn_block_inventory_read` — 20261226T063556Z_espn_block_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T063556Z_espn_block_inventory_read.toml`
- note: review: which cells still depend on ESPN; NBA schedule ran out 12-24
- ran: 2026-12-26T06:36:22Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/espn_block_inventory.py --probe`

```
[mem-wait] waited 0s; MemAvailable=581MB floor=250MB max_wait=40s
# ESPN / cdn.nba.com consumer inventory @ 2026-12-26T06:36Z  (read-only; box HEAD per deploy_truth_read)

## consumers (file age in hours; the log's last block line and last Traceback)

### props_refresh  [site.api.espn.com scoreboard+summary]
 caller: cron :39 run_nba_engine_props_shadow.py (also :41 nba_combo_shadow, 18:17 combo_rfq_demo via refresh())
 feeds: tip times + box scores for EXP-047 / C1 / C2 / S / PAM5, the combo shadow and combo RFQ; NBA props arm orders
 may go stale: tips: none (a game with no tip is skipped); box: ratings drift per missed game
 writes data/raw/nba_props/tips.json: newest data/raw/nba_props/tips.json age 0.9 h
 writes data/raw/nba_props/box.json: newest data/raw/nba_props/box.json age 0.9 h
 log logs/nba_engine_props_shadow.log: age 0.9 h
   last_block_line: PAM5 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_PAM5 written: {'NBA_PLAYER_POINTS:T3': 362, 'NBA_PLAYER_REBOUNDS:T3': 403, 'NBA_PLAYER_ASSISTS:T3': 314, 'NBA_PLAYER_THREES:T3': 407}
   last_refresh_line: refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=24 box_games=456 (box scores STALE: ESPN blocked, no permitted source)
   tracebacks_by_exception: {"ValueError: could not convert string to float: '-'": 2}
   last_traceback:
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
       File "/opt/prediction-market-bot/src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py", line 540, in run_sync
         rep["sync"] = sync_cache(client, now, since, et_to, skip=lambda r: (r["et_date"], r["home"], r["away"]) in have, root=cache_root)
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
       File "/opt/prediction-market-bot/src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py", line 418, in sync_cache
         rec["lines"] = parse_stat_lines(resp)
                        ^^^^^^^^^^^^^^^^^^^^^^
       File "/opt/prediction-market-bot/src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py", line 237, in parse_stat_lines
         "min": _minutes(r.get("min")), "points": float(_need(r, "points", ctx) or 0), "rebounds": float(_need(r, "totReb", ctx) or 0),
                ^^^^^^^^^^^^^^^^^^^^^^
       File "/opt/prediction-market-bot/src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py", line 205, in _minutes
         return float(s)
                ^^^^^^^^
     ValueError: could not convert string to float: '-'

### combo_shadow  [via refresh()]
 caller: cron :41 nba_combo_shadow.py
 feeds: NBA same-game combo pot-of-gold shadow (B4)
 may go stale: tips only
 writes exp_output/COMBO_SHADOW: newest exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl age 3.9 h
 log logs/nba_combo_shadow.log: age 0.9 h
   last_refresh_line: refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=24 box_games=456 (box scores STALE: ESPN blocked, no permitted source)

### combo_rfq  [via refresh()]
 caller: cron 18:17 combo_rfq_demo.py
 feeds: NBA combo RFQ demo execution
 may go stale: tips only
 writes exp_output/COMBO_RFQ_DEMO: newest exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl age 12.3 h
 log logs/combo_rfq_demo.log: age 12.3 h
   last_refresh_line: refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=25 box_games=452 (box scores STALE: ESPN blocked, no permitted source)

### lineup_window  [site.api.espn.com scoreboard]
 caller: cron */15 nba_lineup_window_capture.py
 feeds: capture-only injury-status timing beside the KXNBAPTS book; the scoreboard supplies tip times for the window
 may go stale: per slot; a missed window is not recoverable
 log logs/nba_lineup_window_cron.log: age 0.1 h

### player_box  [site.api.espn.com summary]
 caller: cron 10:04 nba_player_box_backfill.py --seasons 2027 (+ Sun 11:18 --seasons 2026)
 feeds: 2026-27 player box scores for the NBA player-points shadow and its settlement
 may go stale: box scores for a settled game: days; settlement waits on them
 writes data/raw/nba/players_2027.json: newest data/raw/nba/players_2027.json age 44.5 h
 log logs/nba_player_points_backfill.log: age 20.5 h

### nba_t1_paper  [site.api.espn.com NBA scoreboard]
 caller: cron 18:00 and 01:30 run_paper_trade.py (legacy NBA T1 paper)
 feeds: legacy NBA T1 paper pipeline: which games are live / scheduled for its paper entries
 may go stale: per run; paper only
 log logs/paper_late_cron.log: age 5.1 h

### nba_t4_live  [site.api.espn.com NBA scoreboard+summary]
 caller: cron 23:00 run_t4_live.py (legacy NBA T4 live pass)
 feeds: legacy NBA T4 in-game pass: live status and box stats for open T4 paper positions
 may go stale: live: minutes; paper only
 log logs/t4_live_cron.log: age 1.6 h
   last_block_line: 2026-12-26 04:59:53,650 WARNING  ESPN game ID discovery failed: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261226&limit=20

### nfl_injury  [none since W140.1 (was site.api.espn.com NFL scoreboard+injuries); now nflverse injuries + nflverse schedule]
 caller: cron 22,52 nfl_injury_snapshot.py
 feeds: point-in-time NFL injury snapshots before kickoff (capture-only)
 may go stale: per kickoff window; a missed pre-kickoff snapshot is not recoverable
 writes exp_output/NFL/INJURY_SNAPSHOTS: newest exp_output/NFL/INJURY_SNAPSHOTS/checks.jsonl age 0.2 h
 log logs/nfl_injury_snapshot_cron.log: age 0.2 h
   last_block_line: REFUSED: upstream fetch failed: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard

### nfl_inplay  [site.api.espn.com + sports.core.api.espn.com]
 caller: cron */2 run_nfl_inplay_shadow.py (registry live since W140.1; installed 2026-11-26)
 feeds: NFL in-play shadow pricer (T4NFL-ARITH / T4NFL-FLOW): live plays feed + pre-game pickcenter line
 may go stale: live: seconds; with the scoreboard 403 it cannot see which game is live, and since W140.1 logs recency BLIND (with the error) instead of IDLE
 writes data/shadow/nfl_inplay: newest data/shadow/nfl_inplay/pass_log.jsonl age 0.0 h
 log logs/nfl_inplay.log: age 0.0 h
   last_block_line: {"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreb

### nfl_results  [none since W140.1 (was site.api.espn.com NFL scoreboard); now Kalshi settlement via position_sweep]
 caller: manual apply_resolved_nfl_game_markets.py
 feeds: settles open NFL game-market paper positions from Kalshi's own result
 may go stale: none: a settled market is read when asked

### mlb_family  [site.api.espn.com MLB]
 caller: cron 06:30 run_resolve_mlb.py ; run_t4_mlb_live.py ; fetch_hits_unblocked_network.py (manual)
 feeds: MLB resolution and T4 live; MLB is idle until the 2027 season
 may go stale: none until March
 log logs/resolve_mlb_cron.log: age 0.1 h

### cdn_nba  [cdn.nba.com]
 caller: data_offload.py probe (PAUSED), blend_test_read.py
 feeds: reachability probe only (nba_cdn row); no data consumer found by grep
 may go stale: none

## tips and box stores
{
 "tips": {
  "age_h": 0.9,
  "keys": 24,
  "from_static": 24,
  "first": "2026-12-26",
  "last": "2026-12-28"
 },
 "box": {
  "age_h": 0.9,
  "parses": true,
  "games": 456,
  "latest_game_date": "2026-12-25"
 }
}

## props / combo ledgers (newest file age; ts_utc of its last row)
 EXP-047        exp_output/PREGAME_SHADOW_EXP047: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.9 h, last row None
 EXP-047-C1     exp_output/PREGAME_SHADOW_EXP047_C1: absent
 EXP-047-C2     exp_output/PREGAME_SHADOW_EXP047_C2: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.9 h, last row None
 EXP-047-S      exp_output/PREGAME_SHADOW_EXP047_S: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.9 h, last row None
 EXP-047-PAM5   exp_output/PREGAME_SHADOW_EXP047_PAM5: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.9 h, last row None
 combo shadow   exp_output/COMBO_SHADOW: NBA_SAME_GAME_COMBO.jsonl age 3.9 h, last row 2026-12-26T02:41:15.278456+00:00
 combo RFQ      exp_output/COMBO_RFQ_DEMO: COMBO_RFQ_DEMO.jsonl age 12.3 h, last row 2026-12-25T18:21:00.765955+00:00

## vendored schedule
{"present": true, "snapshot_utc": "2026-12-04T00:49:00Z", "games": 1226, "first": "2026-10-20", "last": "2027-04-11", "amendments": 0, "runtime_amendments": 12}

## probes (one GET each, no retry)
 espn_nba_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
 espn_nfl_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
 espn_core_nfl: 200  https://sports.core.api.espn.com/v2/sports/football/leagues/nfl
 cdn_nba_boxscore: 403  https://cdn.nba.com/static/json/liveData/boxscore/boxscore_0022500001.json

```
