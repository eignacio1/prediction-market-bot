# Box task `arm_funnel_read` — 20261208T103537Z_arm_funnel_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T103537Z_arm_funnel_read.toml`
- note: SW-11: forward fills stalled after 12-03; where does the funnel stop?
- ran: 2026-12-08T10:46:09Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/arm_funnel_read.py`

```
[mem-wait] waited 0s; MemAvailable=619MB floor=250MB max_wait=40s
arm funnel 2026-12-08T10:35:59Z  epoch 2026-11-06T01:03:42Z
CAPS PROFILE: deployed env ARM_BOOK_CAPS=raised; profile written on rows: {'none': 232659, 'base': 393, 'raised': 21789}  (base 5/50/25, raised 25/2500/1500 per event/day/arm, demo USD)
log rows read 254841 (non-arm events skipped 0); archive days read 33; undated archive rows {}

SLATE (S0, games with a date on/after the epoch; archive series only)
  NBA/moneyline            219 games
  NBA/other                188 games
  NBA/prop                 188 games
  NBA/spread               219 games
  NBA/team_total           219 games
  NBA/total                219 games
  NFL/moneyline             71 games
  NFL/other                 57 games
  NFL/prop                  57 games
  NFL/spread                71 games
  NFL/team_total            71 games
  NFL/total                 71 games
  NHL/moneyline            234 games
  NHL/prop                 200 games
  NHL/spread               234 games
  NHL/team_total           234 games
  NHL/total                234 games

FUNNEL per sport/family/arm  (rows / games):  seen -> routed -> sent -> filled -> settled
  games columns are distinct games; rows are shadow rows the router saw
  NBA/prop/NO_BET            rows  61309 g 170 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/NO_BET      rows  34925 g 170 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/NO_BET          rows  26469 g 169 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/NO_BET           rows  20744 g 169 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/NO_BET          rows  11450 g  57 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/NO_BET      rows  10390 g  57 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/RIDE        rows   9230 g  57 | routed   9230 g  57 | sent     6 g   2 (refused 0, would 1) | filled    5 g   1 | settled    5 g   1
  NFL/total/NO_BET           rows   9070 g  57 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/RIDE            rows   8081 g  57 | routed   8081 g  57 | sent    25 g   5 (refused 0, would 0) | filled    6 g   2 | settled    6 g   2
  NHL/total/RIDE             rows   4871 g 120 | routed   4871 g 120 | sent   821 g 112 (refused 0, would 0) | filled    2 g   1 | settled    2 g   1
  NBA/total/ERROR            rows   4218 g  42 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/RIDE            rows   4102 g  33 | routed   4102 g  33 | sent   755 g  31 (refused 29, would 95) | filled   34 g   6 | settled   34 g   6
  NBA/total/MODEL_FADE       rows   3899 g 108 | routed   3899 g 108 | sent  1591 g  99 (refused 24, would 0) | filled   28 g  10 | settled   28 g  10
  NHL/total/NO_BET           rows   3899 g 156 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/NO_BET          rows   3882 g 162 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/moneyline/NO_BET       rows   3678 g 170 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/UNROUTED         rows   3280 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/FADE            rows   2884 g  77 | routed   2884 g  77 | sent   905 g  67 (refused 17, would 0) | filled   66 g  28 | settled   66 g  28
  NFL/total/RIDE             rows   2670 g  57 | routed   2670 g  57 | sent    16 g   5 (refused 0, would 0) | filled    2 g   1 | settled    2 g   1
  NBA/team_total/MOMENTUM    rows   2301 g 125 | routed   2301 g 125 | sent   684 g  99 (refused 7, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/FADE             rows   1978 g  57 | routed   1978 g  57 | sent    10 g   5 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NBA/spread/MOMENTUM        rows   1952 g  97 | routed   1952 g  97 | sent   826 g  77 (refused 1, would 0) | filled  164 g  34 | settled  164 g  34
  NBA/team_total/RIDE        rows   1930 g 115 | routed   1930 g 115 | sent   614 g  85 (refused 7, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/total/MOMENTUM         rows   1622 g  74 | routed   1622 g  74 | sent   487 g  59 (refused 4, would 0) | filled   68 g  19 | settled   68 g  19
  NFL/moneyline/NO_BET       rows   1570 g  57 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/UNROUTED        rows   1527 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/ERROR           rows   1341 g  35 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/RIDE             rows   1271 g  61 | routed   1271 g  61 | sent   230 g  42 (refused 2, would 0) | filled   16 g   8 | settled   16 g   8
  NHL/moneyline/NO_BET       rows   1136 g 162 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/FADE        rows   1060 g 109 | routed   1060 g 109 | sent   525 g  72 (refused 4, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/MODEL_FADE       rows    910 g  42 | routed    910 g  42 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/spread/MODEL_FADE      rows    866 g  59 | routed    866 g  59 | sent   362 g  44 (refused 35, would 0) | filled   28 g  11 | settled   28 g  11
  NHL/moneyline/RIDE         rows    863 g 116 | routed    863 g 116 | sent   196 g 104 (refused 0, would 0) | filled   11 g  10 | settled   11 g  10
  NHL/moneyline/UNROUTED     rows    766 g  44 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/total/FADE             rows    711 g  60 | routed    711 g  60 | sent   229 g  40 (refused 5, would 0) | filled   17 g   9 | settled   17 g   9
  NFL/spread/FADE            rows    605 g  34 | routed    605 g  34 | sent     5 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/total/FADE             rows    593 g  75 | routed    593 g  75 | sent   112 g  64 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NBA/team_total/ERROR       rows    478 g  36 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NBA/team_total/MODEL_FADE  rows    378 g  50 | routed    378 g  50 | sent    85 g  24 (refused 1, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/moneyline/MODEL_FADE   rows    378 g  94 | routed    378 g  94 | sent    95 g  55 (refused 2, would 0) | filled    3 g   3 | settled    3 g   3
  NHL/spread/FADE            rows    275 g  42 | routed    275 g  42 | sent    51 g  41 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/spread/MODEL_FADE      rows    188 g  63 | routed    188 g  63 | sent    87 g  61 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/MOMENTUM         rows    176 g  47 | routed    176 g  47 | sent     1 g   1 (refused 0, would 0) | filled    1 g   1 | settled    1 g   1
  NHL/spread/MOMENTUM        rows    146 g  66 | routed    146 g  66 | sent   107 g  57 (refused 1, would 0) | filled    5 g   4 | settled    5 g   4
  NHL/total/MODEL_FADE       rows    134 g  66 | routed    134 g  66 | sent   121 g  65 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/total/ERROR            rows    110 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/MOMENTUM    rows    107 g  17 | routed    107 g  17 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/MOMENTUM         rows     92 g  45 | routed     92 g  45 | sent    33 g  27 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NFL/team_total/ERROR       rows     85 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/FADE        rows     66 g  16 | routed     66 g  16 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/moneyline/ERROR        rows     53 g  11 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/spread/RIDE            rows     35 g  23 | routed     35 g  23 | sent    17 g  15 (refused 0, would 0) | filled    0 g   0 | settled    0 g   0
  NHL/spread/ERROR           rows     26 g  12 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/MODEL_FADE      rows     25 g   9 | routed     25 g   9 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NHL/total/ERROR            rows     18 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/spread/ERROR           rows     11 g   5 | routed      0 g   0 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -
  NFL/team_total/MODEL_FADE  rows      7 g   3 | routed      7 g   3 | sent     0 g   0 (refused 0, would 0) | filled    - g   - | settled    - g   -

SKIP REASONS by class (rows, games): a design, b cap/filter on the demo path, c bug, d market, ? decide from numbers, x unknown
  class ?: 28 rows
          28 rows   18 games  side_unavailable_or_disagrees
  class a: 208646 rows
      188522 rows 1556 games  no_bet
       19846 rows  286 games  hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)
         278 rows   73 games  mid_gap_above_threshold
  class b: 24008 rows
        9486 rows  367 games  size_zero:cap binds, stake 0: day
        7864 rows  472 games  size_zero:cap binds, stake 0: event
        6366 rows  673 games  size_zero:cap binds, stake 0: same_game_cluster
         152 rows   14 games  size_zero:cap binds, stake 0: arm_budget
         140 rows   45 games  size_zero:cap binds, stake 0: event,same_game_cluster
  class c: 11913 rows
       11913 rows  302 games  unrouted
  class d: 325 rows
         248 rows   16 games  not_listed_on_demo
          77 rows   11 games  one_sided_or_crossed_book
  class x: 690 rows
         690 rows   24 games  daily_breaker

GAMES, each counted once by the furthest it got in any arm (S0 slate -> seen -> sent; the rest say where it stopped)
  NBA/moneyline    slate  219 | seen  170 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  170
  NBA/prop         slate  188 | seen  170 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only  170
  NBA/spread       slate  219 | seen  170 | sent  129 (filled 60, settled 60) | routed-not-sent   16 | unrouted-only    5 | no_bet-only   20
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=14; mid_gap_above_threshold=1; one_sided_or_crossed_book=1
  NBA/team_total   slate  219 | seen  170 | sent  102 (filled 0, settled 0) | routed-not-sent   25 | unrouted-only    0 | no_bet-only   43
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=23; mid_gap_above_threshold=2
  NBA/total        slate  219 | seen  170 | sent  118 (filled 36, settled 36) | routed-not-sent   18 | unrouted-only   18 | no_bet-only   16
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=13; not_listed_on_demo=4; one_sided_or_crossed_book=1
  NFL/moneyline    slate   71 | seen   57 | sent    0 (filled -, settled -) | routed-not-sent    0 | unrouted-only    0 | no_bet-only   57
  NFL/spread       slate   71 | seen   57 | sent    6 (filled 3, settled 3) | routed-not-sent   51 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=43; size_zero:cap binds, stake 0: day=8
  NFL/team_total   slate   71 | seen   57 | sent    2 (filled 1, settled 1) | routed-not-sent   55 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=43; size_zero:cap binds, stake 0: day=11; daily_breaker=1
  NFL/total        slate   71 | seen   57 | sent    6 (filled 2, settled 2) | routed-not-sent   51 | unrouted-only    0 | no_bet-only    0
      routed-not-sent, dominant skip: hypothesis closed (EXP-W110.5 NFL per-leaf, park=43; size_zero:cap binds, stake 0: day=8
  NHL/moneyline    slate  234 | seen  195 | sent  119 (filled 13, settled 13) | routed-not-sent   11 | unrouted-only   33 | no_bet-only   32
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=11
  NHL/spread       slate  234 | seen  195 | sent  102 (filled 4, settled 4) | routed-not-sent    9 | unrouted-only   34 | no_bet-only   50
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=8; mid_gap_above_threshold=1
  NHL/total        slate  234 | seen  195 | sent  128 (filled 1, settled 1) | routed-not-sent    7 | unrouted-only   33 | no_bet-only   27
      routed-not-sent, dominant skip: size_zero:cap binds, stake 0: day=7

WHEN (rows by 7-day block of the row's own time; w0 = epoch week) and UNDER WHICH CAPS PROFILE
  no_bet                                               w0:2935 w1:55732 w2:46253 w3:56177 w4:27425
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f w1:248 w2:7398 w3:5918 w4:6282
  unrouted                                             w0:1820 w1:10093
  size_zero:cap binds, stake 0: day                    w1:9486
  size_zero:cap binds, stake 0: event                  w1:1771 w2:818 w3:3366 w4:1909
  size_zero:cap binds, stake 0: same_game_cluster      w1:657 w2:485 w3:3097 w4:2127
  daily_breaker                                        w0:690
  mid_gap_above_threshold                              w1:41 w2:161 w3:74 w4:2
  not_listed_on_demo                                   w2:46 w3:202
  size_zero:cap binds, stake 0: arm_budget             w1:152
  size_zero:cap binds, stake 0: event,same_game_cluste w1:27 w2:1 w3:61 w4:51
  one_sided_or_crossed_book                            w2:74 w3:3
  side_unavailable_or_disagrees                        w1:15 w2:2 w3:9 w4:2
  -- by caps profile on the row (none = row never reached sizing, or pre-W116.2 rows that did not log it)
  no_bet                                               none:188522
  hypothesis closed (EXP-W110.5 NFL per-leaf, parked f none:19846
  unrouted                                             none:11913
  size_zero:cap binds, stake 0: day                    base:393 none:9093
  size_zero:cap binds, stake 0: event                  none:1581 raised:6283
  size_zero:cap binds, stake 0: same_game_cluster      none:4 raised:6362
  daily_breaker                                        none:690
  mid_gap_above_threshold                              raised:278
  not_listed_on_demo                                   none:248
  size_zero:cap binds, stake 0: arm_budget             none:152
  size_zero:cap binds, stake 0: event,same_game_cluste raised:140
  one_sided_or_crossed_book                            raised:77
  side_unavailable_or_disagrees                        none:28

SENT GAMES PER WEEK (games with >= 1 order sent, 7-day blocks since the epoch; week index 0 = epoch week)
  NFL/team_total/RIDE        w1:2
  NFL/spread/RIDE            w1:5
  NHL/total/RIDE             w1:19 w2:24 w3:38 w4:31
  NBA/spread/RIDE            w0:3 w1:5 w2:6 w3:13 w4:4
  NBA/total/MODEL_FADE       w1:14 w2:33 w3:40 w4:12
  NBA/spread/FADE            w0:1 w1:22 w2:11 w3:26 w4:7
  NFL/total/RIDE             w1:5
  NBA/team_total/MOMENTUM    w0:3 w1:26 w2:15 w3:40 w4:15
  NFL/total/FADE             w0:1 w1:4
  NBA/spread/MOMENTUM        w0:1 w1:20 w2:16 w3:29 w4:11
  NBA/team_total/RIDE        w0:3 w1:16 w2:13 w3:38 w4:15
  NBA/total/MOMENTUM         w1:15 w2:13 w3:23 w4:8
  NBA/total/RIDE             w1:11 w2:8 w3:18 w4:5
  NBA/team_total/FADE        w0:2 w1:8 w2:10 w3:39 w4:13
  NBA/spread/MODEL_FADE      w1:10 w2:12 w3:17 w4:5
  NHL/moneyline/RIDE         w1:15 w2:31 w3:37 w4:21
  NBA/total/FADE             w1:11 w2:8 w3:17 w4:4
  NFL/spread/FADE            w0:1
  NHL/total/FADE             w1:12 w2:8 w3:24 w4:20
  NBA/team_total/MODEL_FADE  w2:4 w3:16 w4:4
  NHL/moneyline/MODEL_FADE   w1:6 w2:12 w3:25 w4:12
  NHL/spread/FADE            w1:8 w2:5 w3:16 w4:12
  NHL/spread/MODEL_FADE      w1:13 w2:15 w3:16 w4:17
  NFL/total/MOMENTUM         w0:1
  NHL/spread/MOMENTUM        w1:11 w2:10 w3:21 w4:15
  NHL/total/MODEL_FADE       w1:8 w2:19 w3:19 w4:19
  NHL/total/MOMENTUM         w1:4 w2:2 w3:10 w4:11
  NHL/spread/RIDE            w1:4 w2:2 w3:6 w4:3

fills: ok

```
