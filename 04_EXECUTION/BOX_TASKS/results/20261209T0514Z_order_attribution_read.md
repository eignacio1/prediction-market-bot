# Box task `order_attribution_read` — 20261209T0514Z_order_attribution_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T0514Z_order_attribution_read.toml`
- note: W153.2 rerun 2: hours-to-start and spread splits per day (counts only, no settlement join)
- ran: 2026-12-09T05:15:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/order_attribution_read.py`

```
[mem-wait] waited 0s; MemAvailable=417MB floor=250MB max_wait=40s

PER DAY x CONTEXT (sent/filled): h = hours to start, s = spread at submit
  11-18 h:(12,24]h=96/0 h:(2,6]h=363/33 h:(6,12]h=204/11 h:<=2h=26/2 h:>24h=23/0 h:na=54/4 s:(1,2]c=302/13 s:(2,4]c=163/6 s:<=1c=203/27 s:>4c=44/0 s:na=54/4
  11-19 h:(12,24]h=44/0 h:(2,6]h=51/0 h:(6,12]h=252/10 h:<=2h=130/16 s:(1,2]c=115/8 s:(2,4]c=82/0 s:<=1c=256/18 s:>4c=24/0
  11-20 h:(12,24]h=152/0 h:(2,6]h=14/0 h:(6,12]h=243/12 h:<=2h=73/11 h:>24h=69/0 s:(1,2]c=148/7 s:(2,4]c=245/1 s:<=1c=131/15 s:>4c=27/0
  11-21 h:(12,24]h=71/1 h:(2,6]h=66/6 h:(6,12]h=133/9 h:<=2h=171/13 h:>24h=24/0 s:(1,2]c=124/8 s:(2,4]c=73/1 s:<=1c=194/19 s:>4c=74/1
  11-22 h:(12,24]h=165/0 h:(2,6]h=54/7 h:(6,12]h=55/2 h:<=2h=45/17 h:>24h=21/0 s:(1,2]c=69/5 s:(2,4]c=126/0 s:<=1c=98/21 s:>4c=47/0
  11-23 h:(12,24]h=105/0 h:(2,6]h=4/0 h:(6,12]h=48/10 h:<=2h=9/1 h:>24h=3/0 s:(1,2]c=39/5 s:(2,4]c=56/0 s:<=1c=44/6 s:>4c=30/0
  11-24 h:(12,24]h=46/0 h:(6,12]h=40/1 h:<=2h=15/3 h:>24h=74/0 s:(1,2]c=38/0 s:(2,4]c=62/0 s:<=1c=41/4 s:>4c=34/0
  11-25 h:(12,24]h=54/0 h:(2,6]h=6/1 h:(6,12]h=47/4 h:<=2h=46/11 s:(1,2]c=55/3 s:(2,4]c=41/1 s:<=1c=55/12 s:>4c=2/0
  11-26 h:<=2h=15/1 h:>24h=36/0 s:(1,2]c=2/0 s:(2,4]c=3/0 s:<=1c=10/1 s:>4c=36/0
  11-27 h:(12,24]h=1/0 h:(2,6]h=17/1 h:(6,12]h=2/0 h:<=2h=5/0 h:>24h=18/0 s:(1,2]c=3/0 s:(2,4]c=5/0 s:<=1c=23/1 s:>4c=12/0
  11-28 h:(12,24]h=39/0 h:(2,6]h=12/5 h:(6,12]h=22/0 h:<=2h=16/5 h:>24h=10/0 s:(1,2]c=18/2 s:(2,4]c=31/0 s:<=1c=43/8 s:>4c=7/0
  11-29 h:(12,24]h=99/1 h:(2,6]h=413/67 h:(6,12]h=136/6 h:<=2h=275/42 h:>24h=32/0 s:(1,2]c=300/39 s:(2,4]c=201/13 s:<=1c=413/63 s:>4c=41/1
  11-30 h:(12,24]h=138/0 h:(2,6]h=94/5 h:(6,12]h=245/9 h:<=2h=57/3 h:>24h=48/0 s:(1,2]c=132/7 s:(2,4]c=166/0 s:<=1c=248/10 s:>4c=36/0
  12-01 h:(12,24]h=159/0 h:(2,6]h=159/5 h:(6,12]h=242/28 h:<=2h=92/20 h:>24h=5/0 s:(1,2]c=190/18 s:(2,4]c=184/6 s:<=1c=233/29 s:>4c=50/0
  12-02 h:(12,24]h=215/0 h:(2,6]h=139/0 h:(6,12]h=372/1 h:<=2h=147/7 h:>24h=52/0 s:(1,2]c=242/4 s:(2,4]c=342/2 s:<=1c=190/2 s:>4c=151/0
  12-03 h:(2,6]h=133/0 h:(6,12]h=210/3 h:<=2h=132/1 h:>24h=17/0 s:(1,2]c=165/0 s:(2,4]c=125/0 s:<=1c=178/4 s:>4c=24/0
  12-04 h:(2,6]h=74/0 h:(6,12]h=114/1 h:<=2h=54/0 h:>24h=43/0 s:(1,2]c=86/0 s:(2,4]c=62/0 s:<=1c=97/1 s:>4c=40/0
  12-05 h:(2,6]h=104/0 h:(6,12]h=172/0 h:<=2h=30/0 h:>24h=109/0 s:(1,2]c=100/0 s:(2,4]c=84/0 s:<=1c=127/0 s:>4c=104/0
  12-06 h:(12,24]h=2/0 h:(2,6]h=208/0 h:(6,12]h=212/1 h:<=2h=70/0 h:>24h=12/0 s:(1,2]c=142/0 s:(2,4]c=219/0 s:<=1c=116/1 s:>4c=27/0
  12-07 h:(12,24]h=99/0 h:(2,6]h=58/0 h:(6,12]h=167/0 h:<=2h=76/0 h:>24h=55/0 s:(1,2]c=110/0 s:(2,4]c=203/0 s:<=1c=90/0 s:>4c=52/0
  12-08 h:(2,6]h=2/0 h:(6,12]h=79/1 h:<=2h=14/0 h:>24h=10/0 s:(1,2]c=12/0 s:(2,4]c=4/0 s:<=1c=82/1 s:>4c=7/0
  12-09 h:<=2h=4/0 s:<=1c=4/0
order attribution 2026-12-09T05:14:20Z  epoch 2026-11-06T01:03:42Z  fills source: venue /portfolio/fills (order id + time only)
orders read 8668  cancel rows matched 8668  (no settlement / close / markout / won field is read)

PER DAY (all sports): sent filled cancelled ended cancel_failed no_cancel_row local_filled (the cancel path's own fill evidence, cross-check of 'filled')
  2026-11-18  sent=766 filled=50 cancelled=635 ended=81 cancel_failed=0 no_cancel_row=0 local_filled=50
  2026-11-19  sent=477 filled=26 cancelled=361 ended=90 cancel_failed=0 no_cancel_row=0 local_filled=21
  2026-11-20  sent=551 filled=23 cancelled=452 ended=76 cancel_failed=0 no_cancel_row=0 local_filled=23
  2026-11-21  sent=465 filled=29 cancelled=345 ended=91 cancel_failed=0 no_cancel_row=0 local_filled=29
  2026-11-22  sent=340 filled=26 cancelled=232 ended=82 cancel_failed=0 no_cancel_row=0 local_filled=26
  2026-11-23  sent=169 filled=11 cancelled=101 ended=57 cancel_failed=0 no_cancel_row=0 local_filled=11
  2026-11-24  sent=175 filled=4 cancelled=88 ended=83 cancel_failed=0 no_cancel_row=0 local_filled=4
  2026-11-25  sent=153 filled=16 cancelled=71 ended=66 cancel_failed=0 no_cancel_row=0 local_filled=16
  2026-11-26  sent=51 filled=1 cancelled=18 ended=32 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-11-27  sent=43 filled=1 cancelled=12 ended=30 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-11-28  sent=99 filled=10 cancelled=36 ended=53 cancel_failed=0 no_cancel_row=0 local_filled=10
  2026-11-29  sent=955 filled=116 cancelled=839 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=115
  2026-11-30  sent=582 filled=17 cancelled=565 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=17
  2026-12-01  sent=657 filled=53 cancelled=603 ended=1 cancel_failed=0 no_cancel_row=0 local_filled=51
  2026-12-02  sent=925 filled=8 cancelled=915 ended=2 cancel_failed=0 no_cancel_row=0 local_filled=8
  2026-12-03  sent=492 filled=4 cancelled=488 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=4
  2026-12-04  sent=285 filled=1 cancelled=284 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-05  sent=415 filled=0 cancelled=414 ended=1 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-06  sent=504 filled=1 cancelled=503 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-07  sent=455 filled=0 cancelled=455 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-08  sent=105 filled=1 cancelled=104 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-09  sent=4 filled=0 cancelled=4 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0

PER DAY x SPORT x FAMILY: sent filled cancelled ended cancel_failed no_cancel_row local_filled
  2026-11-18 NBA spread     227 43 167 17 0 0 43
  2026-11-18 NBA team_total 180 0 158 22 0 0 0
  2026-11-18 NBA total      274 7 240 27 0 0 7
  2026-11-18 NHL moneyline  7 0 7 0 0 0 0
  2026-11-18 NHL spread     22 0 16 6 0 0 0
  2026-11-18 NHL total      56 0 47 9 0 0 0
  2026-11-19 NBA spread     145 20 91 34 0 0 15
  2026-11-19 NBA team_total 42 0 38 4 0 0 0
  2026-11-19 NBA total      126 4 102 20 0 0 4
  2026-11-19 NHL moneyline  32 2 22 8 0 0 2
  2026-11-19 NHL spread     28 0 24 4 0 0 0
  2026-11-19 NHL total      104 0 84 20 0 0 0
  2026-11-20 NBA spread     177 17 139 21 0 0 17
  2026-11-20 NBA team_total 116 0 89 27 0 0 0
  2026-11-20 NBA total      178 5 157 16 0 0 5
  2026-11-20 NHL moneyline  2 1 1 0 0 0 1
  2026-11-20 NHL spread     10 0 8 2 0 0 0
  2026-11-20 NHL total      68 0 58 10 0 0 0
  2026-11-21 NBA spread     155 23 105 27 0 0 23
  2026-11-21 NBA team_total 83 0 64 19 0 0 0
  2026-11-21 NBA total      104 6 84 14 0 0 6
  2026-11-21 NHL moneyline  33 0 24 9 0 0 0
  2026-11-21 NHL spread     15 0 9 6 0 0 0
  2026-11-21 NHL total      75 0 59 16 0 0 0
  2026-11-22 NBA spread     138 11 93 34 0 0 11
  2026-11-22 NBA team_total 30 0 18 12 0 0 0
  2026-11-22 NBA total      119 15 87 17 0 0 15
  2026-11-22 NHL moneyline  11 0 5 6 0 0 0
  2026-11-22 NHL spread     7 0 5 2 0 0 0
  2026-11-22 NHL total      35 0 24 11 0 0 0
  2026-11-23 NBA spread     64 10 31 23 0 0 10
  2026-11-23 NBA total      81 1 58 22 0 0 1
  2026-11-23 NHL moneyline  13 0 8 5 0 0 0
  2026-11-23 NHL spread     8 0 3 5 0 0 0
  2026-11-23 NHL total      3 0 1 2 0 0 0
  2026-11-24 NBA spread     55 0 32 23 0 0 0
  2026-11-24 NBA team_total 24 0 18 6 0 0 0
  2026-11-24 NBA total      40 4 20 16 0 0 4
  2026-11-24 NHL moneyline  3 0 2 1 0 0 0
  2026-11-24 NHL spread     5 0 3 2 0 0 0
  2026-11-24 NHL total      48 0 13 35 0 0 0
  2026-11-25 NBA spread     46 13 15 18 0 0 13
  2026-11-25 NBA team_total 10 0 8 2 0 0 0
  2026-11-25 NBA total      80 3 43 34 0 0 3
  2026-11-25 NHL moneyline  15 0 4 11 0 0 0
  2026-11-25 NHL spread     1 0 1 0 0 0 0
  2026-11-25 NHL total      1 0 0 1 0 0 0
  2026-11-26 NBA spread     39 1 13 25 0 0 1
  2026-11-26 NBA total      11 0 5 6 0 0 0
  2026-11-26 NHL moneyline  1 0 0 1 0 0 0
  2026-11-27 NBA spread     9 1 3 5 0 0 1
  2026-11-27 NHL moneyline  15 0 4 11 0 0 0
  2026-11-27 NHL spread     3 0 2 1 0 0 0
  2026-11-27 NHL total      16 0 3 13 0 0 0
  2026-11-28 NBA spread     49 10 14 25 0 0 10
  2026-11-28 NBA total      27 0 9 18 0 0 0
  2026-11-28 NHL moneyline  7 0 4 3 0 0 0
  2026-11-28 NHL spread     1 0 0 1 0 0 0
  2026-11-28 NHL total      15 0 9 6 0 0 0
  2026-11-29 NBA spread     312 73 239 0 0 0 73
  2026-11-29 NBA team_total 250 0 250 0 0 0 0
  2026-11-29 NBA total      311 43 268 0 0 0 42
  2026-11-29 NHL moneyline  9 0 9 0 0 0 0
  2026-11-29 NHL spread     10 0 10 0 0 0 0
  2026-11-29 NHL total      63 0 63 0 0 0 0
  2026-11-30 NBA spread     159 13 146 0 0 0 13
  2026-11-30 NBA team_total 174 0 174 0 0 0 0
  2026-11-30 NBA total      146 4 142 0 0 0 4
  2026-11-30 NHL moneyline  16 0 16 0 0 0 0
  2026-11-30 NHL spread     11 0 11 0 0 0 0
  2026-11-30 NHL total      76 0 76 0 0 0 0
  2026-12-01 NBA spread     201 19 182 0 0 0 18
  2026-12-01 NBA team_total 138 0 137 1 0 0 0
  2026-12-01 NBA total      230 23 207 0 0 0 22
  2026-12-01 NHL moneyline  22 5 17 0 0 0 5
  2026-12-01 NHL spread     18 4 14 0 0 0 4
  2026-12-01 NHL total      48 2 46 0 0 0 2
  2026-12-02 NBA spread     291 4 286 1 0 0 4
  2026-12-02 NBA team_total 285 0 285 0 0 0 0
  2026-12-02 NBA total      251 3 248 0 0 0 3
  2026-12-02 NHL moneyline  9 1 8 0 0 0 1
  2026-12-02 NHL spread     16 0 15 1 0 0 0
  2026-12-02 NHL total      73 0 73 0 0 0 0
  2026-12-03 NBA spread     118 0 118 0 0 0 0
  2026-12-03 NBA team_total 102 0 102 0 0 0 0
  2026-12-03 NBA total      110 0 110 0 0 0 0
  2026-12-03 NHL moneyline  30 3 27 0 0 0 3
  2026-12-03 NHL spread     31 1 30 0 0 0 1
  2026-12-03 NHL total      101 0 101 0 0 0 0
  2026-12-04 NBA spread     60 0 60 0 0 0 0
  2026-12-04 NBA team_total 54 0 54 0 0 0 0
  2026-12-04 NBA total      82 0 82 0 0 0 0
  2026-12-04 NHL moneyline  14 1 13 0 0 0 1
  2026-12-04 NHL spread     19 0 19 0 0 0 0
  2026-12-04 NHL total      56 0 56 0 0 0 0
  2026-12-05 NBA spread     84 0 84 0 0 0 0
  2026-12-05 NBA team_total 53 0 52 1 0 0 0
  2026-12-05 NBA total      95 0 95 0 0 0 0
  2026-12-05 NHL moneyline  26 0 26 0 0 0 0
  2026-12-05 NHL spread     29 0 29 0 0 0 0
  2026-12-05 NHL total      128 0 128 0 0 0 0
  2026-12-06 NBA spread     141 0 141 0 0 0 0
  2026-12-06 NBA team_total 166 0 166 0 0 0 0
  2026-12-06 NBA total      118 0 118 0 0 0 0
  2026-12-06 NHL moneyline  16 1 15 0 0 0 1
  2026-12-06 NHL spread     18 0 18 0 0 0 0
  2026-12-06 NHL total      45 0 45 0 0 0 0
  2026-12-07 NBA spread     122 0 122 0 0 0 0
  2026-12-07 NBA team_total 120 0 120 0 0 0 0
  2026-12-07 NBA total      117 0 117 0 0 0 0
  2026-12-07 NHL moneyline  10 0 10 0 0 0 0
  2026-12-07 NHL spread     10 0 10 0 0 0 0
  2026-12-07 NHL total      76 0 76 0 0 0 0
  2026-12-08 NBA total      5 0 5 0 0 0 0
  2026-12-08 NHL moneyline  28 1 27 0 0 0 1
  2026-12-08 NHL spread     13 0 13 0 0 0 0
  2026-12-08 NHL total      59 0 59 0 0 0 0
  2026-12-09 NHL moneyline  2 0 2 0 0 0 0
  2026-12-09 NHL spread     2 0 2 0 0 0 0

PER DAY x SPORT x FAMILY x ARM x PLACEMENT (non-fill distance from own touch | cancel delay buckets)
  11-18 NBA spread FADE rest_touch  93 4 80 9 0 0  | <=0c:82 na:7 | (30,65]s:75 (65,120]s:12 >120s:2
  11-18 NBA spread MODEL_FADE rest_touch  4 1 3 0 0 0  | <=0c:3 | (30,65]s:2 (65,120]s:1
  11-18 NBA spread MOMENTUM rest_touch  105 38 60 7 0 0  | <=0c:65 na:2 | (30,65]s:53 (65,120]s:14
  11-18 NBA spread RIDE rest_touch  25 0 24 1 0 0  | <=0c:25 | (30,65]s:22 (65,120]s:3
  11-18 NBA team_total FADE rest_touch  71 0 61 10 0 0  | <=0c:71 | (30,65]s:51 (65,120]s:17 >120s:3
  11-18 NBA team_total MOMENTUM rest_touch  52 0 48 4 0 0  | <=0c:47 na:5 | (30,65]s:43 (65,120]s:7 >120s:2
  11-18 NBA team_total RIDE rest_touch  57 0 49 8 0 0  | <=0c:53 na:4 | (30,65]s:44 (65,120]s:10 >120s:3
  11-18 NBA total FADE rest_touch  32 3 25 4 0 0  | <=0c:27 na:2 | (30,65]s:23 (65,120]s:6
  11-18 NBA total MODEL_FADE rest_touch  156 1 145 10 0 0  | <=0c:155 | (30,65]s:134 (65,120]s:19 >120s:2
  11-18 NBA total MOMENTUM rest_touch  60 3 50 7 0 0  | <=0c:49 na:8 | (30,65]s:51 (65,120]s:6
  11-18 NBA total RIDE rest_touch  26 0 20 6 0 0  | <=0c:26 | (30,65]s:18 (65,120]s:6 >120s:2
  11-18 NHL moneyline MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-18 NHL moneyline RIDE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:4 (65,120]s:2
  11-18 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:1 na:2 | (30,65]s:3
  11-18 NHL spread MODEL_FADE rest_touch  12 0 11 1 0 0  | <=0c:12 | (30,65]s:11 (65,120]s:1
  11-18 NHL spread MOMENTUM rest_touch  6 0 1 5 0 0  | <=0c:5 na:1 | (30,65]s:1 (65,120]s:5
  11-18 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-18 NHL total FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  11-18 NHL total MODEL_FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:6 (65,120]s:5
  11-18 NHL total RIDE rest_touch  43 0 34 9 0 0  | <=0c:24 na:19 | (30,65]s:18 (65,120]s:24 >120s:1
  11-19 NBA spread FADE rest_inside  25 5 15 5 0 0  | (0,1]c:20 | (30,65]s:11 (65,120]s:7 >120s:2
  11-19 NBA spread FADE rest_touch  74 11 48 15 0 0  | <=0c:63 | (30,65]s:40 (65,120]s:20 >120s:3
  11-19 NBA spread MODEL_FADE rest_touch  40 4 23 13 0 0  | <=0c:36 | (30,65]s:17 (65,120]s:15 >120s:4
  11-19 NBA spread MOMENTUM rest_touch  6 0 5 1 0 0  | <=0c:6 | (30,65]s:5 >120s:1
  11-19 NBA team_total FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:2 (65,120]s:1
  11-19 NBA team_total MOMENTUM rest_touch  32 0 29 3 0 0  | <=0c:32 | (30,65]s:24 (65,120]s:5 >120s:3
  11-19 NBA team_total RIDE rest_touch  7 0 6 1 0 0  | <=0c:7 | (30,65]s:3 (65,120]s:4
  11-19 NBA total FADE rest_inside  7 1 3 3 0 0  | (0,1]c:5 (1,2]c:1 | (30,65]s:2 (65,120]s:4
  11-19 NBA total FADE rest_touch  7 2 2 3 0 0  | <=0c:5 | (30,65]s:2 (65,120]s:2 >120s:1
  11-19 NBA total MODEL_FADE rest_touch  71 1 64 6 0 0  | <=0c:70 | (30,65]s:53 (65,120]s:16 >120s:1
  11-19 NBA total MOMENTUM rest_touch  21 0 16 5 0 0  | <=0c:21 | (30,65]s:16 (65,120]s:4 >120s:1
  11-19 NBA total RIDE rest_touch  20 0 17 3 0 0  | <=0c:20 | (30,65]s:14 (65,120]s:6
  11-19 NHL moneyline MODEL_FADE rest_touch  8 1 5 2 0 0  | <=0c:7 | (30,65]s:4 (65,120]s:1 >120s:2
  11-19 NHL moneyline RIDE rest_touch  24 1 17 6 0 0  | <=0c:23 | (30,65]s:17 (65,120]s:4 >120s:2
  11-19 NHL spread FADE rest_touch  6 0 5 1 0 0  | <=0c:6 | (30,65]s:5 (65,120]s:1
  11-19 NHL spread MODEL_FADE rest_touch  3 0 2 1 0 0  | <=0c:3 | (30,65]s:1 (65,120]s:1 >120s:1
  11-19 NHL spread MOMENTUM rest_touch  15 0 13 2 0 0  | <=0c:15 | (30,65]s:13 (65,120]s:1 >120s:1
  11-19 NHL spread RIDE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:3 (65,120]s:1
  11-19 NHL total FADE rest_touch  19 0 15 4 0 0  | <=0c:19 | (30,65]s:10 (65,120]s:8 >120s:1
  11-19 NHL total MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-19 NHL total MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  11-19 NHL total RIDE rest_touch  80 0 64 16 0 0  | <=0c:80 | (30,65]s:53 (65,120]s:22 >120s:5
  11-20 NBA spread FADE rest_inside  18 5 12 1 0 0  | (0,1]c:12 (1,2]c:1 | (30,65]s:10 (65,120]s:3
  11-20 NBA spread FADE rest_touch  43 5 31 7 0 0  | <=0c:38 | (30,65]s:27 (65,120]s:10 >120s:1
  11-20 NBA spread MODEL_FADE rest_touch  22 0 17 5 0 0  | <=0c:22 | (30,65]s:13 (65,120]s:8 >120s:1
  11-20 NBA spread MOMENTUM rest_touch  44 7 30 7 0 0  | <=0c:37 | (30,65]s:24 (65,120]s:10 >120s:3
  11-20 NBA spread RIDE rest_touch  50 0 49 1 0 0  | <=0c:50 | (30,65]s:46 (65,120]s:4
  11-20 NBA team_total FADE rest_inside  10 0 9 1 0 0  | (0,1]c:7 (1,2]c:2 (2,5]c:1 | (30,65]s:7 (65,120]s:3
  11-20 NBA team_total FADE rest_touch  20 0 14 6 0 0  | <=0c:20 | (30,65]s:13 (65,120]s:6 >120s:1
  11-20 NBA team_total MOMENTUM rest_touch  47 0 36 11 0 0  | <=0c:47 | (30,65]s:25 (65,120]s:19 >120s:3
  11-20 NBA team_total RIDE rest_touch  39 0 30 9 0 0  | <=0c:39 | (30,65]s:23 (65,120]s:13 >120s:3
  11-20 NBA total FADE rest_inside  11 0 10 1 0 0  | (0,1]c:11 | (30,65]s:9 (65,120]s:2
  11-20 NBA total FADE rest_touch  10 0 7 3 0 0  | <=0c:10 | (30,65]s:6 (65,120]s:4
  11-20 NBA total MODEL_FADE rest_touch  108 0 103 5 0 0  | <=0c:108 | (30,65]s:96 (65,120]s:11 >120s:1
  11-20 NBA total MOMENTUM rest_touch  36 4 27 5 0 0  | <=0c:32 | (30,65]s:26 (65,120]s:6
  11-20 NBA total RIDE rest_touch  13 1 10 2 0 0  | <=0c:12 | (30,65]s:8 (65,120]s:4
  11-20 NHL moneyline MODEL_FADE rest_touch  2 1 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-20 NHL spread MODEL_FADE rest_touch  9 0 8 1 0 0  | <=0c:9 | (30,65]s:6 (65,120]s:2 >120s:1
  11-20 NHL spread MOMENTUM rest_touch  1 0 0 1 0 0  | <=0c:1 | (65,120]s:1
  11-20 NHL total MODEL_FADE rest_touch  17 0 13 4 0 0  | <=0c:17 | (30,65]s:9 (65,120]s:7 >120s:1
  11-20 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-20 NHL total RIDE rest_touch  50 0 44 6 0 0  | <=0c:50 | (30,65]s:35 (65,120]s:14 >120s:1
  11-21 NBA spread FADE rest_inside  8 0 7 1 0 0  | (0,1]c:8 | (30,65]s:3 (65,120]s:4 >120s:1
  11-21 NBA spread FADE rest_touch  34 3 25 6 0 0  | <=0c:31 | (30,65]s:21 (65,120]s:10
  11-21 NBA spread MODEL_FADE rest_touch  45 3 37 5 0 0  | <=0c:42 | (30,65]s:31 (65,120]s:11
  11-21 NBA spread MOMENTUM rest_touch  43 17 16 10 0 0  | <=0c:26 | (30,65]s:12 (65,120]s:11 >120s:3
  11-21 NBA spread RIDE rest_touch  25 0 20 5 0 0  | <=0c:25 | (30,65]s:17 (65,120]s:8
  11-21 NBA team_total FADE rest_inside  1 0 1 0 0 0  | (1,2]c:1 | (30,65]s:1
  11-21 NBA team_total FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-21 NBA team_total MODEL_FADE rest_touch  11 0 8 3 0 0  | <=0c:11 | (30,65]s:4 (65,120]s:6 >120s:1
  11-21 NBA team_total MOMENTUM rest_touch  40 0 29 11 0 0  | <=0c:40 | (30,65]s:22 (65,120]s:15 >120s:3
  11-21 NBA team_total RIDE rest_touch  29 0 24 5 0 0  | <=0c:29 | (30,65]s:17 (65,120]s:12
  11-21 NBA total FADE rest_inside  1 1 0 0 0 0
  11-21 NBA total FADE rest_touch  1 1 0 0 0 0
  11-21 NBA total MODEL_FADE rest_touch  78 3 64 11 0 0  | <=0c:75 | (30,65]s:53 (65,120]s:19 >120s:3
  11-21 NBA total MOMENTUM rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  11-21 NBA total RIDE rest_touch  14 1 10 3 0 0  | <=0c:13 | (30,65]s:9 (65,120]s:4
  11-21 NHL moneyline MODEL_FADE rest_touch  11 0 6 5 0 0  | <=0c:11 | (30,65]s:4 (65,120]s:4 >120s:3
  11-21 NHL moneyline RIDE rest_touch  22 0 18 4 0 0  | <=0c:22 | (30,65]s:12 (65,120]s:9 >120s:1
  11-21 NHL spread FADE rest_touch  3 0 0 3 0 0  | <=0c:3 | >120s:3
  11-21 NHL spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  11-21 NHL spread MOMENTUM rest_touch  6 0 3 3 0 0  | <=0c:6 | (30,65]s:2 (65,120]s:3 >120s:1
  11-21 NHL spread RIDE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-21 NHL total FADE rest_inside  2 0 1 1 0 0  | (0,1]c:2 | (65,120]s:2
  11-21 NHL total FADE rest_touch  9 0 6 3 0 0  | <=0c:9 | (30,65]s:4 (65,120]s:4 >120s:1
  11-21 NHL total MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-21 NHL total MOMENTUM rest_touch  1 0 0 1 0 0  | <=0c:1 | (65,120]s:1
  11-21 NHL total RIDE rest_touch  61 0 50 11 0 0  | <=0c:61 | (30,65]s:36 (65,120]s:21 >120s:4
  11-22 NBA spread FADE rest_inside  7 0 6 1 0 0  | (0,1]c:6 (1,2]c:1 | (30,65]s:5 (65,120]s:2
  11-22 NBA spread FADE rest_touch  32 3 18 11 0 0  | <=0c:29 | (30,65]s:13 (65,120]s:11 >120s:5
  11-22 NBA spread MODEL_FADE rest_touch  25 0 22 3 0 0  | <=0c:25 | (30,65]s:19 (65,120]s:6
  11-22 NBA spread MOMENTUM rest_touch  24 8 10 6 0 0  | <=0c:16 | (30,65]s:7 (65,120]s:7 >120s:2
  11-22 NBA spread RIDE rest_touch  50 0 37 13 0 0  | <=0c:50 | (30,65]s:25 (65,120]s:22 >120s:3
  11-22 NBA team_total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (65,120]s:1
  11-22 NBA team_total FADE rest_touch  2 0 0 2 0 0  | <=0c:2 | (65,120]s:1 >120s:1
  11-22 NBA team_total MOMENTUM rest_touch  19 0 12 7 0 0  | <=0c:19 | (30,65]s:11 (65,120]s:7 >120s:1
  11-22 NBA team_total RIDE rest_touch  8 0 5 3 0 0  | <=0c:8 | (30,65]s:2 (65,120]s:6
  11-22 NBA total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  11-22 NBA total MODEL_FADE rest_touch  91 0 76 15 0 0  | <=0c:91 | (30,65]s:66 (65,120]s:25
  11-22 NBA total MOMENTUM rest_touch  26 15 9 2 0 0  | <=0c:11 | (30,65]s:7 (65,120]s:4
  11-22 NBA total RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  11-22 NHL moneyline MODEL_FADE rest_touch  4 0 0 4 0 0  | <=0c:4 | (65,120]s:3 >120s:1
  11-22 NHL moneyline RIDE rest_touch  7 0 5 2 0 0  | <=0c:7 | (30,65]s:3 (65,120]s:4
  11-22 NHL spread FADE rest_touch  2 0 1 1 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  11-22 NHL spread MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:1 (65,120]s:2
  11-22 NHL spread MOMENTUM rest_touch  2 0 1 1 0 0  | <=0c:2 | (30,65]s:1 >120s:1
  11-22 NHL total FADE rest_touch  2 0 1 1 0 0  | <=0c:2 | (65,120]s:1 >120s:1
  11-22 NHL total MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-22 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-22 NHL total RIDE rest_touch  30 0 20 10 0 0  | <=0c:30 | (30,65]s:15 (65,120]s:12 >120s:3
  11-23 NBA spread MODEL_FADE rest_touch  25 0 19 6 0 0  | <=0c:25 | (30,65]s:14 (65,120]s:11
  11-23 NBA spread MOMENTUM rest_touch  39 10 12 17 0 0  | <=0c:29 | (30,65]s:9 (65,120]s:12 >120s:8
  11-23 NBA total MODEL_FADE rest_touch  80 0 58 22 0 0  | <=0c:80 | (30,65]s:43 (65,120]s:35 >120s:2
  11-23 NBA total MOMENTUM rest_touch  1 1 0 0 0 0
  11-23 NHL moneyline RIDE rest_touch  13 0 8 5 0 0  | <=0c:13 | (30,65]s:5 (65,120]s:5 >120s:3
  11-23 NHL spread FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-23 NHL spread MODEL_FADE rest_touch  4 0 1 3 0 0  | <=0c:4 | (65,120]s:2 >120s:2
  11-23 NHL spread MOMENTUM rest_touch  3 0 1 2 0 0  | <=0c:3 | (30,65]s:1 (65,120]s:1 >120s:1
  11-23 NHL total MODEL_FADE rest_touch  3 0 1 2 0 0  | <=0c:3 | (65,120]s:3
  11-24 NBA spread MODEL_FADE rest_touch  28 0 14 14 0 0  | <=0c:28 | (30,65]s:9 (65,120]s:17 >120s:2
  11-24 NBA spread MOMENTUM rest_touch  2 0 1 1 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  11-24 NBA spread RIDE rest_touch  25 0 17 8 0 0  | <=0c:25 | (30,65]s:12 (65,120]s:13
  11-24 NBA team_total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  11-24 NBA team_total FADE rest_touch  2 0 0 2 0 0  | <=0c:2 | (65,120]s:1 >120s:1
  11-24 NBA team_total MODEL_FADE rest_touch  1 0 0 1 0 0  | <=0c:1 | (65,120]s:1
  11-24 NBA team_total MOMENTUM rest_touch  13 0 12 1 0 0  | <=0c:13 | (30,65]s:8 (65,120]s:5
  11-24 NBA team_total RIDE rest_touch  6 0 4 2 0 0  | <=0c:6 | (30,65]s:3 (65,120]s:3
  11-24 NBA total FADE rest_touch  4 0 2 2 0 0  | <=0c:4 | (30,65]s:1 (65,120]s:2 >120s:1
  11-24 NBA total MODEL_FADE rest_touch  20 0 10 10 0 0  | <=0c:20 | (30,65]s:4 (65,120]s:14 >120s:2
  11-24 NBA total MOMENTUM rest_touch  12 4 7 1 0 0  | <=0c:8 | (30,65]s:6 (65,120]s:2
  11-24 NBA total RIDE rest_touch  4 0 1 3 0 0  | <=0c:4 | (30,65]s:1 (65,120]s:2 >120s:1
  11-24 NHL moneyline MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-24 NHL moneyline RIDE rest_touch  2 0 1 1 0 0  | <=0c:2 | (65,120]s:1 >120s:1
  11-24 NHL spread MODEL_FADE rest_touch  4 0 3 1 0 0  | <=0c:4 | (30,65]s:3 >120s:1
  11-24 NHL spread MOMENTUM rest_touch  1 0 0 1 0 0  | <=0c:1 | >120s:1
  11-24 NHL total FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  11-24 NHL total MODEL_FADE rest_touch  10 0 2 8 0 0  | <=0c:10 | (30,65]s:1 (65,120]s:8 >120s:1
  11-24 NHL total RIDE rest_touch  37 0 10 27 0 0  | <=0c:37 | (30,65]s:4 (65,120]s:23 >120s:10
  11-25 NBA spread FADE rest_inside  8 1 3 4 0 0  | (0,1]c:7 | (30,65]s:3 (65,120]s:3 >120s:1
  11-25 NBA spread FADE rest_touch  19 6 4 9 0 0  | <=0c:13 | (30,65]s:2 (65,120]s:10 >120s:1
  11-25 NBA spread MODEL_FADE rest_touch  9 3 4 2 0 0  | <=0c:6 | (30,65]s:4 (65,120]s:2
  11-25 NBA spread MOMENTUM rest_touch  10 3 4 3 0 0  | <=0c:7 | (30,65]s:3 (65,120]s:3 >120s:1
  11-25 NBA team_total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (65,120]s:1
  11-25 NBA team_total MOMENTUM rest_touch  7 0 5 2 0 0  | <=0c:7 | (30,65]s:3 (65,120]s:3 >120s:1
  11-25 NBA team_total RIDE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  11-25 NBA total MODEL_FADE rest_touch  73 0 40 33 0 0  | <=0c:73 | (30,65]s:24 (65,120]s:38 >120s:11
  11-25 NBA total MOMENTUM rest_touch  7 3 3 1 0 0  | <=0c:4 | (30,65]s:1 (65,120]s:2 >120s:1
  11-25 NHL moneyline MODEL_FADE rest_touch  4 0 2 2 0 0  | <=0c:4 | (30,65]s:1 (65,120]s:1 >120s:2
  11-25 NHL moneyline RIDE rest_touch  11 0 2 9 0 0  | <=0c:11 | (65,120]s:5 >120s:6
  11-25 NHL spread MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  11-25 NHL total RIDE rest_touch  1 0 0 1 0 0  | <=0c:1 | >120s:1
  11-26 NBA spread FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:1 (65,120]s:1
  11-26 NBA spread FADE rest_touch  7 0 3 4 0 0  | <=0c:7 | (65,120]s:6 >120s:1
  11-26 NBA spread MODEL_FADE rest_touch  3 0 2 1 0 0  | <=0c:3 | (30,65]s:1 (65,120]s:2
  11-26 NBA spread MOMENTUM rest_touch  2 1 0 1 0 0  | <=0c:1 | >120s:1
  11-26 NBA spread RIDE rest_touch  25 0 6 19 0 0  | <=0c:25 | (30,65]s:5 (65,120]s:19 >120s:1
  11-26 NBA total MODEL_FADE rest_touch  11 0 5 6 0 0  | <=0c:11 | (30,65]s:3 (65,120]s:6 >120s:2
  11-26 NHL moneyline MODEL_FADE rest_touch  1 0 0 1 0 0  | <=0c:1 | (65,120]s:1
  11-27 NBA spread RIDE rest_touch  9 1 3 5 0 0  | <=0c:8 | (30,65]s:2 (65,120]s:4 >120s:2
  11-27 NHL moneyline MODEL_FADE rest_touch  6 0 3 3 0 0  | <=0c:6 | (65,120]s:4 >120s:2
  11-27 NHL moneyline RIDE rest_touch  9 0 1 8 0 0  | <=0c:9 | (30,65]s:1 (65,120]s:5 >120s:3
  11-27 NHL spread MODEL_FADE rest_touch  3 0 2 1 0 0  | <=0c:3 | (30,65]s:2 >120s:1
  11-27 NHL total MODEL_FADE rest_touch  5 0 1 4 0 0  | <=0c:5 | (30,65]s:1 (65,120]s:2 >120s:2
  11-27 NHL total RIDE rest_touch  11 0 2 9 0 0  | <=0c:11 | (30,65]s:1 (65,120]s:7 >120s:3
  11-28 NBA spread FADE rest_inside  1 0 0 1 0 0  | (0,1]c:1 | (65,120]s:1
  11-28 NBA spread FADE rest_touch  1 1 0 0 0 0
  11-28 NBA spread MODEL_FADE rest_touch  5 0 1 4 0 0  | <=0c:5 | (65,120]s:4 >120s:1
  11-28 NBA spread MOMENTUM rest_touch  12 8 1 3 0 0  | <=0c:4 | (65,120]s:1 >120s:3
  11-28 NBA spread RIDE rest_touch  30 1 12 17 0 0  | <=0c:29 | (30,65]s:4 (65,120]s:20 >120s:5
  11-28 NBA total MODEL_FADE rest_touch  27 0 9 18 0 0  | <=0c:27 | (30,65]s:4 (65,120]s:19 >120s:4
  11-28 NHL moneyline MODEL_FADE rest_touch  5 0 3 2 0 0  | <=0c:5 | (30,65]s:3 (65,120]s:2
  11-28 NHL moneyline RIDE rest_touch  2 0 1 1 0 0  | <=0c:2 | >120s:2
  11-28 NHL spread FADE rest_touch  1 0 0 1 0 0  | <=0c:1 | >120s:1
  11-28 NHL total FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  11-28 NHL total MODEL_FADE rest_touch  2 0 0 2 0 0  | <=0c:2 | (65,120]s:2
  11-28 NHL total RIDE rest_touch  12 0 8 4 0 0  | <=0c:12 | (30,65]s:5 (65,120]s:7
  11-29 NBA spread FADE rest_inside  15 4 11 0 0 0  | (0,1]c:11 | (30,65]s:11
  11-29 NBA spread FADE rest_touch  119 4 115 0 0 0  | <=0c:115 | (30,65]s:115
  11-29 NBA spread MODEL_FADE rest_touch  39 15 24 0 0 0  | <=0c:24 | (30,65]s:21 (65,120]s:3
  11-29 NBA spread MOMENTUM rest_touch  92 42 50 0 0 0  | <=0c:50 | (30,65]s:50
  11-29 NBA spread RIDE rest_touch  47 8 39 0 0 0  | <=0c:39 | (30,65]s:36 (65,120]s:3
  11-29 NBA team_total FADE rest_inside  22 0 22 0 0 0  | (0,1]c:19 (1,2]c:3 | (30,65]s:18 (65,120]s:4
  11-29 NBA team_total FADE rest_touch  35 0 35 0 0 0  | <=0c:35 | (30,65]s:33 (65,120]s:2
  11-29 NBA team_total MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  11-29 NBA team_total MOMENTUM rest_touch  97 0 97 0 0 0  | <=0c:97 | (30,65]s:92 (65,120]s:5
  11-29 NBA team_total RIDE rest_touch  91 0 91 0 0 0  | <=0c:91 | (30,65]s:88 (65,120]s:3
  11-29 NBA total FADE rest_inside  6 1 5 0 0 0  | (0,1]c:5 | (30,65]s:5
  11-29 NBA total FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  11-29 NBA total MODEL_FADE rest_touch  179 7 172 0 0 0  | <=0c:172 | (30,65]s:167 (65,120]s:5
  11-29 NBA total MOMENTUM rest_touch  69 25 44 0 0 0  | <=0c:44 | (30,65]s:42 (65,120]s:2
  11-29 NBA total RIDE rest_touch  50 10 40 0 0 0  | <=0c:40 | (30,65]s:40
  11-29 NHL moneyline MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:6 (65,120]s:1
  11-29 NHL moneyline RIDE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-29 NHL spread FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  11-29 NHL spread MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  11-29 NHL total FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  11-29 NHL total MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:4 (65,120]s:1
  11-29 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (65,120]s:2
  11-29 NHL total RIDE rest_touch  51 0 51 0 0 0  | <=0c:51 | (30,65]s:37 (65,120]s:14
  11-30 NBA spread FADE rest_inside  3 0 3 0 0 0  | (0,1]c:3 | (30,65]s:3
  11-30 NBA spread FADE rest_touch  11 1 10 0 0 0  | <=0c:10 | (30,65]s:10
  11-30 NBA spread MODEL_FADE rest_touch  55 2 53 0 0 0  | <=0c:53 | (30,65]s:53
  11-30 NBA spread MOMENTUM rest_touch  40 8 32 0 0 0  | <=0c:32 | (30,65]s:32
  11-30 NBA spread RIDE rest_touch  50 2 48 0 0 0  | <=0c:48 | (30,65]s:47 (65,120]s:1
  11-30 NBA team_total FADE rest_inside  19 0 19 0 0 0  | (0,1]c:16 (1,2]c:3 | (30,65]s:19
  11-30 NBA team_total FADE rest_touch  38 0 38 0 0 0  | <=0c:38 | (30,65]s:36 (65,120]s:2
  11-30 NBA team_total MODEL_FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:7 (65,120]s:2
  11-30 NBA team_total MOMENTUM rest_touch  52 0 52 0 0 0  | <=0c:52 | (30,65]s:47 (65,120]s:5
  11-30 NBA team_total RIDE rest_touch  56 0 56 0 0 0  | <=0c:56 | (30,65]s:52 (65,120]s:3 >120s:1
  11-30 NBA total FADE rest_inside  1 0 1 0 0 0  | (1,2]c:1 | (30,65]s:1
  11-30 NBA total FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  11-30 NBA total MODEL_FADE rest_touch  111 4 107 0 0 0  | <=0c:107 | (30,65]s:106 (65,120]s:1
  11-30 NBA total MOMENTUM rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:16
  11-30 NBA total RIDE rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  11-30 NHL moneyline MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  11-30 NHL moneyline RIDE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  11-30 NHL spread FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  11-30 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  11-30 NHL spread MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  11-30 NHL spread MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  11-30 NHL total FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  11-30 NHL total MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:3 (65,120]s:1
  11-30 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  11-30 NHL total RIDE rest_touch  66 0 66 0 0 0  | <=0c:66 | (30,65]s:62 (65,120]s:4
  12-01 NBA spread FADE rest_inside  15 1 14 0 0 0  | (0,1]c:14 | (30,65]s:14
  12-01 NBA spread FADE rest_touch  52 4 48 0 0 0  | <=0c:48 | (30,65]s:48
  12-01 NBA spread MODEL_FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-01 NBA spread MOMENTUM rest_touch  50 14 36 0 0 0  | <=0c:36 | (30,65]s:36
  12-01 NBA spread RIDE rest_touch  75 0 75 0 0 0  | <=0c:75 | (30,65]s:75
  12-01 NBA team_total FADE rest_inside  14 0 14 0 0 0  | (0,1]c:12 (1,2]c:2 | (30,65]s:12 (65,120]s:1 >120s:1
  12-01 NBA team_total FADE rest_touch  35 0 35 0 0 0  | <=0c:35 | (30,65]s:34 (65,120]s:1
  12-01 NBA team_total MODEL_FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-01 NBA team_total MOMENTUM rest_touch  35 0 34 1 0 0  | <=0c:35 | (30,65]s:33 (65,120]s:2
  12-01 NBA team_total RIDE rest_touch  43 0 43 0 0 0  | <=0c:43 | (30,65]s:40 (65,120]s:3
  12-01 NBA total FADE rest_inside  19 2 17 0 0 0  | (0,1]c:11 (1,2]c:6 | (30,65]s:17
  12-01 NBA total FADE rest_touch  28 4 24 0 0 0  | <=0c:24 | (30,65]s:24
  12-01 NBA total MODEL_FADE rest_touch  132 11 121 0 0 0  | <=0c:121 | (30,65]s:120 (65,120]s:1
  12-01 NBA total MOMENTUM rest_touch  41 6 35 0 0 0  | <=0c:35 | (30,65]s:34 (65,120]s:1
  12-01 NBA total RIDE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-01 NHL moneyline MODEL_FADE rest_touch  4 1 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-01 NHL moneyline RIDE rest_touch  18 4 14 0 0 0  | <=0c:14 | (30,65]s:14
  12-01 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-01 NHL spread MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-01 NHL spread MOMENTUM rest_touch  13 4 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-01 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  12-01 NHL total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-01 NHL total FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-01 NHL total MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:3 (65,120]s:2
  12-01 NHL total RIDE rest_touch  34 2 32 0 0 0  | <=0c:32 | (30,65]s:28 (65,120]s:4
  12-02 NBA spread FADE rest_inside  40 4 36 0 0 0  | (0,1]c:36 | (30,65]s:36
  12-02 NBA spread FADE rest_touch  63 0 63 0 0 0  | <=0c:63 | (30,65]s:61 (65,120]s:1 >120s:1
  12-02 NBA spread MODEL_FADE rest_touch  37 0 37 0 0 0  | <=0c:37 | (30,65]s:37
  12-02 NBA spread MOMENTUM rest_touch  76 0 75 1 0 0  | <=0c:76 | (30,65]s:74 (65,120]s:2
  12-02 NBA spread RIDE rest_touch  75 0 75 0 0 0  | <=0c:75 | (30,65]s:75
  12-02 NBA team_total FADE rest_inside  42 0 42 0 0 0  | (0,1]c:38 (1,2]c:4 | (30,65]s:39 (65,120]s:2 >120s:1
  12-02 NBA team_total FADE rest_touch  58 0 58 0 0 0  | <=0c:58 | (30,65]s:57 (65,120]s:1
  12-02 NBA team_total MODEL_FADE rest_touch  28 0 28 0 0 0  | <=0c:28 | (30,65]s:22 (65,120]s:5 >120s:1
  12-02 NBA team_total MOMENTUM rest_touch  76 0 76 0 0 0  | <=0c:76 | (30,65]s:68 (65,120]s:8
  12-02 NBA team_total RIDE rest_touch  81 0 81 0 0 0  | <=0c:81 | (30,65]s:76 (65,120]s:4 >120s:1
  12-02 NBA total FADE rest_inside  18 0 18 0 0 0  | (0,1]c:10 (1,2]c:8 | (30,65]s:18
  12-02 NBA total FADE rest_touch  16 2 14 0 0 0  | <=0c:14 | (30,65]s:14
  12-02 NBA total MODEL_FADE rest_touch  157 1 156 0 0 0  | <=0c:156 | (30,65]s:155 (65,120]s:1
  12-02 NBA total MOMENTUM rest_touch  39 0 39 0 0 0  | <=0c:39 | (30,65]s:39
  12-02 NBA total RIDE rest_touch  21 0 21 0 0 0  | <=0c:21 | (30,65]s:21
  12-02 NHL moneyline MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-02 NHL moneyline RIDE rest_touch  6 1 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-02 NHL spread FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-02 NHL spread MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:6 (65,120]s:1
  12-02 NHL spread MOMENTUM rest_touch  8 0 7 1 0 0  | <=0c:8 | (30,65]s:7 (65,120]s:1
  12-02 NHL total FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-02 NHL total MODEL_FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-02 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-02 NHL total RIDE rest_touch  57 0 57 0 0 0  | <=0c:57 | (30,65]s:52 (65,120]s:5
  12-03 NBA spread FADE rest_inside  15 0 15 0 0 0  | (0,1]c:15 | (30,65]s:15
  12-03 NBA spread FADE rest_touch  29 0 29 0 0 0  | <=0c:29 | (30,65]s:29
  12-03 NBA spread MODEL_FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-03 NBA spread MOMENTUM rest_touch  66 0 66 0 0 0  | <=0c:66 | (30,65]s:65 (65,120]s:1
  12-03 NBA team_total FADE rest_inside  9 0 9 0 0 0  | (0,1]c:5 (1,2]c:4 | (30,65]s:8 (65,120]s:1
  12-03 NBA team_total FADE rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:15 (65,120]s:1
  12-03 NBA team_total MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:3 (65,120]s:1
  12-03 NBA team_total MOMENTUM rest_touch  38 0 38 0 0 0  | <=0c:38 | (30,65]s:36 (65,120]s:2
  12-03 NBA team_total RIDE rest_touch  35 0 35 0 0 0  | <=0c:35 | (30,65]s:28 (65,120]s:7
  12-03 NBA total FADE rest_inside  3 0 3 0 0 0  | (0,1]c:2 (1,2]c:1 | (30,65]s:3
  12-03 NBA total FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-03 NBA total MODEL_FADE rest_touch  63 0 63 0 0 0  | <=0c:63 | (30,65]s:62 (65,120]s:1
  12-03 NBA total MOMENTUM rest_touch  30 0 30 0 0 0  | <=0c:30 | (30,65]s:30
  12-03 NBA total RIDE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-03 NHL moneyline MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-03 NHL moneyline RIDE rest_touch  24 3 21 0 0 0  | <=0c:21 | (30,65]s:21
  12-03 NHL spread FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-03 NHL spread MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-03 NHL spread MOMENTUM rest_touch  14 1 13 0 0 0  | <=0c:13 | (30,65]s:12 (65,120]s:1
  12-03 NHL spread RIDE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-03 NHL total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-03 NHL total FADE rest_touch  14 0 14 0 0 0  | <=0c:14 | (30,65]s:14
  12-03 NHL total MODEL_FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:7 (65,120]s:2
  12-03 NHL total MOMENTUM rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-03 NHL total RIDE rest_touch  71 0 71 0 0 0  | <=0c:71 | (30,65]s:65 (65,120]s:6
  12-04 NBA spread FADE rest_inside  13 0 13 0 0 0  | (0,1]c:13 | (30,65]s:13
  12-04 NBA spread FADE rest_touch  24 0 24 0 0 0  | <=0c:24 | (30,65]s:24
  12-04 NBA spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-04 NBA spread MOMENTUM rest_touch  19 0 19 0 0 0  | <=0c:19 | (30,65]s:19
  12-04 NBA team_total FADE rest_inside  7 0 7 0 0 0  | (0,1]c:6 (1,2]c:1 | (30,65]s:6 (65,120]s:1
  12-04 NBA team_total FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:9 (65,120]s:2
  12-04 NBA team_total MOMENTUM rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:13 (65,120]s:4
  12-04 NBA team_total RIDE rest_touch  19 0 19 0 0 0  | <=0c:19 | (30,65]s:16 (65,120]s:3
  12-04 NBA total FADE rest_inside  4 0 4 0 0 0  | (0,1]c:4 | (30,65]s:4
  12-04 NBA total FADE rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  12-04 NBA total MODEL_FADE rest_touch  44 0 44 0 0 0  | <=0c:44 | (30,65]s:42 (65,120]s:2
  12-04 NBA total MOMENTUM rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-04 NBA total RIDE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-04 NHL moneyline MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-04 NHL moneyline RIDE rest_touch  8 1 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-04 NHL spread FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-04 NHL spread MODEL_FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-04 NHL spread MOMENTUM rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-04 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-04 NHL total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-04 NHL total FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-04 NHL total MODEL_FADE rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:16 (65,120]s:2
  12-04 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-04 NHL total RIDE rest_touch  29 0 29 0 0 0  | <=0c:29 | (30,65]s:24 (65,120]s:5
  12-05 NBA spread FADE rest_inside  15 0 15 0 0 0  | (0,1]c:13 (1,2]c:2 | (30,65]s:15
  12-05 NBA spread FADE rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:15
  12-05 NBA spread MOMENTUM rest_touch  28 0 28 0 0 0  | <=0c:28 | (30,65]s:28
  12-05 NBA spread RIDE rest_touch  26 0 26 0 0 0  | <=0c:26 | (30,65]s:26
  12-05 NBA team_total FADE rest_inside  7 0 7 0 0 0  | (0,1]c:6 (1,2]c:1 | (30,65]s:7
  12-05 NBA team_total FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:8 (65,120]s:1
  12-05 NBA team_total MOMENTUM rest_touch  22 0 21 1 0 0  | <=0c:22 | (30,65]s:21 >120s:1
  12-05 NBA team_total RIDE rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:14 (65,120]s:1
  12-05 NBA total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-05 NBA total FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-05 NBA total MODEL_FADE rest_touch  58 0 58 0 0 0  | <=0c:58 | (30,65]s:57 (65,120]s:1
  12-05 NBA total MOMENTUM rest_touch  20 0 20 0 0 0  | <=0c:20 | (30,65]s:20
  12-05 NBA total RIDE rest_touch  14 0 14 0 0 0  | <=0c:14 | (30,65]s:14
  12-05 NHL moneyline MODEL_FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-05 NHL moneyline RIDE rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:16
  12-05 NHL spread FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:4 (65,120]s:1
  12-05 NHL spread MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-05 NHL spread MOMENTUM rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:18
  12-05 NHL total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-05 NHL total FADE rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-05 NHL total MODEL_FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:10 (65,120]s:1
  12-05 NHL total MOMENTUM rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-05 NHL total RIDE rest_touch  91 0 91 0 0 0  | <=0c:91 | (30,65]s:81 (65,120]s:9 >120s:1
  12-06 NBA spread FADE rest_inside  5 0 5 0 0 0  | (0,1]c:5 | (30,65]s:5
  12-06 NBA spread FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-06 NBA spread MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-06 NBA spread MOMENTUM rest_touch  99 0 99 0 0 0  | <=0c:99 | (30,65]s:99
  12-06 NBA spread RIDE rest_touch  24 0 24 0 0 0  | <=0c:24 | (30,65]s:24
  12-06 NBA team_total FADE rest_inside  18 0 18 0 0 0  | (0,1]c:12 (1,2]c:6 | (30,65]s:17 (65,120]s:1
  12-06 NBA team_total FADE rest_touch  26 0 26 0 0 0  | <=0c:26 | (30,65]s:25 (65,120]s:1
  12-06 NBA team_total MODEL_FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-06 NBA team_total MOMENTUM rest_touch  49 0 49 0 0 0  | <=0c:49 | (30,65]s:49
  12-06 NBA team_total RIDE rest_touch  63 0 63 0 0 0  | <=0c:63 | (30,65]s:58 (65,120]s:5
  12-06 NBA total FADE rest_inside  6 0 6 0 0 0  | (0,1]c:3 (1,2]c:3 | (30,65]s:6
  12-06 NBA total FADE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-06 NBA total MODEL_FADE rest_touch  48 0 48 0 0 0  | <=0c:48 | (30,65]s:48
  12-06 NBA total MOMENTUM rest_touch  37 0 37 0 0 0  | <=0c:37 | (30,65]s:37
  12-06 NBA total RIDE rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-06 NHL moneyline MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-06 NHL moneyline RIDE rest_touch  11 1 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-06 NHL spread FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-06 NHL spread MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-06 NHL spread MOMENTUM rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-06 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-06 NHL total FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-06 NHL total MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-06 NHL total RIDE rest_touch  33 0 33 0 0 0  | <=0c:33 | (30,65]s:29 (65,120]s:4
  12-07 NBA spread FADE rest_inside  8 0 8 0 0 0  | (0,1]c:8 | (30,65]s:8
  12-07 NBA spread FADE rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:15
  12-07 NBA spread MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-07 NBA spread MOMENTUM rest_touch  48 0 48 0 0 0  | <=0c:48 | (30,65]s:47 (65,120]s:1
  12-07 NBA spread RIDE rest_touch  50 0 50 0 0 0  | <=0c:50 | (30,65]s:50
  12-07 NBA team_total FADE rest_inside  15 0 15 0 0 0  | (0,1]c:10 (1,2]c:5 | (30,65]s:14 (65,120]s:1
  12-07 NBA team_total FADE rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:15 (65,120]s:1
  12-07 NBA team_total MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:5 (65,120]s:1
  12-07 NBA team_total MOMENTUM rest_touch  47 0 47 0 0 0  | <=0c:47 | (30,65]s:46 (65,120]s:1
  12-07 NBA team_total RIDE rest_touch  36 0 36 0 0 0  | <=0c:36 | (30,65]s:36
  12-07 NBA total MODEL_FADE rest_touch  84 0 84 0 0 0  | <=0c:84 | (30,65]s:82 (65,120]s:2
  12-07 NBA total MOMENTUM rest_touch  33 0 33 0 0 0  | <=0c:33 | (30,65]s:33
  12-07 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-07 NHL moneyline RIDE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-07 NHL spread FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-07 NHL spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-07 NHL spread MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-07 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-07 NHL total FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-07 NHL total MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-07 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-07 NHL total RIDE rest_touch  64 0 64 0 0 0  | <=0c:64 | (30,65]s:60 (65,120]s:4
  12-08 NBA total MOMENTUM rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-08 NHL moneyline MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-08 NHL moneyline RIDE rest_touch  21 1 20 0 0 0  | <=0c:20 | (30,65]s:20
  12-08 NHL spread FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-08 NHL spread MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-08 NHL spread MOMENTUM rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-08 NHL total FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-08 NHL total MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  12-08 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-08 NHL total RIDE rest_touch  47 0 47 0 0 0  | <=0c:47 | (30,65]s:46 (65,120]s:1
  12-09 NHL moneyline MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-09 NHL spread FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-09 NHL spread MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1

peak RSS 53 MB

```
