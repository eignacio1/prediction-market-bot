# Box task `espn_block_inventory_read` — 20261204T013421Z_espn_block_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T013421Z_espn_block_inventory_read.toml`
- note: W139.1 GG-2033: ESPN/cdn consumer inventory + C2/S traceback, read-only (rerun after deploy)
- ran: 2026-12-04T01:34:42Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/espn_block_inventory.py --probe`

```
# ESPN / cdn.nba.com consumer inventory @ 2026-12-04T01:34Z  (read-only; box HEAD per deploy_truth_read)

## consumers (file age in hours; the log's last block line and last Traceback)

### props_refresh  [site.api.espn.com scoreboard+summary]
 caller: cron :39 run_nba_engine_props_shadow.py (also :41 nba_combo_shadow, 18:17 combo_rfq_demo via refresh())
 feeds: tip times + box scores for EXP-047 / C1 / C2 / S / PAM5, the combo shadow and combo RFQ; NBA props arm orders
 may go stale: tips: none (a game with no tip is skipped); box: ratings drift per missed game
 writes data/raw/nba_props/tips.json: newest data/raw/nba_props/tips.json age 0.8 h
 writes data/raw/nba_props/box.json: newest data/raw/nba_props/box.json age 0.8 h
 log logs/nba_engine_props_shadow.log: age 0.8 h
   last_block_line: skipped: {'NBA_PLAYER_POINTS:outside_band_windows': 455, 'NBA_PLAYER_POINTS:raw_filter': 11, 'NBA_PLAYER_REBOUNDS:outside_band_windows': 521, 'NBA_PLAYER_REBOUNDS:raw_filter': 11, 'NBA_PLAYER_ASSISTS:outside_band_windows': 403, 'NBA_PLAYER_
   last_traceback:
                  ^^^^^^
       File "/opt/prediction-market-bot/scripts/run_nba_engine_props_shadow.py", line 212, in main
         fca = AR.NBAEnginePropsArchetype(games, pl, load_tips(tips_path), None, C2.parse_attempts(json.loads(store.read_text())),
                                                                                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
       File "/usr/lib/python3.12/json/__init__.py", line 346, in loads
         return _default_decoder.decode(s)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^
       File "/usr/lib/python3.12/json/decoder.py", line 337, in decode
         obj, end = self.raw_decode(s, idx=_w(s, 0).end())
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
       File "/usr/lib/python3.12/json/decoder.py", line 353, in raw_decode
         obj, end = self.scan_once(s, idx)
                    ^^^^^^^^^^^^^^^^^^^^^^
     json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 1806317 (char 1806316)

### combo_shadow  [via refresh()]
 caller: cron :41 nba_combo_shadow.py
 feeds: NBA same-game combo pot-of-gold shadow (B4)
 may go stale: tips only
 writes exp_output/COMBO_SHADOW: newest exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl age 45.8 h
 log logs/nba_combo_shadow.log: age 0.8 h

### combo_rfq  [via refresh()]
 caller: cron 18:17 combo_rfq_demo.py
 feeds: NBA combo RFQ demo execution
 may go stale: tips only
 writes exp_output/COMBO_RFQ_DEMO: newest exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl age 7.1 h
 log logs/combo_rfq_demo.log: age 7.1 h

### lineup_window  [site.api.espn.com scoreboard]
 caller: cron */15 nba_lineup_window_capture.py
 feeds: capture-only injury-status timing beside the KXNBAPTS book; the scoreboard supplies tip times for the window
 may go stale: per slot; a missed window is not recoverable
 log logs/nba_lineup_window_cron.log: age 0.0 h

### player_box  [site.api.espn.com summary]
 caller: cron 10:04 nba_player_box_backfill.py --seasons 2027 (+ Sun 11:18 --seasons 2026)
 feeds: 2026-27 player box scores for the NBA player-points shadow and its settlement
 may go stale: box scores for a settled game: days; settlement waits on them
 writes data/raw/nba/players_2027.json: newest data/raw/nba/players_2027.json age 15.5 h
 log logs/nba_player_points_backfill.log: age 15.5 h

### nba_t1_paper  [site.api.espn.com NBA scoreboard]
 caller: cron 18:00 and 01:30 run_paper_trade.py (legacy NBA T1 paper)
 feeds: legacy NBA T1 paper pipeline: which games are live / scheduled for its paper entries
 may go stale: per run; paper only
 log logs/paper_late_cron.log: age 0.1 h
   last_block_line: Session:  PT-4037A657

### nba_t4_live  [site.api.espn.com NBA scoreboard+summary]
 caller: cron 23:00 run_t4_live.py (legacy NBA T4 live pass)
 feeds: legacy NBA T4 in-game pass: live status and box stats for open T4 paper positions
 may go stale: live: minutes; paper only
 log logs/t4_live_cron.log: age 0.0 h
   last_block_line: 2026-12-04 01:34:03,381 WARNING  ESPN game ID discovery failed: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261204&limit=20

### nfl_injury  [site.api.espn.com NFL scoreboard+injuries]
 caller: cron 22,52 nfl_injury_snapshot.py
 feeds: point-in-time NFL injury snapshots before kickoff (capture-only)
 may go stale: per kickoff window; a missed pre-kickoff snapshot is not recoverable
 writes exp_output/NFL_INJURY: absent
 log logs/nfl_injury_snapshot_cron.log: age 0.2 h
   last_block_line: REFUSED: upstream fetch failed: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard

### nfl_inplay  [site.api.espn.com + sports.core.api.espn.com]
 caller: cron */2 run_nfl_inplay_shadow.py (PAUSED, not installed)
 feeds: NFL in-play shadow pricer (T4NFL-ARITH / T4NFL-FLOW): live plays feed + pre-game pickcenter line
 may go stale: live: seconds; not installed, so nothing runs
 writes data/shadow/nfl_inplay: newest data/shadow/nfl_inplay/pass_log.jsonl age 0.0 h
 log logs/nfl_inplay.log: age 0.0 h
   last_block_line: {"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLIP-20261204T0132-a038", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/

### nfl_results  [site.api.espn.com NFL scoreboard]
 caller: manual apply_resolved_nfl_game_markets.py
 feeds: final scores for open NFL game-market paper positions
 may go stale: per resolution run

### mlb_family  [site.api.espn.com MLB]
 caller: cron 06:30 run_resolve_mlb.py ; run_t4_mlb_live.py ; fetch_hits_unblocked_network.py (manual)
 feeds: MLB resolution and T4 live; MLB is idle until the 2027 season
 may go stale: none until March
 log logs/resolve_mlb_cron.log: age 19.1 h

### cdn_nba  [cdn.nba.com]
 caller: data_offload.py probe (PAUSED), blend_test_read.py
 feeds: reachability probe only (nba_cdn row); no data consumer found by grep
 may go stale: none

## tips and box stores
{
 "tips": {
  "age_h": 0.8,
  "keys": 0,
  "from_static": 0,
  "first": null,
  "last": null
 },
 "box": {
  "age_h": 0.8,
  "games": 311,
  "latest_game_date": "2026-12-01"
 }
}

## props / combo ledgers (newest file age; ts_utc of its last row)
 EXP-047        exp_output/PREGAME_SHADOW_EXP047: NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock age 31.7 h, last row None
 EXP-047-C1     exp_output/PREGAME_SHADOW_EXP047_C1: absent
 EXP-047-C2     exp_output/PREGAME_SHADOW_EXP047_C2: NBAENG_NBA_PLAYER_THREES_T2.jsonl age 32.9 h, last row 2026-12-02T16:39:08.183584+00:00
 EXP-047-S      exp_output/PREGAME_SHADOW_EXP047_S: NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock age 32.9 h, last row None
 EXP-047-PAM5   exp_output/PREGAME_SHADOW_EXP047_PAM5: NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock age 32.9 h, last row None
 combo shadow   exp_output/COMBO_SHADOW: NBA_SAME_GAME_COMBO.jsonl age 45.8 h, last row 2026-12-02T03:41:13.812657+00:00
 combo RFQ      exp_output/COMBO_RFQ_DEMO: COMBO_RFQ_DEMO.jsonl age 7.1 h, last row 2026-12-03T18:29:45.759587+00:00

## vendored schedule
{"present": true, "snapshot_utc": "2026-12-04T00:49:00Z", "games": 1226, "first": "2026-10-20", "last": "2027-04-11", "amendments": 0}

## probes (one GET each, no retry)
 espn_nba_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
 espn_nfl_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
 espn_core_nfl: 200  https://sports.core.api.espn.com/v2/sports/football/leagues/nfl
 cdn_nba_boxscore: 403  https://cdn.nba.com/static/json/liveData/boxscore/boxscore_0022500001.json

```
