# Box task `nba_engine_props_shadow_readback` — 20261225T072952Z_nba_engine_props_shadow_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T072952Z_nba_engine_props_shadow_readback.toml`
- note: SW-12: after wave 179 landed, read-only
- ran: 2026-12-25T07:30:35Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_engine_props_shadow_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=457MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W109.3 NBA ENGINE PROPS SHADOW LINE
39 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nba_engine_props_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nba_engine_props_shado
# END W109.3 NBA ENGINE PROPS SHADOW LINE
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl  27356407 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl.lock  0 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl  10658584 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl  3638156 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl  31769870 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl.lock  0 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl  12083468 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl  4266044 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T02:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl  33946818 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl.lock  0 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl  13334588 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl  3634793 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl  36204471 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_THREES_T1.jsonl.lock  0 bytes  mtime 2026-12-25T06:39Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl  13495094 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T2.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl  3653869 bytes  mtime 2026-12-24T14:17Z
  NBAENG_NBA_PLAYER_THREES_T3.jsonl.lock  0 bytes  mtime 2026-12-24T14:17Z
  segments/  169 segment files  44372404 bytes (gz; rows are still readable through io_jsonl.iter_ledger_lines)
PROPS PICK on the last 150 rows of each ledger (GG-2175):
  NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl  last run 20261225T063904Z  {'NO_BET move=up': 84, 'NO_BET move=flat': 25, 'NO_BET move=na': 21, 'NO_BET move=down': 20}
  NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl  last run 20261223T223908Z  {'none': 150}
  NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl  last run 20261224T023904Z  {'none': 150}
  NBAENG_NBA_PLAYER_POINTS_T1.jsonl  last run 20261225T063904Z  {'NO_BET move=na': 7, 'NO_BET move=flat': 35, 'NO_BET move=down': 37, 'NO_BET move=up': 71}
  NBAENG_NBA_PLAYER_POINTS_T2.jsonl  last run 20261223T223908Z  {'none': 150}
  NBAENG_NBA_PLAYER_POINTS_T3.jsonl  last run 20261224T023904Z  {'none': 150}
  NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl  last run 20261225T063904Z  {'NO_BET move=down': 42, 'NO_BET move=flat': 29, 'NO_BET move=up': 79}
  NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl  last run 20261223T223908Z  {'none': 150}
  NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl  last run 20261224T023904Z  {'none': 150}
  NBAENG_NBA_PLAYER_THREES_T1.jsonl  last run 20261225T063904Z  {'NO_BET move=na': 3, 'NO_BET move=down': 47, 'NO_BET move=up': 70, 'NO_BET move=flat': 30}
  NBAENG_NBA_PLAYER_THREES_T2.jsonl  last run 20261223T223908Z  {'none': 150}
  NBAENG_NBA_PLAYER_THREES_T3.jsonl  last run 20261224T023904Z  {'none': 150}

LOG TAIL (logs/nba_engine_props_shadow.log), error lines in last 500: 0
written: {'NBA_PLAYER_POINTS:T1': 187, 'NBA_PLAYER_REBOUNDS:T1': 204, 'NBA_PLAYER_ASSISTS:T1': 140, 'NBA_PLAYER_THREES:T1': 197}
skipped: {'NBA_PLAYER_POINTS:no_forecast': 12, 'NBA_PLAYER_POINTS:outside_band_windows': 53, 'NBA_PLAYER_POINTS:raw_filter': 4, 'NBA_PLAYER_REBOUNDS:no_forecast': 12, 'NBA_PLAYER_REBOUNDS:outside_band_windows': 48, 'NBA_PLAYER_REBOUNDS:raw_filter': 4, 'NBA_PLAYER_ASSISTS:outside_band_windows': 38, 'NBA_PLAYER_ASSISTS:raw_filter': 3, 'NBA_PLAYER_ASSISTS:no_book': 1, 'NBA_PLAYER_THREES:outside_band_windows': 50, 'NBA_PLAYER_THREES:no_forecast': 9, 'NBA_PLAYER_THREES:no_book': 1, 'NBA_PLAYER_THREES:raw_filter': 5}
C2 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_C2 written: {'NBA_PLAYER_POINTS:T1': 187, 'NBA_PLAYER_REBOUNDS:T1': 204, 'NBA_PLAYER_ASSISTS:T1': 140, 'NBA_PLAYER_THREES:T1': 197}
S ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_S written: {'NBA_PLAYER_POINTS:T1': 187, 'NBA_PLAYER_REBOUNDS:T1': 204, 'NBA_PLAYER_ASSISTS:T1': 140, 'NBA_PLAYER_THREES:T1': 197}
PAM5 ledger_dir=/opt/prediction-market-bot/exp_output/PREGAME_SHADOW_EXP047_PAM5 written: {'NBA_PLAYER_POINTS:T1': 187, 'NBA_PLAYER_REBOUNDS:T1': 204, 'NBA_PLAYER_ASSISTS:T1': 140, 'NBA_PLAYER_THREES:T1': 197}
PAM5 archetype: records_loaded=yes rows_classified=656 rows_unclassified=72 classified_share=0.901 lookups={'classified': 6370, 'unclassified_no_name': 681, 'unclassified_no_record': 245}

```
