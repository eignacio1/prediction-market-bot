# Box task `espn_block_inventory_read` — 20261204T0625Z_espn_block_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0625Z_espn_block_inventory_read.toml`
- note: W140.1 read injury + in-play logs after the :22 cron on new code
- ran: 2026-12-04T06:25:35Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/espn_block_inventory.py --probe`

```
# ESPN / cdn.nba.com consumer inventory @ 2026-12-04T06:25Z  (read-only; box HEAD per deploy_truth_read)

## consumers (file age in hours; the log's last block line and last Traceback)

### props_refresh  [site.api.espn.com scoreboard+summary]
 caller: cron :39 run_nba_engine_props_shadow.py (also :41 nba_combo_shadow, 18:17 combo_rfq_demo via refresh())
 feeds: tip times + box scores for EXP-047 / C1 / C2 / S / PAM5, the combo shadow and combo RFQ; NBA props arm orders
 may go stale: tips: none (a game with no tip is skipped); box: ratings drift per missed game
 writes data/raw/nba_props/tips.json: newest data/raw/nba_props/tips.json age 0.7 h
 writes data/raw/nba_props/box.json: newest data/raw/nba_props/box.json age 0.7 h
 log logs/nba_engine_props_shadow.log: age 0.8 h
   last_block_line: skipped: {'NBA_PLAYER_POINTS:outside_band_windows': 455, 'NBA_PLAYER_POINTS:raw_filter': 11, 'NBA_PLAYER_REBOUNDS:outside_band_windows': 521, 'NBA_PLAYER_REBOUNDS:raw_filter': 11, 'NBA_PLAYER_ASSISTS:outside_band_windows': 403, 'NBA_PLAYER_
   last_refresh_line: refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=11 box_games=311 (box scores STALE: ESPN blocked, no permitted source)
   tracebacks_by_exception: {'json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 1806317 (char 1806316)': 1}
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
 writes exp_output/COMBO_SHADOW: newest exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl age 3.7 h
 log logs/nba_combo_shadow.log: age 0.7 h
   last_refresh_line: refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=11 box_games=311 (box scores STALE: ESPN blocked, no permitted source)

### combo_rfq  [via refresh()]
 caller: cron 18:17 combo_rfq_demo.py
 feeds: NBA combo RFQ demo execution
 may go stale: tips only
 writes exp_output/COMBO_RFQ_DEMO: newest exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl age 11.9 h
 log logs/combo_rfq_demo.log: age 11.9 h

### lineup_window  [site.api.espn.com scoreboard]
 caller: cron */15 nba_lineup_window_capture.py
 feeds: capture-only injury-status timing beside the KXNBAPTS book; the scoreboard supplies tip times for the window
 may go stale: per slot; a missed window is not recoverable
 log logs/nba_lineup_window_cron.log: age 0.1 h

### player_box  [site.api.espn.com summary]
 caller: cron 10:04 nba_player_box_backfill.py --seasons 2027 (+ Sun 11:18 --seasons 2026)
 feeds: 2026-27 player box scores for the NBA player-points shadow and its settlement
 may go stale: box scores for a settled game: days; settlement waits on them
 writes data/raw/nba/players_2027.json: newest data/raw/nba/players_2027.json age 20.4 h
 log logs/nba_player_points_backfill.log: age 20.4 h

### nba_t1_paper  [site.api.espn.com NBA scoreboard]
 caller: cron 18:00 and 01:30 run_paper_trade.py (legacy NBA T1 paper)
 feeds: legacy NBA T1 paper pipeline: which games are live / scheduled for its paper entries
 may go stale: per run; paper only
 log logs/paper_late_cron.log: age 4.9 h

### nba_t4_live  [site.api.espn.com NBA scoreboard+summary]
 caller: cron 23:00 run_t4_live.py (legacy NBA T4 live pass)
 feeds: legacy NBA T4 in-game pass: live status and box stats for open T4 paper positions
 may go stale: live: minutes; paper only
 log logs/t4_live_cron.log: age 1.4 h
   last_block_line: 2026-12-04 04:59:50,059 WARNING  ESPN game ID discovery failed: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261204&limit=20

### nfl_injury  [none since W140.1 (was site.api.espn.com NFL scoreboard+injuries); now nflverse injuries + nflverse schedule]
 caller: cron 22,52 nfl_injury_snapshot.py
 feeds: point-in-time NFL injury snapshots before kickoff (capture-only)
 may go stale: per kickoff window; a missed pre-kickoff snapshot is not recoverable
 writes exp_output/NFL/INJURY_SNAPSHOTS: newest exp_output/NFL/INJURY_SNAPSHOTS/checks.jsonl age 0.1 h
 log logs/nfl_injury_snapshot_cron.log: age 0.1 h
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
 log logs/resolve_mlb_cron.log: age 23.9 h

### cdn_nba  [cdn.nba.com]
 caller: data_offload.py probe (PAUSED), blend_test_read.py
 feeds: reachability probe only (nba_cdn row); no data consumer found by grep
 may go stale: none

## tips and box stores
{
 "tips": {
  "age_h": 0.7,
  "keys": 11,
  "from_static": 11,
  "first": "2026-12-04",
  "last": "2026-12-06"
 },
 "box": {
  "age_h": 0.7,
  "parses": true,
  "games": 311,
  "latest_game_date": "2026-12-01"
 }
}

## props / combo ledgers (newest file age; ts_utc of its last row)
 EXP-047        exp_output/PREGAME_SHADOW_EXP047: NBAENG_NBA_PLAYER_THREES_T1.jsonl age 0.8 h, last row 2026-12-04T05:39:06.305018+00:00
 EXP-047-C1     exp_output/PREGAME_SHADOW_EXP047_C1: absent
 EXP-047-C2     exp_output/PREGAME_SHADOW_EXP047_C2: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.8 h, last row None
 EXP-047-S      exp_output/PREGAME_SHADOW_EXP047_S: NBAENG_NBA_PLAYER_THREES_T1.jsonl age 0.8 h, last row 2026-12-04T05:39:06.305018+00:00
 EXP-047-PAM5   exp_output/PREGAME_SHADOW_EXP047_PAM5: NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock age 0.8 h, last row None
 combo shadow   exp_output/COMBO_SHADOW: NBA_SAME_GAME_COMBO.jsonl age 3.7 h, last row 2026-12-04T02:41:28.059716+00:00
 combo RFQ      exp_output/COMBO_RFQ_DEMO: COMBO_RFQ_DEMO.jsonl age 11.9 h, last row 2026-12-03T18:29:45.759587+00:00

## vendored schedule
{"present": true, "snapshot_utc": "2026-12-04T00:49:00Z", "games": 1226, "first": "2026-10-20", "last": "2027-04-11", "amendments": 0, "runtime_amendments": 0}

## probes (one GET each, no retry)
 espn_nba_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
 espn_nfl_scoreboard: 403  https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
 espn_core_nfl: 200  https://sports.core.api.espn.com/v2/sports/football/leagues/nfl
 cdn_nba_boxscore: 403  https://cdn.nba.com/static/json/liveData/boxscore/boxscore_0022500001.json

```
