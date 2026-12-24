# Box task `nba_engine_props_shadow_readback` — 20261224T151239Z_nba_engine_props_shadow_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T151239Z_nba_engine_props_shadow_readback.toml`
- note: SW-12: props shadow run log tail
- ran: 2026-12-24T15:13:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_engine_props_shadow_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=531MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W109.3 NBA ENGINE PROPS SHADOW LINE
39 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nba_engine_props_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nba_engine_props_shado
# END W109.3 NBA ENGINE PROPS SHADOW LINE
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl  18786138 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl.lock  0 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl  10658584 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl  3638156 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl  21609872 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl.lock  0 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl  12083468 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl  4266044 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl  23100041 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl.lock  0 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl  13334588 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl  3634793 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl  25272226 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock  0 bytes  mtime 2026-12-24T14:39Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl  13495094 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl  3653869 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  segments/  169 segment files  44372404 bytes (gz; rows are still readable through io_jsonl.iter_ledger_lines)

LOG TAIL (logs/nba_engine_props_shadow.log), error lines in last 500: 0
written: {'NBA_PLAYER_POINTS:T1': 155, 'NBA_PLAYER_REBOUNDS:T1': 169, 'NBA_PLAYER_ASSISTS:T1': 151, 'NBA_PLAYER_THREES:T1': 182}
skipped: {'NBA_PLAYER_POINTS:no_forecast': 6, 'NBA_PLAYER_POINTS:raw_filter': 4, 'NBA_PLAYER_REBOUNDS:no_forecast': 8, 'NBA_PLAYER_REBOUNDS:raw_filter': 4, 'NBA_PLAYER_ASSISTS:raw_filter': 3, 'NBA_PLAYER_ASSISTS:no_book': 1, 'NBA_PLAYER_THREES:no_forecast': 9, 'NBA_PLAYER_THREES:no_book': 1, 'NBA_PLAYER_THREES:raw_filter': 5}
C2 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_C2 written: {'NBA_PLAYER_POINTS:T1': 155, 'NBA_PLAYER_REBOUNDS:T1': 169, 'NBA_PLAYER_ASSISTS:T1': 151, 'NBA_PLAYER_THREES:T1': 182}
S ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_S written: {'NBA_PLAYER_POINTS:T1': 155, 'NBA_PLAYER_REBOUNDS:T1': 169, 'NBA_PLAYER_ASSISTS:T1': 151, 'NBA_PLAYER_THREES:T1': 182}
PAM5 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_PAM5 written: {'NBA_PLAYER_POINTS:T1': 155, 'NBA_PLAYER_REBOUNDS:T1': 169, 'NBA_PLAYER_ASSISTS:T1': 151, 'NBA_PLAYER_THREES:T1': 182}
PAM5 archetype: records_loaded=yes rows_classified=612 rows_unclassified=45 classified_share=0.932 lookups={'classified': 5177, 'unclassified_no_record': 170, 'unclassified_no_name': 578}

```
