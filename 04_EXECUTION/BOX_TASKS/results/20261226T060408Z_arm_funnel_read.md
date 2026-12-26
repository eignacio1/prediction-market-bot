# Box task `arm_funnel_read` — 20261226T060408Z_arm_funnel_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T060408Z_arm_funnel_read.toml`
- note: why football placed 0 demo arm orders on 12-25
- ran: 2026-12-26T06:18:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/arm_funnel_read.py`

```
[mem-wait] waited 0s; MemAvailable=618MB floor=250MB max_wait=40s
arm funnel 2026-12-26T06:04:33Z  epoch 2026-11-06T01:03:42Z
CAPS PROFILE: deployed env ARM_BOOK_CAPS=raised; profile written on rows: {'none': 372720, 'raised': 41818, 'base': 393}  (base 5/50/25, raised 25/2500/1500 per event/day/arm, demo USD)
log rows read 414931 (non-arm events skipped 0); archive days read 51; undated archive rows {}

SLATE (S0, games with a date on/after the epoch; archive series only)
  NBA/moneyline            343 games
  NBA/other                307 games
  NBA/prop                 307 games
  NBA/spread               343 games
  NBA/team_total           343 games
  NBA/total                343 games
  NFL/moneyline            108 games
  NFL/other                 94 games
  NFL/prop                  94 games
  NFL/spread               108 games
  NFL/team_total           108 games
  NFL/total                108 games
  NHL/moneyline            350 games
  NHL/prop                 315 games
  NHL/spread               350 games
  NHL/team_total           350 games
  NHL/total                350 games

FUNNEL per sport/family/arm  (rows / games):  seen -> routed -> sent -> filled -> settled
  games columns are distinct games; rows are shadow rows the router saw
  NBA/prop/NO_BET            rows  96725 g 278 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/NO_BET      rows  59083 g 278 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/NO_BET          rows  45252 g 277 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/NO_BET           rows  35496 g 277 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/NO_BET          rows  18879 g 102 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/NO_BET      rows  17537 g 102 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/RIDE        rows  15284 g 103 | routed  15284 g 103 | sent     6 g   2 (refused 0, would 1) | filled    5 g   1 | settled    5 g   1
  NFL/total/NO_BET           rows  15126 g 103 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/RIDE            rows  13452 g 103 | routed  13452 g 103 | sent    58 g  20 (refused 0, would 0) | filled    6 g   2 | settled    6 g   2
  NHL/total/RIDE             rows   9991 g 224 | routed   9991 g 224 | sent  1436 g 205 (refused 4, would 0) | filled    6 g   4 | settled    6 g   4
  NBA/total/MODEL_FADE       rows   8006 g 203 | routed   8006 g 203 | sent  3140 g 194 (refused 59, would 0) | filled   37 g  16 | settled   37 g  16
  NHL/spread/NO_BET          rows   7374 g 277 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/NO_BET           rows   7127 g 275 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/moneyline/NO_BET       rows   5920 g 278 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/RIDE            rows   5319 g  45 | routed   5319 g  45 | sent  1055 g  43 (refused 54, would 95) | filled   34 g   6 | settled   34 g   6
  NFL/total/RIDE             rows   4307 g 103 | routed   4307 g 103 | sent    16 g   5 (refused 0, would 0) | filled    2 g   1 | settled    2 g   1
  NBA/total/ERROR            rows   4218 g  42 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/FADE            rows   3960 g 124 | routed   3960 g 124 | sent  1565 g 114 (refused 21, would 0) | filled   85 g  38 | settled   85 g  38
  NFL/total/FADE             rows   3316 g 103 | routed   3316 g 103 | sent    10 g   5 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NBA/team_total/MOMENTUM    rows   3310 g 200 | routed   3310 g 200 | sent  1003 g 137 (refused 15, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/total/UNROUTED         rows   3280 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/MOMENTUM        rows   2769 g 156 | routed   2769 g 156 | sent  1450 g 136 (refused 2, would 0) | filled  165 g  35 | settled  165 g  35
  NFL/moneyline/NO_BET       rows   2592 g 103 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/RIDE        rows   2579 g 174 | routed   2579 g 174 | sent   818 g 117 (refused 12, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/total/MOMENTUM         rows   2484 g 115 | routed   2484 g 115 | sent   866 g  99 (refused 4, would 0) | filled   76 g  23 | settled   76 g  23
  NHL/moneyline/NO_BET       rows   2047 g 277 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/MODEL_FADE      rows   2010 g 108 | routed   2010 g 108 | sent   814 g  83 (refused 45, would 0) | filled   32 g  13 | settled   32 g  13
  NBA/total/RIDE             rows   1696 g  96 | routed   1696 g  96 | sent   403 g  76 (refused 2, would 0) | filled   16 g   8 | settled   16 g   8
  NHL/moneyline/RIDE         rows   1671 g 221 | routed   1671 g 221 | sent   355 g 190 (refused 2, would 0) | filled   16 g  15 | settled   16 g  15
  NHL/spread/UNROUTED        rows   1527 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/FADE        rows   1504 g 160 | routed   1504 g 160 | sent   697 g  98 (refused 8, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/MODEL_FADE       rows   1492 g  76 | routed   1492 g  76 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/ERROR           rows   1341 g  35 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/FADE             rows   1117 g 151 | routed   1117 g 151 | sent   216 g 124 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NBA/total/FADE             rows   1088 g  94 | routed   1088 g  94 | sent   452 g  65 (refused 6, would 0) | filled   20 g  11 | settled   20 g  11
  NFL/spread/FADE            rows    833 g  48 | routed    833 g  48 | sent     5 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/moneyline/UNROUTED     rows    766 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/moneyline/MODEL_FADE   rows    727 g 172 | routed    727 g 172 | sent   163 g  97 (refused 3, would 0) | filled    5 g   5 | settled    5 g   5
  NBA/team_total/MODEL_FADE  rows    617 g  92 | routed    617 g  92 | sent   120 g  36 (refused 1, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/spread/FADE            rows    482 g  73 | routed    482 g  73 | sent    85 g  68 (refused 1, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/team_total/ERROR       rows    478 g  36 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/MOMENTUM        rows    369 g 147 | routed    369 g 147 | sent   219 g 114 (refused 2, would 0) | filled    6 g   5 | settled    6 g   5
  NHL/spread/MODEL_FADE      rows    366 g 104 | routed    366 g 104 | sent   134 g  91 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/total/MODEL_FADE       rows    289 g 130 | routed    289 g 130 | sent   196 g 100 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/MOMENTUM         rows    272 g  76 | routed    272 g  76 | sent     1 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/total/MOMENTUM         rows    205 g 101 | routed    205 g 101 | sent    67 g  52 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/team_total/MOMENTUM    rows    139 g  22 | routed    139 g  22 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/total/ERROR            rows    110 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/ERROR       rows     85 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/FADE        rows     85 g  21 | routed     85 g  21 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/RIDE            rows     71 g  46 | routed     71 g  46 | sent    35 g  29 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/moneyline/ERROR        rows     53 g  11 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/MODEL_FADE      rows     31 g  14 | routed     31 g  14 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/ERROR           rows     26 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/MODEL_FADE  rows     19 g   6 | routed     19 g   6 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/ERROR            rows     18 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/ERROR           rows     11 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/RIDE [earned_leaf_taker] (own row, not in the cell above) placed 33 | filled 33 g15 | settled 33 g15

SKIP REASONS by class (rows, games): a design, b cap/filter on the demo path, c bug, d market, ? decide from numbers, x unknown
  class ?: 33 rows
          33 rows   22 games  side_unavailable_or_disagrees
  class a: 345129 rows
      309486 rows 2624 games  no_bet
       35188 rows  565 games  hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)
         455 rows  109 games  mid_gap_above_threshold
  class b: 34671 rows
       12417 rows  711 games  size_zero:cap binds, stake 0: event
       12333 rows 1261 games  size_zero:cap binds, stake 0: same_game_cluster
        9486 rows  367 games  size_zero:cap binds, stake 0: day
         283 rows   74 games  size_zero:cap binds, stake 0: event,same_game_cluster
         152 rows   14 games  size_zero:cap binds, stake 0: arm_budget
  class c: 11913 rows
       11913 rows  302 games  unrouted
  class d: 3101 rows
        2698 rows  338 games  demo_book_empty
         326 rows   23 games  not_listed_on_demo
          77 rows   11 games  one_sided_or_crossed_book
  class x: 4362 rows
        3672 rows   59 games  hypothesis closed (LEAF-MAP-FWD, parked for R&D)
         690 rows   24 games  daily_breaker

GAMES, each counted once by the furthest it got in any arm (S0 slate -> seen -> sent; the rest say where it stopped)
  NBA/moneyline    slate  343 | seen  278 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  278
  NBA/prop         slate  307 | seen  278 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  278
  NBA/spread       slate  343 | seen  278 | sent  217 (filled 71, settled 71) | routed-not-sent   16 | unrouted-only    5 | no_bet-only   40
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=14; mid_gap_above_threshold=1; one_sided_or_crossed_book=1
  NBA/team_total   slate  343 | seen  278 | sent  142 (filled 0, settled 0) | routed-not-sent   63 | unrouted-only    0 | no_bet-only   73
      routed-not-sent, dominant skip: demo_book_empty=36; size_zero:cap binds, stake 0: day=23; mid_gap_above_threshold=4
  NBA/total        slate  343 | seen  278 | sent  220 (filled 47, settled 47) | routed-not-sent   18 | unrouted-only   18 | no_bet-only   22
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=13; not_listed_on_demo=4; one_sided_or_crossed_book=1
  NFL/moneyline    slate  108 | seen  103 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  103
  NFL/spread       slate  108 | seen  103 | sent   21 (filled 3, settled 3) | routed-not-sent   82 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=74; size_zero:cap binds, stake 0: day=8
  NFL/team_total   slate  108 | seen  103 | sent    2 (filled 1, settled 1) | routed-not-sent  101 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=89; size_zero:cap binds, stake 0: day=11; daily_breaker=1
  NFL/total        slate  108 | seen  103 | sent    6 (filled 2, settled 2) | routed-not-sent   97 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=89; size_zero:cap binds, stake 0: day=8
  NHL/moneyline    slate  350 | seen  310 | sent  214 (filled 20, settled 20) | routed-not-sent   22 | unrouted-only   33 | no_bet-only   41
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=11; demo_book_empty=11
  NHL/spread       slate  350 | seen  310 | sent  174 (filled 5, settled 5) | routed-not-sent   33 | unrouted-only   34 | no_bet-only   69
      routed-not-sent, dominant skip: demo_book_empty=24; size_zero:cap binds, stake 0: day=8; mid_gap_above_threshold=1
  NHL/total        slate  350 | seen  310 | sent  220 (filled 5, settled 5) | routed-not-sent   18 | unrouted-only   33 | no_bet-only   39
      routed-not-sent, dominant skip: demo_book_empty=11; size_zero:cap binds, stake 0: day=7

WHEN (rows by 7-day block of the row's own time; w0 = epoch week) and UNDER WHICH CAPS PROFILE
  no_bet                                               w0:2935 w1:55732 w2:46253 w3:56177 w4:38293 w5:47952 w6:59088 w7:3056
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f w1:248 w2:7398 w3:5918 w4:6538 w5:6483 w6:6487 w7:2116
  size_zero:cap binds, stake 0: event                  w1:1771 w2:818 w3:3366 w4:2355 w5:2520 w6:1587
  size_zero:cap binds, stake 0: same_game_cluster      w1:657 w2:485 w3:3097 w4:3862 w5:3117 w6:1115
  unrouted                                             w0:1820 w1:10093
  size_zero:cap binds, stake 0: day                    w1:9486
  hypothesis closed (LEAF-MAP-FWD, parked for R&D)     w6:3616 w7:56
  demo_book_empty                                      w5:282 w6:2416
  daily_breaker                                        w0:690
  mid_gap_above_threshold                              w1:41 w2:161 w3:74 w4:2 w5:75 w6:102
  not_listed_on_demo                                   w2:46 w3:202 w5:64 w6:14
  size_zero:cap binds, stake 0: event,same_game_cluste w1:27 w2:1 w3:61 w4:52 w5:46 w6:96
  size_zero:cap binds, stake 0: arm_budget             w1:152
  one_sided_or_crossed_book                            w2:74 w3:3
  -- by caps profile on the row (none = row never reached sizing, or pre-W116.2 rows that did not log it)
  no_bet                                               none:309486
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f none:35188
  size_zero:cap binds, stake 0: event                  none:1581 raised:10836
  size_zero:cap binds, stake 0: same_game_cluster      none:4 raised:12329
  unrouted                                             none:11913
  size_zero:cap binds, stake 0: day                    base:393 none:9093
  hypothesis closed (LEAF-MAP-FWD, parked for R&D)     none:3672
  demo_book_empty                                      raised:2698
  daily_breaker                                        none:690
  mid_gap_above_threshold                              raised:455
  not_listed_on_demo                                   none:326
  size_zero:cap binds, stake 0: event,same_game_cluste raised:283
  size_zero:cap binds, stake 0: arm_budget             none:152
  one_sided_or_crossed_book                            raised:77

SENT GAMES PER WEEK (games with >= 1 order sent, 7-day blocks since the epoch; week index 0 = epoch week)
  NFL/team_total/RIDE        w1:2
  NFL/spread/RIDE            w1:5 w5:7 w6:7 w7:1
  NHL/total/RIDE             w1:19 w2:24 w3:38 w4:50 w5:45 w6:29
  NBA/total/MODEL_FADE       w1:14 w2:33 w3:40 w4:23 w5:37 w6:47
  NBA/spread/RIDE            w0:3 w1:5 w2:6 w3:13 w4:5 w5:5 w6:6
  NFL/total/RIDE             w1:5
  NBA/spread/FADE            w0:1 w1:22 w2:11 w3:26 w4:13 w5:21 w6:20
  NFL/total/FADE             w0:1 w1:4
  NBA/team_total/MOMENTUM    w0:3 w1:26 w2:15 w3:40 w4:25 w5:28
  NBA/spread/MOMENTUM        w0:1 w1:20 w2:16 w3:29 w4:17 w5:23 w6:30
  NBA/team_total/RIDE        w0:3 w1:16 w2:13 w3:38 w4:24 w5:21 w6:2
  NBA/total/MOMENTUM         w1:15 w2:13 w3:23 w4:12 w5:17 w6:19
  NBA/spread/MODEL_FADE      w1:10 w2:12 w3:17 w4:12 w5:22 w6:10
  NBA/total/RIDE             w1:11 w2:8 w3:18 w4:9 w5:13 w6:17
  NHL/moneyline/RIDE         w1:15 w2:31 w3:37 w4:45 w5:43 w6:19
  NBA/team_total/FADE        w0:2 w1:8 w2:10 w3:39 w4:19 w5:20
  NHL/total/FADE             w1:12 w2:8 w3:24 w4:36 w5:31 w6:13
  NBA/total/FADE             w1:11 w2:8 w3:17 w4:5 w5:8 w6:16
  NFL/spread/FADE            w0:1
  NHL/moneyline/MODEL_FADE   w1:6 w2:12 w3:25 w4:22 w5:18 w6:14
  NBA/team_total/MODEL_FADE  w2:4 w3:16 w4:7 w5:9
  NHL/spread/FADE            w1:8 w2:5 w3:16 w4:22 w5:13 w6:4
  NHL/spread/MOMENTUM        w1:11 w2:10 w3:21 w4:29 w5:34 w6:9
  NHL/spread/MODEL_FADE      w1:13 w2:15 w3:16 w4:24 w5:21 w6:2
  NHL/total/MODEL_FADE       w1:8 w2:19 w3:19 w4:30 w5:23 w6:1
  NFL/total/MOMENTUM         w0:1
  NHL/total/MOMENTUM         w1:4 w2:2 w3:10 w4:17 w5:15 w6:4
  NHL/spread/RIDE            w1:4 w2:2 w3:6 w4:5 w5:12

fills: ok

```
