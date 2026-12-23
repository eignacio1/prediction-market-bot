# Box task `disk_retention_dryrun` — 20261223T071040Z_disk_retention_dryrun

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T071040Z_disk_retention_dryrun.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:11:13Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_disk_retention.py --dry-run`

```
[mem-wait] waited 0s; MemAvailable=490MB floor=250MB max_wait=40s
# disk_retention dry run (changes nothing)

## would compress (readers verified): 6 files, ~1234.7 MB freed
  730.1 MB -> saves ~  684.6 MB  age  55.2d  logs/audit_mlb_t4.jsonl
  271.1 MB -> saves ~  254.9 MB  age  55.2d  logs/audit_mlb_t4_edge_decisions.jsonl
  245.5 MB -> saves ~  236.0 MB  age  55.2d  logs/t4_mlb_cycle_log.jsonl
   45.9 MB -> saves ~   42.9 MB  age  14.3d  exp_output/PRICE_ARCHIVE/prices_2026-12-08.jsonl
   18.9 MB -> saves ~   16.2 MB  age   3.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-12-19.jsonl
    0.1 MB -> saves ~    0.1 MB  age  14.3d  exp_output/PRICE_ARCHIVE/depth_2026-12-08.jsonl

## held (readers not taught yet): 52 files, ~383.2 MB would free once they are
  341.6 MB -> ~  322.0 MB  kalshi_history_rebuilt   exp_output/KALSHI_HISTORY/rebuilt_2026-10-09/candles/KXNFLGAME.jsonl
   11.8 MB -> ~   11.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_SPREAD_T1.jsonl
    9.9 MB -> ~    9.3 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_GAME_TOTAL_T1.jsonl
    9.0 MB -> ~    8.3 MB  audit_ledgers            logs/audit_t4.jsonl
    4.8 MB -> ~    4.7 MB  audit_ledgers            logs/audit_t1_nfl_game_market.jsonl
    4.4 MB -> ~    4.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_SPREAD_T2.jsonl
    4.3 MB -> ~    3.9 MB  audit_ledgers            logs/audit_mlb_edge_decisions.jsonl
    3.7 MB -> ~    3.5 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_GAME_TOTAL_T2.jsonl
    2.9 MB -> ~    2.8 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_MONEYLINE_T1.jsonl
    1.5 MB -> ~    1.3 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PASSYDS/snap_2026-11-21.jsonl
    1.3 MB -> ~    1.3 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_TEAM_TOTAL_T3.jsonl
    1.1 MB -> ~    1.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_TEAM_TOTAL_T2.jsonl
    1.0 MB -> ~    1.0 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_GAME_TOTAL_T3.jsonl
    0.8 MB -> ~    0.8 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_GAME_TOTAL_T2.jsonl
    0.8 MB -> ~    0.7 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PASSYDS/snap_2026-11-08.jsonl

## would rotate (W144.5, EXP-047 closed prefix into segments; lossless, under the writers' lock): 48 files, ~89.9 MB freed
    2.2 MB -> saves ~    2.1 MB  833 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
    1.6 MB -> saves ~    1.5 MB  600 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    1.6 MB -> saves ~    1.5 MB  615 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
    2.3 MB -> saves ~    2.2 MB  897 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
    1.7 MB -> saves ~    1.6 MB  664 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    1.0 MB -> saves ~    1.0 MB  395 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
    2.6 MB -> saves ~    2.5 MB  1025 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
    1.9 MB -> saves ~    1.8 MB  738 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  777 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
    2.6 MB -> saves ~    2.5 MB  1027 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T1.jsonl
    1.8 MB -> saves ~    1.7 MB  704 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  778 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T3.jsonl
    2.2 MB -> saves ~    2.1 MB  833 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
    1.6 MB -> saves ~    1.5 MB  600 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    1.6 MB -> saves ~    1.5 MB  615 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
    2.3 MB -> saves ~    2.2 MB  897 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
    1.7 MB -> saves ~    1.6 MB  664 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    1.0 MB -> saves ~    1.0 MB  395 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
    2.7 MB -> saves ~    2.5 MB  1025 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
    1.9 MB -> saves ~    1.8 MB  738 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  778 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
    2.6 MB -> saves ~    2.5 MB  1027 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T1.jsonl
    1.8 MB -> saves ~    1.8 MB  704 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  778 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T3.jsonl
    2.2 MB -> saves ~    2.1 MB  833 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
    1.6 MB -> saves ~    1.5 MB  600 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    1.6 MB -> saves ~    1.5 MB  615 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
    2.3 MB -> saves ~    2.2 MB  897 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
    1.7 MB -> saves ~    1.6 MB  664 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    1.0 MB -> saves ~    1.0 MB  395 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
    2.7 MB -> saves ~    2.5 MB  1025 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
    1.9 MB -> saves ~    1.8 MB  738 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  778 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
    2.7 MB -> saves ~    2.6 MB  1027 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T1.jsonl
    1.8 MB -> saves ~    1.8 MB  704 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  777 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T3.jsonl
    2.2 MB -> saves ~    2.1 MB  833 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
    1.6 MB -> saves ~    1.5 MB  600 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    1.6 MB -> saves ~    1.6 MB  624 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
    2.3 MB -> saves ~    2.2 MB  897 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
    1.7 MB -> saves ~    1.6 MB  664 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    1.0 MB -> saves ~    1.0 MB  395 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
    2.6 MB -> saves ~    2.5 MB  1025 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
    1.9 MB -> saves ~    1.8 MB  738 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    2.0 MB -> saves ~    1.9 MB  778 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
    2.6 MB -> saves ~    2.5 MB  1027 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T1.jsonl
    1.8 MB -> saves ~    1.7 MB  704 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    2.0 MB -> saves ~    2.0 MB  783 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T3.jsonl

## journald: 188.8 MB used, cap 200M -> frees ~0.0 MB

TOTAL if applied now: ~1324.6 MB (compress 1234.7 MB + rotate 89.9 MB + journald 0.0 MB); held adds ~383.2 MB

```
