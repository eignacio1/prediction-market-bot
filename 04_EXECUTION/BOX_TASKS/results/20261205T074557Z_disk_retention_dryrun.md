# Box task `disk_retention_dryrun` — 20261205T074557Z_disk_retention_dryrun

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T074557Z_disk_retention_dryrun.toml`
- note: SW-10 Wave 144 close
- ran: 2026-12-05T07:48:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_disk_retention.py --dry-run`

```
[mem-wait] waited 0s; MemAvailable=646MB floor=250MB max_wait=40s
# disk_retention dry run (changes nothing)

## would compress (readers verified): 93 files, ~1586.9 MB freed
   94.7 MB -> saves ~   88.8 MB  age  14.3d  exp_output/PRICE_ARCHIVE/prices_2026-11-20.jsonl
   36.6 MB -> saves ~   33.8 MB  age  46.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-19.jsonl
   20.9 MB -> saves ~   18.0 MB  age   4.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-11-30.jsonl
   20.8 MB -> saves ~   18.0 MB  age  11.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-11-23.jsonl
   20.6 MB -> saves ~   17.5 MB  age   7.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-11-27.jsonl
   20.1 MB -> saves ~   17.5 MB  age  39.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-10-26.jsonl
   20.1 MB -> saves ~   17.4 MB  age  18.3d  exp_output/KALSHI_HISTORY/thin_capture/books_2026-11-16.jsonl
   20.0 MB -> saves ~   19.0 MB  age   5.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-30.jsonl
   20.0 MB -> saves ~   19.2 MB  age  11.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-23.jsonl
   20.0 MB -> saves ~   19.0 MB  age  34.7d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-31.jsonl
   20.0 MB -> saves ~   19.2 MB  age  30.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-05.jsonl
   20.0 MB -> saves ~   19.1 MB  age  13.9d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-21.jsonl
   20.0 MB -> saves ~   19.1 MB  age  28.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-07.jsonl
   20.0 MB -> saves ~   19.2 MB  age  25.9d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-09.jsonl
   20.0 MB -> saves ~   19.0 MB  age  37.6d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-28.jsonl
   20.0 MB -> saves ~   19.1 MB  age   4.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-12-01.jsonl
   20.0 MB -> saves ~   19.1 MB  age  24.7d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-10.jsonl
   20.0 MB -> saves ~   18.9 MB  age   7.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-28.jsonl
   20.0 MB -> saves ~   18.9 MB  age  45.1d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-21.jsonl
   20.0 MB -> saves ~   19.2 MB  age  22.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-13.jsonl
   20.0 MB -> saves ~   19.0 MB  age   9.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-25.jsonl
   20.0 MB -> saves ~   19.2 MB  age  23.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-12.jsonl
   20.0 MB -> saves ~   19.1 MB  age  21.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-14.jsonl
   20.0 MB -> saves ~   18.9 MB  age  39.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-27.jsonl
   20.0 MB -> saves ~   19.0 MB  age  18.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-17.jsonl
   20.0 MB -> saves ~   19.2 MB  age  27.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-08.jsonl
   20.0 MB -> saves ~   19.1 MB  age  13.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-22.jsonl
   20.0 MB -> saves ~   19.1 MB  age  31.5d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-03.jsonl
   20.0 MB -> saves ~   19.2 MB  age   7.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-27.jsonl
   20.0 MB -> saves ~   19.1 MB  age   5.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-29.jsonl
   20.0 MB -> saves ~   19.2 MB  age  11.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-24.jsonl
   20.0 MB -> saves ~   18.9 MB  age  15.8d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-19.jsonl
   20.0 MB -> saves ~   19.2 MB  age  30.9d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-04.jsonl
   20.0 MB -> saves ~   18.9 MB  age   8.9d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-26.jsonl
   20.0 MB -> saves ~   19.0 MB  age  36.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-30.jsonl
   20.0 MB -> saves ~   19.2 MB  age  19.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-16.jsonl
   20.0 MB -> saves ~   19.0 MB  age  24.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-11.jsonl
   20.0 MB -> saves ~   19.0 MB  age  37.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-10-29.jsonl
   20.0 MB -> saves ~   19.2 MB  age  29.1d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-06.jsonl
   20.0 MB -> saves ~   19.2 MB  age  34.0d  exp_output/KALSHI_HISTORY/thin_capture/candles_2026-11-01.jsonl

## held (readers not taught yet): 40 files, ~1318.8 MB would free once they are
  730.1 MB -> ~  684.6 MB  audit_ledgers            logs/audit_mlb_t4.jsonl
  341.6 MB -> ~  322.0 MB  kalshi_history_rebuilt   exp_output/KALSHI_HISTORY/rebuilt_2026-10-09/candles/KXNFLGAME.jsonl
  271.1 MB -> ~  254.9 MB  audit_ledgers            logs/audit_mlb_t4_edge_decisions.jsonl
   11.8 MB -> ~   11.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_SPREAD_T1.jsonl
    9.9 MB -> ~    9.3 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_GAME_TOTAL_T1.jsonl
    9.0 MB -> ~    8.3 MB  audit_ledgers            logs/audit_t4.jsonl
    4.8 MB -> ~    4.7 MB  audit_ledgers            logs/audit_t1_nfl_game_market.jsonl
    4.4 MB -> ~    4.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_SPREAD_T2.jsonl
    4.3 MB -> ~    3.9 MB  audit_ledgers            logs/audit_mlb_edge_decisions.jsonl
    3.7 MB -> ~    3.5 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_GAME_TOTAL_T2.jsonl
    2.9 MB -> ~    2.8 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW_PRESEASON/NBA_NBA_MONEYLINE_T1.jsonl
    1.3 MB -> ~    1.3 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_TEAM_TOTAL_T3.jsonl
    1.1 MB -> ~    1.1 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_TEAM_TOTAL_T2.jsonl
    1.0 MB -> ~    1.0 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_GAME_TOTAL_T3.jsonl
    0.8 MB -> ~    0.8 MB  pregame_shadow_ledgers   exp_output/PREGAME_SHADOW/MLB_MLB_GAME_TOTAL_T2.jsonl

## would rotate (W144.5, EXP-047 closed prefix into segments; lossless, under the writers' lock): 48 files, ~751.2 MB freed
   38.5 MB -> saves ~   36.4 MB  20900 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
   38.1 MB -> saves ~   36.0 MB  20220 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    9.6 MB -> saves ~    9.1 MB  5175 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
   26.9 MB -> saves ~   25.6 MB  13633 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
   29.2 MB -> saves ~   27.8 MB  14671 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    7.6 MB -> saves ~    7.2 MB  3805 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
   50.5 MB -> saves ~   47.8 MB  27585 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
   49.2 MB -> saves ~   46.6 MB  26254 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
   13.2 MB -> saves ~   12.4 MB  7079 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
   61.2 MB -> saves ~   58.1 MB  33326 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T1.jsonl
   50.6 MB -> saves ~   48.0 MB  27045 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T2.jsonl
   13.1 MB -> saves ~   12.4 MB  7051 rows  exp_output/PREGAME_SHADOW_EXP047/NBAENG_NBA_PLAYER_THREES_T3.jsonl
   12.2 MB -> saves ~   11.6 MB  6020 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
   15.1 MB -> saves ~   14.4 MB  7437 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    3.4 MB -> saves ~    3.3 MB  1699 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
   17.0 MB -> saves ~   16.2 MB  8550 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
   17.7 MB -> saves ~   16.8 MB  8836 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    4.2 MB -> saves ~    4.0 MB  2119 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
   16.0 MB -> saves ~   15.3 MB  8007 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
   19.2 MB -> saves ~   18.3 MB  9511 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    4.6 MB -> saves ~    4.4 MB  2280 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
   20.2 MB -> saves ~   19.2 MB  9979 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T1.jsonl
   20.1 MB -> saves ~   19.2 MB  9922 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    4.7 MB -> saves ~    4.5 MB  2316 rows  exp_output/PREGAME_SHADOW_EXP047_C2/NBAENG_NBA_PLAYER_THREES_T3.jsonl
    9.7 MB -> saves ~    9.3 MB  4784 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
   12.6 MB -> saves ~   12.0 MB  6178 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    2.9 MB -> saves ~    2.7 MB  1420 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
   12.9 MB -> saves ~   12.3 MB  6491 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
   14.6 MB -> saves ~   13.9 MB  7300 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    3.5 MB -> saves ~    3.4 MB  1770 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
   12.9 MB -> saves ~   12.3 MB  6459 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
   16.1 MB -> saves ~   15.3 MB  7940 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    3.9 MB -> saves ~    3.7 MB  1909 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
   15.2 MB -> saves ~   14.5 MB  7482 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T1.jsonl
   16.6 MB -> saves ~   15.9 MB  8173 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    3.9 MB -> saves ~    3.7 MB  1932 rows  exp_output/PREGAME_SHADOW_EXP047_S/NBAENG_NBA_PLAYER_THREES_T3.jsonl
    9.7 MB -> saves ~    9.3 MB  4798 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T1.jsonl
   12.2 MB -> saves ~   11.6 MB  6001 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl
    2.8 MB -> saves ~    2.7 MB  1404 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_ASSISTS_T3.jsonl
   13.0 MB -> saves ~   12.3 MB  6512 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T1.jsonl
   14.2 MB -> saves ~   13.5 MB  7088 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T2.jsonl
    3.5 MB -> saves ~    3.4 MB  1772 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_POINTS_T3.jsonl
   13.0 MB -> saves ~   12.4 MB  6490 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T1.jsonl
   15.7 MB -> saves ~   14.9 MB  7727 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl
    3.8 MB -> saves ~    3.7 MB  1905 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_REBOUNDS_T3.jsonl
   15.2 MB -> saves ~   14.5 MB  7487 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T1.jsonl
   16.1 MB -> saves ~   15.4 MB  7934 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T2.jsonl
    3.9 MB -> saves ~    3.7 MB  1943 rows  exp_output/PREGAME_SHADOW_EXP047_PAM5/NBAENG_NBA_PLAYER_THREES_T3.jsonl

## journald: 190.9 MB used, cap 200M -> frees ~0.0 MB

TOTAL if applied now: ~2338.1 MB (compress 1586.9 MB + rotate 751.2 MB + journald 0.0 MB); held adds ~1318.8 MB

```
