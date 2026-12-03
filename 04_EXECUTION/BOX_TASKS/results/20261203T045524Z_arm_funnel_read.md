# Box task `arm_funnel_read` — 20261203T045524Z_arm_funnel_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T045524Z_arm_funnel_read.toml`
- note: W138.1 v2: game partition, loss by week and caps profile
- ran: 2026-12-03T05:04:22Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/arm_funnel_read.py`

```
arm funnel 2026-12-03T04:55:42Z  epoch 2026-11-06T01:03:42Z
CAPS PROFILE: deployed env ARM_BOOK_CAPS=raised; profile written on rows: {'none': 194954, 'raised': 14731, 'base': 393}  (base 5/50/25, raised 25/2500/1500 per event/day/arm, demo USD)
log rows read 210078 (non-arm events skipped 0); archive days read 28; undated archive rows {}

SLATE (S0, games with a date on/after the epoch; archive series only)
  NBA/moneyline            202 games
  NBA/other                168 games
  NBA/prop                 168 games
  NBA/spread               202 games
  NBA/team_total           202 games
  NBA/total                202 games
  NFL/moneyline             58 games
  NFL/other                 44 games
  NFL/prop                  44 games
  NFL/spread                58 games
  NFL/team_total            58 games
  NFL/total                 58 games
  NHL/moneyline            198 games
  NHL/prop                 162 games
  NHL/spread               198 games
  NHL/team_total           198 games
  NHL/total                198 games

FUNNEL per sport/family/arm  (rows / games):  seen -> routed -> sent -> filled -> settled
  games columns are distinct games; rows are shadow rows the router saw
  NBA/prop/NO_BET            rows  54284 g 152 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/NO_BET      rows  29407 g 153 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/NO_BET          rows  22299 g 153 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/NO_BET           rows  17068 g 153 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/NO_BET          rows   8764 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/NO_BET      rows   8110 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/total/NO_BET           rows   6849 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/RIDE        rows   6646 g  44 | routed   6646 g  44 | sent     6 g   2 (refused 0, would 1) | filled    5 g   1 | settled    5 g   1
  NFL/spread/RIDE            rows   5859 g  44 | routed   5859 g  44 | sent    25 g   5 (refused 0, would 0) | filled    6 g   2 | settled    6 g   2
  NBA/total/ERROR            rows   4218 g  42 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/RIDE            rows   3544 g  29 | routed   3544 g  29 | sent   655 g  27 (refused 2, would 95) | filled   34 g   6 | settled   34 g   6
  NBA/moneyline/NO_BET       rows   3282 g 156 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/UNROUTED         rows   3280 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/MODEL_FADE       rows   3112 g  93 | routed   3112 g  93 | sent  1319 g  84 (refused 24, would 0) | filled   28 g  10 | settled   28 g  10
  NHL/total/RIDE             rows   2822 g  81 | routed   2822 g  81 | sent   534 g  73 (refused 0, would 0) | filled    2 g   1 | settled    2 g   1
  NHL/total/NO_BET           rows   2700 g 121 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/NO_BET          rows   2553 g 126 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/FADE            rows   2434 g  68 | routed   2434 g  68 | sent   784 g  58 (refused 16, would 0) | filled   66 g  28 | settled   66 g  28
  NFL/total/RIDE             rows   1964 g  44 | routed   1964 g  44 | sent    16 g   5 (refused 0, would 0) | filled    2 g   1 | settled    2 g   1
  NBA/team_total/MOMENTUM    rows   1926 g 107 | routed   1926 g 107 | sent   524 g  81 (refused 7, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/team_total/RIDE        rows   1606 g  97 | routed   1606 g  97 | sent   452 g  67 (refused 7, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/spread/MOMENTUM        rows   1551 g  83 | routed   1551 g  83 | sent   567 g  63 (refused 0, would 0) | filled  164 g  34 | settled  164 g  34
  NHL/spread/UNROUTED        rows   1527 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/total/FADE             rows   1516 g  44 | routed   1516 g  44 | sent    10 g   5 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NBA/spread/ERROR           rows   1341 g  35 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/MOMENTUM         rows   1302 g  64 | routed   1302 g  64 | sent   376 g  49 (refused 4, would 0) | filled   68 g  19 | settled   68 g  19
  NFL/moneyline/NO_BET       rows   1174 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/RIDE             rows   1099 g  53 | routed   1099 g  53 | sent   184 g  35 (refused 2, would 0) | filled   16 g   8 | settled   16 g   8
  NBA/team_total/FADE        rows    878 g  92 | routed    878 g  92 | sent   391 g  56 (refused 4, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/moneyline/NO_BET       rows    812 g 126 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/MODEL_FADE      rows    808 g  50 | routed    808 g  50 | sent   354 g  39 (refused 35, would 0) | filled   28 g  11 | settled   28 g  11
  NHL/moneyline/UNROUTED     rows    766 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/FADE             rows    620 g  52 | routed    620 g  52 | sent   181 g  34 (refused 5, would 0) | filled   17 g   9 | settled   17 g   9
  NFL/total/MODEL_FADE       rows    572 g  28 | routed    572 g  28 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/moneyline/RIDE         rows    527 g  82 | routed    527 g  82 | sent   131 g  71 (refused 0, would 0) | filled    6 g   5 | settled    6 g   5
  NBA/team_total/ERROR       rows    478 g  36 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/FADE            rows    478 g  28 | routed    478 g  28 | sent     5 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/total/FADE             rows    339 g  47 | routed    339 g  47 | sent    59 g  36 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/team_total/MODEL_FADE  rows    247 g  34 | routed    247 g  34 | sent    68 g  19 (refused 1, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/moneyline/MODEL_FADE   rows    218 g  63 | routed    218 g  63 | sent    66 g  39 (refused 2, would 0) | filled    3 g   3 | settled    3 g   3
  NFL/total/MOMENTUM         rows    141 g  37 | routed    141 g  37 | sent     1 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/spread/FADE            rows    118 g  22 | routed    118 g  22 | sent    28 g  21 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/ERROR            rows    110 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/MOMENTUM    rows    107 g  17 | routed    107 g  17 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/MODEL_FADE      rows    106 g  42 | routed    106 g  42 | sent    59 g  40 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/team_total/ERROR       rows     85 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/MOMENTUM        rows     85 g  43 | routed     85 g  43 | sent    63 g  34 (refused 1, would 0) | filled    5 g   4 | settled    5 g   4
  NHL/total/MODEL_FADE       rows     82 g  46 | routed     82 g  46 | sent    78 g  45 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/team_total/FADE        rows     66 g  16 | routed     66 g  16 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/moneyline/ERROR        rows     53 g  11 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/MOMENTUM         rows     42 g  24 | routed     42 g  24 | sent    12 g  10 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/spread/ERROR           rows     26 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/RIDE            rows     24 g  15 | routed     24 g  15 | sent     8 g   7 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/total/ERROR            rows     18 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/MODEL_FADE      rows     17 g   7 | routed     17 g   7 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/ERROR           rows     11 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/MODEL_FADE  rows      7 g   3 | routed      7 g   3 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -

SKIP REASONS by class (rows, games): a design, b cap/filter on the demo path, c bug, d market, ? decide from numbers, x unknown
  class ?: 25 rows
          25 rows   16 games  side_unavailable_or_disagrees
  class a: 170942 rows
      157302 rows 1316 games  no_bet
       13364 rows  202 games  hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)
         276 rows   72 games  mid_gap_above_threshold
  class b: 19021 rows
        9486 rows  367 games  size_zero:cap binds, stake 0: day
        5888 rows  344 games  size_zero:cap binds, stake 0: event
        3406 rows  421 games  size_zero:cap binds, stake 0: same_game_cluster
         152 rows   14 games  size_zero:cap binds, stake 0: arm_budget
          89 rows   31 games  size_zero:cap binds, stake 0: event,same_game_cluster
  class c: 11913 rows
       11913 rows  302 games  unrouted
  class d: 325 rows
         248 rows   16 games  not_listed_on_demo
          77 rows   11 games  one_sided_or_crossed_book
  class x: 690 rows
         690 rows   24 games  daily_breaker

GAMES, each counted once by the furthest it got in any arm (S0 slate -> seen -> sent; the rest say where it stopped)
  NBA/moneyline    slate  202 | seen  156 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  156
  NBA/prop         slate  168 | seen  152 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  152
  NBA/spread       slate  202 | seen  154 | sent  111 (filled 60, settled 60) | routed-not-sent   16 | unrouted-only    5 | no_bet-only   22
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=14; mid_gap_above_threshold=1; one_sided_or_crossed_book=1
  NBA/team_total   slate  202 | seen  153 | sent   84 (filled 0, settled 0) | routed-not-sent   25 | unrouted-only    0 | no_bet-only   44
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=23; mid_gap_above_threshold=2
  NBA/total        slate  202 | seen  154 | sent  100 (filled 36, settled 36) | routed-not-sent   19 | unrouted-only   18 | no_bet-only   17
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=13; not_listed_on_demo=5; one_sided_or_crossed_book=1
  NFL/moneyline    slate   58 | seen   44 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only   44
  NFL/spread       slate   58 | seen   44 | sent    6 (filled 3, settled 3) | routed-not-sent   38 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=30; size_zero:cap binds, stake 0: day=8
  NFL/team_total   slate   58 | seen   44 | sent    2 (filled 1, settled 1) | routed-not-sent   42 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=30; size_zero:cap binds, stake 0: day=11; daily_breaker=1
  NFL/total        slate   58 | seen   44 | sent    6 (filled 2, settled 2) | routed-not-sent   38 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=30; size_zero:cap binds, stake 0: day=8
  NHL/moneyline    slate  198 | seen  159 | sent   81 (filled 8, settled 8) | routed-not-sent   11 | unrouted-only   33 | no_bet-only   34
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=11
  NHL/spread       slate  198 | seen  159 | sent   66 (filled 4, settled 4) | routed-not-sent    9 | unrouted-only   34 | no_bet-only   50
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=8; mid_gap_above_threshold=1
  NHL/total        slate  198 | seen  159 | sent   92 (filled 1, settled 1) | routed-not-sent    7 | unrouted-only   33 | no_bet-only   27
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=7

WHEN (rows by 7-day block of the row's own time; w0 = epoch week) and UNDER WHICH CAPS PROFILE
  no_bet                                               w0:2935 w1:55732 w2:46253 w3:52382
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f w1:248 w2:7398 w3:5718
  unrouted                                             w0:1820 w1:10093
  size_zero:cap binds, stake 0: day                    w1:9486
  size_zero:cap binds, stake 0: event                  w1:1771 w2:818 w3:3299
  size_zero:cap binds, stake 0: same_game_cluster      w1:657 w2:485 w3:2264
  daily_breaker                                        w0:690
  mid_gap_above_threshold                              w1:41 w2:161 w3:74
  not_listed_on_demo                                   w2:46 w3:202
  size_zero:cap binds, stake 0: arm_budget             w1:152
  size_zero:cap binds, stake 0: event,same_game_cluste w1:27 w2:1 w3:61
  one_sided_or_crossed_book                            w2:74 w3:3
  side_unavailable_or_disagrees                        w1:15 w2:2 w3:8
  -- by caps profile on the row (none = row never reached sizing, or pre-W116.2 rows that did not log it)
  no_bet                                               none:157302
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f none:13364
  unrouted                                             none:11913
  size_zero:cap binds, stake 0: day                    base:393 none:9093
  size_zero:cap binds, stake 0: event                  none:1581 raised:4307
  size_zero:cap binds, stake 0: same_game_cluster      none:4 raised:3402
  daily_breaker                                        none:690
  mid_gap_above_threshold                              raised:276
  not_listed_on_demo                                   none:248
  size_zero:cap binds, stake 0: arm_budget             none:152
  size_zero:cap binds, stake 0: event,same_game_cluste raised:89
  one_sided_or_crossed_book                            raised:77
  side_unavailable_or_disagrees                        none:25

SENT GAMES PER WEEK (games with >= 1 order sent, 7-day blocks since the epoch; week index 0 = epoch week)
  NFL/team_total/RIDE        w1:2
  NFL/spread/RIDE            w1:5
  NBA/spread/RIDE            w0:3 w1:5 w2:6 w3:13
  NBA/total/MODEL_FADE       w1:14 w2:33 w3:37
  NHL/total/RIDE             w1:19 w2:24 w3:30
  NBA/spread/FADE            w0:1 w1:22 w2:11 w3:24
  NFL/total/RIDE             w1:5
  NBA/team_total/MOMENTUM    w0:3 w1:26 w2:15 w3:37
  NBA/team_total/RIDE        w0:3 w1:16 w2:13 w3:35
  NBA/spread/MOMENTUM        w0:1 w1:20 w2:16 w3:26
  NFL/total/FADE             w0:1 w1:4
  NBA/total/MOMENTUM         w1:15 w2:13 w3:21
  NBA/total/RIDE             w1:11 w2:8 w3:16
  NBA/team_total/FADE        w0:2 w1:8 w2:10 w3:36
  NBA/spread/MODEL_FADE      w1:10 w2:12 w3:17
  NBA/total/FADE             w1:11 w2:8 w3:15
  NHL/moneyline/RIDE         w1:15 w2:31 w3:25
  NFL/spread/FADE            w0:1
  NHL/total/FADE             w1:12 w2:8 w3:16
  NBA/team_total/MODEL_FADE  w2:4 w3:15
  NHL/moneyline/MODEL_FADE   w1:6 w2:12 w3:21
  NFL/total/MOMENTUM         w0:1
  NHL/spread/FADE            w1:8 w2:5 w3:8
  NHL/spread/MODEL_FADE      w1:13 w2:15 w3:12
  NHL/spread/MOMENTUM        w1:11 w2:10 w3:13
  NHL/total/MODEL_FADE       w1:8 w2:19 w3:18
  NHL/total/MOMENTUM         w1:4 w2:2 w3:4
  NHL/spread/RIDE            w1:4 w2:2 w3:1

fills: ok

```
