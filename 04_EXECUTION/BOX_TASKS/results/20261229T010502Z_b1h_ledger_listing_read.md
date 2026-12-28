# Box task `b1h_ledger_listing_read` — 20261229T010502Z_b1h_ledger_listing_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T010502Z_b1h_ledger_listing_read.toml`
- note: GG-2206: rows still arriving after the move
- ran: 2026-12-29T01:05:43Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/b1h_ledger_listing.py`

```
[mem-wait] waited 0s; MemAvailable=566MB floor=250MB max_wait=40s
== data/shadow/nfl_inplay
  13 ledger files
  kalshi_capture.jsonl  729 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:05.729531+00:00
  nfl_moneyline_T4NFL-ARITH.jsonl  4635 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-ARITH, mode=arith, market_type=nfl_moneyline
  nfl_moneyline_T4NFL-FLOW.jsonl  4902 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-FLOW, mode=flow_input_logged, market_type=nfl_moneyline
  nfl_moneyline_T5.jsonl  600 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T5, mode=arith, market_type=nfl_moneyline
  nfl_spread_T4NFL-ARITH.jsonl  54766 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-ARITH, mode=arith, market_type=nfl_spread
  nfl_spread_T4NFL-FLOW.jsonl  57877 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-FLOW, mode=flow_input_logged, market_type=nfl_spread
  nfl_spread_T5.jsonl  5789 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T5, mode=arith, market_type=nfl_spread
  nfl_game_total_T4NFL-ARITH.jsonl  38514 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-ARITH, mode=arith, market_type=nfl_game_total
  nfl_game_total_T4NFL-FLOW.jsonl  40723 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-FLOW, mode=flow_input_logged, market_type=nfl_game_total
  nfl_game_total_T5.jsonl  3881 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T5, mode=arith, market_type=nfl_game_total
  nfl_team_total_T4NFL-ARITH.jsonl  50244 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-ARITH, mode=team_total_ext_unvalidated, market_type=nfl_team_total
  nfl_team_total_T4NFL-FLOW.jsonl  52583 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T4NFL-FLOW, mode=team_total_ext_unvalidated, market_type=nfl_team_total
  nfl_team_total_T5.jsonl  4594 KB  mtime 12-28 04:34Z | last: ts_utc=2026-12-28T04:34:04.775813+00:00, band=T5, mode=team_total_ext_unvalidated, market_type=nfl_team_total
== data/shadow/nhl_inplay
  6 ledger files
  NHL_PUCK_LINE_T5.jsonl  1373 KB  mtime 12-28 21:32Z | last: ts_utc=2026-12-28T21:32:09.644099+00:00, band=T5, market_type=NHL_PUCK_LINE
  NHL_GAME_TOTAL_T5.jsonl  1419 KB  mtime 12-28 21:32Z | last: ts_utc=2026-12-28T21:32:09.644099+00:00, band=T5, market_type=NHL_GAME_TOTAL
  NHL_MONEYLINE_T5.jsonl  740 KB  mtime 12-28 21:34Z | last: ts_utc=2026-12-28T21:34:07.912816+00:00, band=T5, market_type=NHL_MONEYLINE
  NHL_MONEYLINE_T4NHL-ARITH.jsonl  15140 KB  mtime 12-29 01:04Z | last: ts_utc=2026-12-29T01:04:08.898751+00:00, band=T4NHL-ARITH, market_type=NHL_MONEYLINE
  NHL_PUCK_LINE_T4NHL-ARITH.jsonl  45682 KB  mtime 12-29 01:04Z | last: ts_utc=2026-12-29T01:04:08.898751+00:00, band=T4NHL-ARITH, market_type=NHL_PUCK_LINE
  NHL_GAME_TOTAL_T4NHL-ARITH.jsonl  54434 KB  mtime 12-29 01:04Z | last: ts_utc=2026-12-29T01:04:08.898751+00:00, band=T4NHL-ARITH, market_type=NHL_GAME_TOTAL
== data/shadow/nhl
  10 ledger files
  NHL_MONEYLINE_T1.jsonl  3072 KB  mtime 12-28 14:00Z
  NHL_PUCK_LINE_T1.jsonl  6072 KB  mtime 12-28 14:00Z
  NHL_GAME_TOTAL_T1.jsonl  13319 KB  mtime 12-28 14:00Z
  NHL_MONEYLINE_T2.jsonl  15799 KB  mtime 12-28 22:04Z
  NHL_PUCK_LINE_T2.jsonl  30893 KB  mtime 12-28 22:04Z
  NHL_GAME_TOTAL_T2.jsonl  68381 KB  mtime 12-28 22:04Z
  NHL_MONEYLINE_T3.jsonl  8953 KB  mtime 12-28 23:36Z
  NHL_PUCK_LINE_T3.jsonl  17624 KB  mtime 12-28 23:36Z
  NHL_GAME_TOTAL_T3.jsonl  38217 KB  mtime 12-28 23:36Z
  run_log.jsonl  1834 KB  mtime 12-29 01:04Z | last: ts_utc=2026-12-29T01:04:12.093560+00:00
== exp_output/COMBO_SHADOW
  1 ledger files
  NBA_SAME_GAME_COMBO.jsonl  167546 KB  mtime 12-29 00:44Z | last: ts_utc=2026-12-29T00:41:33.344988+00:00, band=None
== exp_output/PREGAME_SHADOW_PASSYDS
  56 ledger files
  snap_2026-10-22.jsonl  52 KB  mtime 10-22 22:22Z | last: ts_utc=2026-10-22T22:22:01Z, slot=pre2h
  snap_2026-10-23.jsonl  26 KB  mtime 10-23 00:02Z | last: ts_utc=2026-10-23T00:02:02Z, slot=pre30
  snap_2026-10-25.jsonl  697 KB  mtime 10-25 22:22Z | last: ts_utc=2026-10-25T22:22:02Z, slot=pre2h
  snap_2026-10-26.jsonl  84 KB  mtime 10-26 22:22Z | last: ts_utc=2026-10-26T22:22:02Z, slot=pre2h
  snap_2026-10-27.jsonl  29 KB  mtime 10-27 00:02Z | last: ts_utc=2026-10-27T00:02:02Z, slot=pre30
  snap_2026-10-29.jsonl  38 KB  mtime 10-29 22:22Z | last: ts_utc=2026-10-29T22:22:02Z, slot=pre2h
  snap_2026-10-30.jsonl  19 KB  mtime 10-30 00:03Z | last: ts_utc=2026-10-30T00:02:05Z, slot=pre30
  snap_2026-11-01.jsonl  439 KB  mtime 11-01 23:22Z | last: ts_utc=2026-11-01T23:22:01Z, slot=pre2h
  snap_2026-11-02.jsonl  51 KB  mtime 11-02 23:02Z | last: ts_utc=2026-11-02T23:02:03Z, slot=pre2h
  snap_2026-11-03.jsonl  27 KB  mtime 11-03 01:05Z | last: ts_utc=2026-11-03T01:02:05Z, slot=pre30
  snap_2026-11-05.jsonl  43 KB  mtime 11-05 23:22Z | last: ts_utc=2026-11-05T23:22:00Z, slot=pre2h
  snap_2026-11-06.jsonl  22 KB  mtime 11-06 01:02Z | last: ts_utc=2026-11-06T01:02:01Z, slot=pre30
  snap_2026-11-08.jsonl  838 KB  mtime 11-08 23:22Z | last: ts_utc=2026-11-08T23:22:02Z, slot=pre2h
  snap_2026-11-09.jsonl  83 KB  mtime 11-09 23:22Z | last: ts_utc=2026-11-09T23:22:00Z, slot=pre2h
  snap_2026-11-10.jsonl  28 KB  mtime 11-10 01:02Z | last: ts_utc=2026-11-10T01:02:02Z, slot=pre30
  snap_2026-11-12.jsonl  56 KB  mtime 11-12 23:22Z | last: ts_utc=2026-11-12T23:22:03Z, slot=pre2h
  snap_2026-11-13.jsonl  28 KB  mtime 11-13 01:02Z | last: ts_utc=2026-11-13T01:02:02Z, slot=pre30
  snap_2026-11-15.jsonl  735 KB  mtime 11-15 23:22Z | last: ts_utc=2026-11-15T23:22:02Z, slot=pre2h
  snap_2026-11-16.jsonl  77 KB  mtime 11-16 23:22Z | last: ts_utc=2026-11-16T23:22:02Z, slot=pre2h
  snap_2026-11-17.jsonl  24 KB  mtime 11-17 01:02Z | last: ts_utc=2026-11-17T01:02:03Z, slot=pre30
  snap_2026-11-19.jsonl  47 KB  mtime 11-19 23:22Z | last: ts_utc=2026-11-19T23:22:03Z, slot=pre2h
  snap_2026-11-20.jsonl  23 KB  mtime 11-20 01:02Z | last: ts_utc=2026-11-20T01:02:03Z, slot=pre30
  snap_2026-11-21.jsonl  1496 KB  mtime 11-21 22:22Z | last: ts_utc=2026-11-21T22:22:03Z, slot=pre24h
  snap_2026-11-22.jsonl  787 KB  mtime 11-22 23:22Z | last: ts_utc=2026-11-22T23:22:03Z, slot=pre2h
  snap_2026-11-23.jsonl  236 KB  mtime 11-23 23:22Z | last: ts_utc=2026-11-23T23:22:03Z, slot=pre2h
  snap_2026-11-24.jsonl  26 KB  mtime 11-24 01:02Z | last: ts_utc=2026-11-24T01:02:03Z, slot=pre30
  snap_2026-11-25.jsonl  464 KB  mtime 11-25 23:02Z | last: ts_utc=2026-11-25T23:02:04Z, slot=pre2h
  snap_2026-11-26.jsonl  442 KB  mtime 11-26 23:22Z | last: ts_utc=2026-11-26T23:22:02Z, slot=pre2h
  snap_2026-11-27.jsonl  68 KB  mtime 11-27 19:42Z | last: ts_utc=2026-11-27T19:42:03Z, slot=pre30
  snap_2026-11-28.jsonl  1104 KB  mtime 11-28 22:22Z | last: ts_utc=2026-11-28T22:22:03Z, slot=pre24h
  snap_2026-11-29.jsonl  587 KB  mtime 11-29 23:22Z | last: ts_utc=2026-11-29T23:22:02Z, slot=pre2h
  snap_2026-11-30.jsonl  219 KB  mtime 11-30 23:22Z | last: ts_utc=2026-11-30T23:22:02Z, slot=pre2h
  snap_2026-12-01.jsonl  25 KB  mtime 12-01 01:02Z | last: ts_utc=2026-12-01T01:02:02Z, slot=pre30
  snap_2026-12-03.jsonl  198 KB  mtime 12-03 23:22Z | last: ts_utc=2026-12-03T23:22:02Z, slot=pre2h
  snap_2026-12-04.jsonl  25 KB  mtime 12-04 01:02Z | last: ts_utc=2026-12-04T01:02:02Z, slot=pre30
  snap_2026-12-05.jsonl  1586 KB  mtime 12-05 22:23Z | last: ts_utc=2026-12-05T22:22:05Z, slot=pre24h
  snap_2026-12-06.jsonl  817 KB  mtime 12-06 23:22Z | last: ts_utc=2026-12-06T23:22:02Z, slot=pre2h
  snap_2026-12-07.jsonl  232 KB  mtime 12-07 23:22Z | last: ts_utc=2026-12-07T23:22:02Z, slot=pre2h
  snap_2026-12-08.jsonl  26 KB  mtime 12-08 01:02Z | last: ts_utc=2026-12-08T01:02:02Z, slot=pre30
  snap_2026-12-10.jsonl  183 KB  mtime 12-10 23:22Z | last: ts_utc=2026-12-10T23:22:02Z, slot=pre2h
  snap_2026-12-11.jsonl  23 KB  mtime 12-11 01:02Z | last: ts_utc=2026-12-11T01:02:02Z, slot=pre30
  snap_2026-12-12.jsonl  1781 KB  mtime 12-12 22:22Z | last: ts_utc=2026-12-12T22:22:02Z, slot=pre24h
  snap_2026-12-13.jsonl  886 KB  mtime 12-13 23:22Z | last: ts_utc=2026-12-13T23:22:02Z, slot=pre2h
  snap_2026-12-14.jsonl  222 KB  mtime 12-14 23:22Z | last: ts_utc=2026-12-14T23:22:03Z, slot=pre2h
  snap_2026-12-15.jsonl  24 KB  mtime 12-15 01:02Z | last: ts_utc=2026-12-15T01:02:03Z, slot=pre30
  snap_2026-12-17.jsonl  205 KB  mtime 12-17 23:22Z | last: ts_utc=2026-12-17T23:22:02Z, slot=pre2h
  snap_2026-12-18.jsonl  180 KB  mtime 12-18 22:42Z | last: ts_utc=2026-12-18T22:42:02Z, slot=pre24h
  snap_2026-12-19.jsonl  1893 KB  mtime 12-19 23:22Z | last: ts_utc=2026-12-19T23:22:02Z, slot=pre2h
  snap_2026-12-20.jsonl  877 KB  mtime 12-20 23:22Z | last: ts_utc=2026-12-20T23:22:04Z, slot=pre2h
  snap_2026-12-21.jsonl  131 KB  mtime 12-21 23:22Z | last: ts_utc=2026-12-21T23:22:03Z, slot=pre2h
  snap_2026-12-22.jsonl  25 KB  mtime 12-22 01:02Z | last: ts_utc=2026-12-22T01:02:06Z, slot=pre30
  snap_2026-12-25.jsonl  375 KB  mtime 12-25 23:22Z | last: ts_utc=2026-12-25T23:22:02Z, slot=pre2h
  snap_2026-12-26.jsonl  1443 KB  mtime 12-26 23:02Z | last: ts_utc=2026-12-26T23:02:02Z, slot=pre2h
  snap_2026-12-27.jsonl  682 KB  mtime 12-27 23:22Z | last: ts_utc=2026-12-27T23:22:02Z, slot=pre2h
  snap_2026-12-28.jsonl  246 KB  mtime 12-28 23:22Z | last: ts_utc=2026-12-28T23:22:02Z, slot=pre2h
  snap_2026-12-29.jsonl  27 KB  mtime 12-29 01:02Z | last: ts_utc=2026-12-29T01:02:04Z, slot=pre30
== exp_output/PREGAME_SHADOW
  41 ledger files
  nba_promotions.jsonl  2 KB  mtime 10-21 12:40Z | last: ts_utc=2026-10-21T12:40:02+00:00, band=T3_PRE_TIP, market_type=nba_team_total
  MLB_MLB_MONEYLINE_T1.jsonl  191 KB  mtime 10-28 06:07Z | last: ts_utc=2026-10-28T06:07:06.940748+00:00, band=T1, market_type=MLB_MONEYLINE
  MLB_MLB_RUN_LINE_T1.jsonl  345 KB  mtime 10-28 06:07Z | last: ts_utc=2026-10-28T06:07:06.940748+00:00, band=T1, market_type=MLB_RUN_LINE
  MLB_MLB_GAME_TOTAL_T1.jsonl  610 KB  mtime 10-28 06:08Z | last: ts_utc=2026-10-28T06:07:06.940748+00:00, band=T1, market_type=MLB_GAME_TOTAL
  MLB_MLB_TEAM_TOTAL_T1.jsonl  807 KB  mtime 10-28 06:09Z | last: ts_utc=2026-10-28T06:07:06.940748+00:00, band=T1, market_type=MLB_TEAM_TOTAL
  MLB_MLB_MONEYLINE_T2.jsonl  160 KB  mtime 10-28 19:13Z | last: ts_utc=2026-10-28T19:12:14.872970+00:00, band=T2, market_type=MLB_MONEYLINE
  MLB_MLB_RUN_LINE_T2.jsonl  484 KB  mtime 10-28 19:15Z | last: ts_utc=2026-10-28T19:12:14.872970+00:00, band=T2, market_type=MLB_RUN_LINE
  MLB_MLB_GAME_TOTAL_T2.jsonl  849 KB  mtime 10-28 19:20Z | last: ts_utc=2026-10-28T19:12:14.872970+00:00, band=T2, market_type=MLB_GAME_TOTAL
  MLB_MLB_TEAM_TOTAL_T2.jsonl  1136 KB  mtime 10-28 19:27Z | last: ts_utc=2026-10-28T19:12:14.872970+00:00, band=T2, market_type=MLB_TEAM_TOTAL
  MLB_MLB_MONEYLINE_T3.jsonl  194 KB  mtime 10-28 23:48Z | last: ts_utc=2026-10-28T23:43:37.065623+00:00, band=T3, market_type=MLB_MONEYLINE
  MLB_MLB_RUN_LINE_T3.jsonl  589 KB  mtime 10-28 23:55Z | last: ts_utc=2026-10-28T23:43:37.065623+00:00, band=T3, market_type=MLB_RUN_LINE
  MLB_MLB_GAME_TOTAL_T3.jsonl  1031 KB  mtime 10-29 00:08Z | last: ts_utc=2026-10-28T23:43:37.065623+00:00, band=T3, market_type=MLB_GAME_TOTAL
  MLB_MLB_TEAM_TOTAL_T3.jsonl  1337 KB  mtime 10-29 00:16Z | last: ts_utc=2026-10-28T23:33:39.056369+00:00, band=T3, market_type=MLB_TEAM_TOTAL
  NBA_NBA_PLAYER_POINTS_T1.jsonl  57809 KB  mtime 12-28 10:21Z
  NFL_NFL_MONEYLINE_T1.jsonl  4608 KB  mtime 12-28 12:05Z | last: ts_utc=2026-12-28T12:05:04.135439+00:00, band=T1, market_type=NFL_MONEYLINE
  NFL_NFL_SPREAD_T1.jsonl  59821 KB  mtime 12-28 12:05Z | last: ts_utc=2026-12-28T12:05:04.135439+00:00, band=T1, market_type=NFL_SPREAD
  NFL_NFL_GAME_TOTAL_T1.jsonl  45395 KB  mtime 12-28 12:05Z | last: ts_utc=2026-12-28T12:05:04.135439+00:00, band=T1, market_type=NFL_GAME_TOTAL
  NFL_NFL_TEAM_TOTAL_T1.jsonl  67857 KB  mtime 12-28 12:05Z
  NFL_NFL_MONEYLINE_T2.jsonl  3173 KB  mtime 12-28 21:10Z | last: ts_utc=2026-12-28T21:10:03.984962+00:00, band=T2, market_type=NFL_MONEYLINE
  NFL_NFL_SPREAD_T2.jsonl  42215 KB  mtime 12-28 21:10Z | last: ts_utc=2026-12-28T21:10:03.984962+00:00, band=T2, market_type=NFL_SPREAD
  NFL_NFL_GAME_TOTAL_T2.jsonl  32064 KB  mtime 12-28 21:10Z | last: ts_utc=2026-12-28T21:10:03.984962+00:00, band=T2, market_type=NFL_GAME_TOTAL
  NFL_NFL_TEAM_TOTAL_T2.jsonl  47879 KB  mtime 12-28 21:10Z
  NBA_NBA_MONEYLINE_T2.jsonl  7715 KB  mtime 12-28 23:16Z
  NBA_NBA_SPREAD_T2.jsonl  130101 KB  mtime 12-28 23:16Z
  NBA_NBA_GAME_TOTAL_T2.jsonl  123055 KB  mtime 12-28 23:16Z
  NBA_NBA_TEAM_TOTAL_T2.jsonl  131844 KB  mtime 12-28 23:16Z
  NBA_NBA_PLAYER_POINTS_T2.jsonl  222930 KB  mtime 12-28 23:27Z
  NBA_NBA_MONEYLINE_T1.jsonl  16531 KB  mtime 12-29 00:11Z
  NBA_NBA_SPREAD_T1.jsonl  113870 KB  mtime 12-29 00:12Z
  NBA_NBA_GAME_TOTAL_T1.jsonl  117608 KB  mtime 12-29 00:12Z
  NBA_NBA_TEAM_TOTAL_T1.jsonl  120077 KB  mtime 12-29 00:12Z
  NBA_NBA_PLAYER_POINTS_T3.jsonl  168230 KB  mtime 12-29 00:45Z
  NFL_NFL_MONEYLINE_T3.jsonl  3155 KB  mtime 12-29 00:58Z | last: ts_utc=2026-12-29T00:58:05.846576+00:00, band=T3, market_type=NFL_MONEYLINE
  NFL_NFL_SPREAD_T3.jsonl  41458 KB  mtime 12-29 00:59Z | last: ts_utc=2026-12-29T00:58:05.846576+00:00, band=T3, market_type=NFL_SPREAD
  NFL_NFL_GAME_TOTAL_T3.jsonl  30977 KB  mtime 12-29 00:59Z
  NFL_NFL_TEAM_TOTAL_T3.jsonl  46276 KB  mtime 12-29 00:59Z
  NBA_NBA_MONEYLINE_T3.jsonl  7251 KB  mtime 12-29 01:01Z
  NBA_NBA_SPREAD_T3.jsonl  124738 KB  mtime 12-29 01:01Z
  NBA_NBA_GAME_TOTAL_T3.jsonl  121091 KB  mtime 12-29 01:01Z
  NBA_NBA_TEAM_TOTAL_T3.jsonl  129864 KB  mtime 12-29 01:02Z
  _MLB_FAILCLOSED.jsonl  1199 KB  mtime 12-29 01:03Z | last: ts=2026-12-29T01:03:07.197655+00:00
== B1H view of the unmapped / special families
  NBA_SAME_GAME_COMBO / T3: files=['NBA_SAME_GAME_COMBO.jsonl'] last_row=2026-12-29 00:41:33.344988+00:00
  NFL_PLAYER_PASS_YDS / T1: files=['snap_2026-12-27.jsonl', 'snap_2026-12-28.jsonl', 'snap_2026-12-29.jsonl'] last_row=2026-12-28 02:02:02+00:00
  NFL_MONEYLINE / T4NFL-ARITH: files=['nfl_moneyline_T4NFL-ARITH.jsonl'] last_row=2026-12-28 04:34:04.775813+00:00
  NFL_MONEYLINE / T5: files=['nfl_moneyline_T5.jsonl'] last_row=2026-12-28 04:34:04.775813+00:00
  MLB_PLAYER_PROP_HITS / T1: files=UNMAPPED last_row=None

```
