# Box task `nba_engine_props_shadow_readback` — 20261128T2350Z_nba_engine_props_shadow_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261128T2350Z_nba_engine_props_shadow_readback.toml`
- note: W131.4: PAM5 arm rows + last row; confirm no 2026-27 PAM5 row scored; check pam_pit records.jsonl present on box
- ran: 2026-11-28T23:51:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_engine_props_shadow_install.py readback`

```
CRONTAB BLOCK (1 lines):
# BEGIN W109.3 NBA ENGINE PROPS SHADOW LINE
39 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nba_engine_props_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nba_engine_props_shado
# END W109.3 NBA ENGINE PROPS SHADOW LINE
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl  32406816 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl.lock  0 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl  32052266 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl.lock  0 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl  8341458 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl.lock  0 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl  17350500 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl.lock  0 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl  21270956 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl.lock  0 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl  5686037 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl.lock  0 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl  42208860 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl.lock  0 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl  41308814 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl.lock  0 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl  11369674 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl.lock  0 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl  51362341 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock  0 bytes  mtime 2026-11-28T12:39Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl  42561757 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock  0 bytes  mtime 2026-11-28T20:39Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl  11216011 bytes  mtime 2026-11-28T22:39Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl.lock  0 bytes  mtime 2026-11-28T22:39Z

LOG TAIL (logs/nba_engine_props_shadow.log), error lines in last 500: 1
run_id=20261128T233920Z ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047
written: {}
skipped: {'NBA_PLAYER_POINTS:outside_band_windows': 240, 'NBA_PLAYER_POINTS:raw_filter': 4, 'NBA_PLAYER_REBOUNDS:outside_band_windows': 262, 'NBA_PLAYER_REBOUNDS:raw_filter': 4, 'NBA_PLAYER_ASSISTS:outside_band_windows': 209, 'NBA_PLAYER_ASSISTS:raw_filter': 3, 'NBA_PLAYER_THREES:outside_band_windows': 284, 'NBA_PLAYER_THREES:raw_filter': 5}
C2 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_C2 written: {}
S ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_S written: {}
PAM5 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_PAM5 written: {}

```
