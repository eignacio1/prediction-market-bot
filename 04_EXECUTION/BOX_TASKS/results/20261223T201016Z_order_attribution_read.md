# Box task `order_attribution_read` — 20261223T201016Z_order_attribution_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T201016Z_order_attribution_read.toml`
- note: NBA and NHL map orders after the 19:16Z and 19:34Z runs
- ran: 2026-12-23T20:11:38Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/order_attribution_read.py`

```
[mem-wait] waited 0s; MemAvailable=573MB floor=250MB max_wait=40s

PER DAY x CONTEXT (sent/filled): h = hours to start, s = spread at submit
  12-02 h:(12,24]h=215/0 h:(2,6]h=139/0 h:(6,12]h=372/1 h:<=2h=147/7 h:>24h=52/0 s:(1,2]c=242/4 s:(2,4]c=342/2 s:<=1c=190/2 s:>4c=151/0
  12-03 h:(2,6]h=133/0 h:(6,12]h=210/3 h:<=2h=132/1 h:>24h=17/0 s:(1,2]c=165/0 s:(2,4]c=125/0 s:<=1c=178/4 s:>4c=24/0
  12-04 h:(2,6]h=74/0 h:(6,12]h=114/1 h:<=2h=54/0 h:>24h=43/0 s:(1,2]c=86/0 s:(2,4]c=62/0 s:<=1c=97/1 s:>4c=40/0
  12-05 h:(2,6]h=104/0 h:(6,12]h=172/0 h:<=2h=30/0 h:>24h=109/0 s:(1,2]c=100/0 s:(2,4]c=84/0 s:<=1c=127/0 s:>4c=104/0
  12-06 h:(12,24]h=2/0 h:(2,6]h=208/0 h:(6,12]h=212/1 h:<=2h=70/0 h:>24h=12/0 s:(1,2]c=142/0 s:(2,4]c=219/0 s:<=1c=116/1 s:>4c=27/0
  12-07 h:(12,24]h=99/0 h:(2,6]h=58/0 h:(6,12]h=167/0 h:<=2h=76/0 h:>24h=55/0 s:(1,2]c=110/0 s:(2,4]c=203/0 s:<=1c=90/0 s:>4c=52/0
  12-08 h:(2,6]h=2/0 h:(6,12]h=79/1 h:<=2h=14/0 h:>24h=10/0 s:(1,2]c=12/0 s:(2,4]c=4/0 s:<=1c=82/1 s:>4c=7/0
  12-09 h:(2,6]h=3/0 h:(6,12]h=30/0 h:<=2h=6/0 h:>24h=95/0 s:(1,2]c=19/0 s:(2,4]c=34/0 s:<=1c=36/0 s:>4c=45/0
  12-10 h:(12,24]h=173/0 h:(2,6]h=213/0 h:(6,12]h=203/2 h:<=2h=21/1 h:>24h=20/0 s:(1,2]c=178/1 s:(2,4]c=218/0 s:<=1c=192/2 s:>4c=42/0
  12-11 h:(2,6]h=5/0 h:(6,12]h=45/2 h:<=2h=170/1 h:>24h=52/0 s:(1,2]c=80/0 s:(2,4]c=41/0 s:<=1c=134/3 s:>4c=17/0
  12-12 h:(12,24]h=25/0 h:(2,6]h=214/1 h:(6,12]h=168/2 h:<=2h=17/0 h:>24h=119/0 s:(1,2]c=112/0 s:(2,4]c=60/0 s:<=1c=263/3 s:>4c=108/0
  12-13 h:(12,24]h=111/0 h:(2,6]h=130/0 h:(6,12]h=186/0 h:<=2h=203/16 h:>24h=17/0 s:(1,2]c=206/4 s:(2,4]c=53/0 s:<=1c=374/12 s:>4c=14/0
  12-14 h:(12,24]h=219/0 h:(2,6]h=13/0 h:(6,12]h=179/1 h:<=2h=77/2 s:(1,2]c=132/1 s:(2,4]c=52/0 s:<=1c=303/2 s:>4c=1/0
  12-15 h:(12,24]h=50/0 h:(2,6]h=64/0 h:(6,12]h=206/0 h:<=2h=109/7 s:(1,2]c=98/5 s:(2,4]c=20/0 s:<=1c=310/2 s:>4c=1/0
  12-16 h:(12,24]h=167/0 h:(2,6]h=22/0 h:(6,12]h=262/0 h:<=2h=37/0 h:>24h=95/2 s:(1,2]c=202/1 s:(2,4]c=63/0 s:<=1c=296/1 s:>4c=22/0
  12-17 h:(12,24]h=72/2 h:(2,6]h=63/0 h:(6,12]h=74/0 h:<=2h=101/0 s:(1,2]c=71/2 s:(2,4]c=54/0 s:<=1c=177/0 s:>4c=8/0
  12-18 h:(12,24]h=131/0 h:(2,6]h=60/0 h:(6,12]h=91/0 h:<=2h=31/3 h:>24h=68/0 s:(1,2]c=159/1 s:(2,4]c=52/0 s:<=1c=170/2
  12-19 h:(12,24]h=77/0 h:(2,6]h=80/0 h:(6,12]h=83/0 h:<=2h=108/15 s:(1,2]c=125/3 s:(2,4]c=64/3 s:<=1c=156/9 s:>4c=3/0
  12-20 h:(12,24]h=114/0 h:(2,6]h=184/2 h:(6,12]h=72/0 h:<=2h=45/12 s:(1,2]c=116/2 s:(2,4]c=37/1 s:<=1c=260/11 s:>4c=2/0
  12-21 h:(12,24]h=135/0 h:(2,6]h=177/0 h:(6,12]h=94/1 h:<=2h=95/0 s:(1,2]c=127/0 s:(2,4]c=49/0 s:<=1c=321/1 s:>4c=4/0
  12-22 h:(12,24]h=83/0 h:(2,6]h=65/3 h:(6,12]h=87/1 h:<=2h=31/11 s:(1,2]c=46/3 s:(2,4]c=63/0 s:<=1c=156/12 s:>4c=1/0
  12-23 h:(12,24]h=237/0 h:(6,12]h=51/0 h:<=2h=9/0 h:>24h=43/0 s:(1,2]c=100/0 s:(2,4]c=38/0 s:<=1c=169/0 s:>4c=33/0
order attribution 2026-12-23T20:10:54Z  epoch 2026-11-06T01:03:42Z  fills source: venue /portfolio/fills (order id + time only)
orders read 9468  cancel rows matched 9468  (no settlement / close / markout / won field is read)

PER DAY (all sports): sent filled cancelled ended cancel_failed no_cancel_row local_filled (the cancel path's own fill evidence, cross-check of 'filled')
  2026-12-02  sent=925 filled=8 cancelled=915 ended=2 cancel_failed=0 no_cancel_row=0 local_filled=8
  2026-12-03  sent=492 filled=4 cancelled=488 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=4
  2026-12-04  sent=285 filled=1 cancelled=284 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-05  sent=415 filled=0 cancelled=414 ended=1 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-06  sent=504 filled=1 cancelled=503 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-07  sent=455 filled=0 cancelled=455 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-08  sent=105 filled=1 cancelled=104 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-09  sent=134 filled=0 cancelled=134 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-10  sent=630 filled=3 cancelled=624 ended=3 cancel_failed=0 no_cancel_row=0 local_filled=3
  2026-12-11  sent=272 filled=3 cancelled=269 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=3
  2026-12-12  sent=543 filled=3 cancelled=540 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=2
  2026-12-13  sent=647 filled=16 cancelled=630 ended=1 cancel_failed=0 no_cancel_row=0 local_filled=16
  2026-12-14  sent=488 filled=3 cancelled=485 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=3
  2026-12-15  sent=429 filled=7 cancelled=422 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=7
  2026-12-16  sent=583 filled=2 cancelled=581 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0
  2026-12-17  sent=310 filled=2 cancelled=308 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=2
  2026-12-18  sent=381 filled=3 cancelled=378 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=3
  2026-12-19  sent=348 filled=15 cancelled=333 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=15
  2026-12-20  sent=415 filled=14 cancelled=401 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=14
  2026-12-21  sent=501 filled=1 cancelled=500 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=1
  2026-12-22  sent=266 filled=15 cancelled=251 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=15
  2026-12-23  sent=340 filled=0 cancelled=340 ended=0 cancel_failed=0 no_cancel_row=0 local_filled=0

PER DAY x SPORT x FAMILY: sent filled cancelled ended cancel_failed no_cancel_row local_filled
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
  2026-12-09 NBA spread     25 0 25 0 0 0 0
  2026-12-09 NBA total      25 0 25 0 0 0 0
  2026-12-09 NHL moneyline  8 0 8 0 0 0 0
  2026-12-09 NHL spread     16 0 16 0 0 0 0
  2026-12-09 NHL total      60 0 60 0 0 0 0
  2026-12-10 NBA spread     96 1 95 0 0 0 1
  2026-12-10 NBA team_total 144 0 144 0 0 0 0
  2026-12-10 NBA total      242 0 242 0 0 0 0
  2026-12-10 NHL moneyline  25 1 24 0 0 0 1
  2026-12-10 NHL spread     27 0 26 1 0 0 0
  2026-12-10 NHL total      96 1 93 2 0 0 1
  2026-12-11 NBA spread     99 0 99 0 0 0 0
  2026-12-11 NBA team_total 45 0 45 0 0 0 0
  2026-12-11 NBA total      19 0 19 0 0 0 0
  2026-12-11 NHL moneyline  12 2 10 0 0 0 2
  2026-12-11 NHL spread     15 1 14 0 0 0 1
  2026-12-11 NHL total      82 0 82 0 0 0 0
  2026-12-12 NBA spread     174 0 174 0 0 0 0
  2026-12-12 NBA team_total 96 0 96 0 0 0 0
  2026-12-12 NBA total      140 0 140 0 0 0 0
  2026-12-12 NHL moneyline  29 1 28 0 0 0 1
  2026-12-12 NHL spread     26 0 26 0 0 0 0
  2026-12-12 NHL total      78 2 76 0 0 0 1
  2026-12-13 NBA spread     187 3 184 0 0 0 3
  2026-12-13 NBA team_total 192 0 192 0 0 0 0
  2026-12-13 NBA total      191 1 190 0 0 0 1
  2026-12-13 NFL spread     12 12 0 0 0 0 12
  2026-12-13 NHL moneyline  11 0 11 0 0 0 0
  2026-12-13 NHL spread     14 0 14 0 0 0 0
  2026-12-13 NHL total      40 0 39 1 0 0 0
  2026-12-14 NBA spread     174 1 173 0 0 0 1
  2026-12-14 NBA team_total 88 0 88 0 0 0 0
  2026-12-14 NBA total      172 0 172 0 0 0 0
  2026-12-14 NFL spread     1 1 0 0 0 0 1
  2026-12-14 NHL moneyline  10 1 9 0 0 0 1
  2026-12-14 NHL spread     13 0 13 0 0 0 0
  2026-12-14 NHL total      30 0 30 0 0 0 0
  2026-12-15 NBA spread     94 3 91 0 0 0 3
  2026-12-15 NBA team_total 73 0 73 0 0 0 0
  2026-12-15 NBA total      92 3 89 0 0 0 3
  2026-12-15 NFL spread     1 1 0 0 0 0 1
  2026-12-15 NHL moneyline  24 0 24 0 0 0 0
  2026-12-15 NHL spread     34 0 34 0 0 0 0
  2026-12-15 NHL total      111 0 111 0 0 0 0
  2026-12-16 NBA spread     178 2 176 0 0 0 0
  2026-12-16 NBA team_total 51 0 51 0 0 0 0
  2026-12-16 NBA total      255 0 255 0 0 0 0
  2026-12-16 NHL moneyline  8 0 8 0 0 0 0
  2026-12-16 NHL spread     17 0 17 0 0 0 0
  2026-12-16 NHL total      74 0 74 0 0 0 0
  2026-12-17 NBA spread     110 0 110 0 0 0 0
  2026-12-17 NBA team_total 38 0 38 0 0 0 0
  2026-12-17 NBA total      96 2 94 0 0 0 2
  2026-12-17 NHL moneyline  16 0 16 0 0 0 0
  2026-12-17 NHL spread     18 0 18 0 0 0 0
  2026-12-17 NHL total      32 0 32 0 0 0 0
  2026-12-18 NBA spread     117 0 117 0 0 0 0
  2026-12-18 NBA total      227 0 227 0 0 0 0
  2026-12-18 NFL spread     3 3 0 0 0 0 3
  2026-12-18 NHL moneyline  13 0 13 0 0 0 0
  2026-12-18 NHL spread     4 0 4 0 0 0 0
  2026-12-18 NHL total      17 0 17 0 0 0 0
  2026-12-19 NBA spread     165 7 158 0 0 0 7
  2026-12-19 NBA team_total 1 0 1 0 0 0 0
  2026-12-19 NBA total      127 6 121 0 0 0 6
  2026-12-19 NFL spread     2 2 0 0 0 0 2
  2026-12-19 NHL moneyline  8 0 8 0 0 0 0
  2026-12-19 NHL spread     4 0 4 0 0 0 0
  2026-12-19 NHL total      41 0 41 0 0 0 0
  2026-12-20 NBA spread     155 0 155 0 0 0 0
  2026-12-20 NBA team_total 1 0 1 0 0 0 0
  2026-12-20 NBA total      216 0 216 0 0 0 0
  2026-12-20 NFL spread     11 11 0 0 0 0 11
  2026-12-20 NHL moneyline  4 1 3 0 0 0 1
  2026-12-20 NHL total      28 2 26 0 0 0 2
  2026-12-21 NBA spread     227 0 227 0 0 0 0
  2026-12-21 NBA team_total 1 0 1 0 0 0 0
  2026-12-21 NBA total      220 1 219 0 0 0 1
  2026-12-21 NHL moneyline  12 0 12 0 0 0 0
  2026-12-21 NHL spread     3 0 3 0 0 0 0
  2026-12-21 NHL total      38 0 38 0 0 0 0
  2026-12-22 NBA spread     86 7 79 0 0 0 7
  2026-12-22 NBA total      115 7 108 0 0 0 7
  2026-12-22 NFL spread     1 1 0 0 0 0 1
  2026-12-22 NHL moneyline  15 0 15 0 0 0 0
  2026-12-22 NHL spread     7 0 7 0 0 0 0
  2026-12-22 NHL total      42 0 42 0 0 0 0
  2026-12-23 NBA spread     149 0 149 0 0 0 0
  2026-12-23 NBA total      187 0 187 0 0 0 0
  2026-12-23 NHL moneyline  4 0 4 0 0 0 0

PER DAY x SPORT x FAMILY x ARM x PLACEMENT (non-fill distance from own touch | cancel delay buckets)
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
  12-09 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-09 NBA total MODEL_FADE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:24 (65,120]s:1
  12-09 NHL moneyline MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-09 NHL moneyline RIDE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-09 NHL spread FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-09 NHL spread MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-09 NHL spread MOMENTUM rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:5 (65,120]s:2
  12-09 NHL total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (65,120]s:1
  12-09 NHL total FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-09 NHL total MODEL_FADE rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:22
  12-09 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-09 NHL total RIDE rest_touch  32 0 32 0 0 0  | <=0c:32 | (30,65]s:29 (65,120]s:3
  12-10 NBA spread FADE rest_inside  9 1 8 0 0 0  | (0,1]c:8 | (30,65]s:8
  12-10 NBA spread FADE rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:17 (65,120]s:1
  12-10 NBA spread MODEL_FADE rest_touch  26 0 26 0 0 0  | <=0c:26 | (30,65]s:26
  12-10 NBA spread MOMENTUM rest_touch  43 0 43 0 0 0  | <=0c:43 | (30,65]s:43
  12-10 NBA team_total FADE rest_inside  16 0 16 0 0 0  | (0,1]c:16 | (30,65]s:16
  12-10 NBA team_total FADE rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:21 (65,120]s:1
  12-10 NBA team_total MOMENTUM rest_touch  61 0 61 0 0 0  | <=0c:61 | (30,65]s:60 >120s:1
  12-10 NBA team_total RIDE rest_touch  45 0 45 0 0 0  | <=0c:45 | (30,65]s:44 (65,120]s:1
  12-10 NBA total FADE rest_inside  4 0 4 0 0 0  | (0,1]c:4 | (30,65]s:4
  12-10 NBA total FADE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-10 NBA total MODEL_FADE rest_touch  172 0 172 0 0 0  | <=0c:172 | (30,65]s:172
  12-10 NBA total MOMENTUM rest_touch  40 0 40 0 0 0  | <=0c:40 | (30,65]s:40
  12-10 NBA total RIDE rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-10 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-10 NHL moneyline RIDE rest_touch  21 1 20 0 0 0  | <=0c:20 | (30,65]s:20
  12-10 NHL spread FADE rest_touch  4 0 3 1 0 0  | <=0c:4 | (30,65]s:3 (65,120]s:1
  12-10 NHL spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-10 NHL spread MOMENTUM rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:15
  12-10 NHL spread RIDE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-10 NHL total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-10 NHL total FADE rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:16
  12-10 NHL total MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-10 NHL total MOMENTUM rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-10 NHL total RIDE rest_touch  70 1 67 2 0 0  | <=0c:69 | (30,65]s:64 (65,120]s:5
  12-11 NBA spread FADE rest_inside  20 0 20 0 0 0  | (0,1]c:20 | (30,65]s:19 (65,120]s:1
  12-11 NBA spread FADE rest_touch  49 0 49 0 0 0  | <=0c:49 | (30,65]s:49
  12-11 NBA spread MODEL_FADE rest_touch  28 0 28 0 0 0  | <=0c:28 | (30,65]s:27 >120s:1
  12-11 NBA spread MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-11 NBA team_total MODEL_FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:6 (65,120]s:2
  12-11 NBA team_total MOMENTUM rest_touch  29 0 29 0 0 0  | <=0c:29 | (30,65]s:26 (65,120]s:3
  12-11 NBA team_total RIDE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-11 NBA total MOMENTUM rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-11 NBA total RIDE rest_touch  13 0 13 0 0 0  | <=0c:13 | (30,65]s:13
  12-11 NHL moneyline MODEL_FADE rest_touch  5 1 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-11 NHL moneyline RIDE rest_touch  7 1 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-11 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-11 NHL spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-11 NHL spread MOMENTUM rest_touch  6 1 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-11 NHL spread RIDE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-11 NHL total FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-11 NHL total MODEL_FADE rest_touch  14 0 14 0 0 0  | <=0c:14 | (30,65]s:12 (65,120]s:2
  12-11 NHL total MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:3 (65,120]s:1
  12-11 NHL total RIDE rest_touch  59 0 59 0 0 0  | <=0c:59 | (30,65]s:59
  12-12 NBA spread FADE rest_inside  10 0 10 0 0 0  | (0,1]c:10 | (30,65]s:10
  12-12 NBA spread FADE rest_touch  34 0 34 0 0 0  | <=0c:34 | (30,65]s:34
  12-12 NBA spread MODEL_FADE rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-12 NBA spread MOMENTUM rest_touch  63 0 63 0 0 0  | <=0c:63 | (30,65]s:62 (65,120]s:1
  12-12 NBA spread RIDE rest_touch  50 0 50 0 0 0  | <=0c:50 | (30,65]s:50
  12-12 NBA team_total FADE rest_inside  8 0 8 0 0 0  | (0,1]c:5 (1,2]c:1 (2,5]c:2 | (30,65]s:8
  12-12 NBA team_total FADE rest_touch  33 0 33 0 0 0  | <=0c:33 | (30,65]s:32 (65,120]s:1
  12-12 NBA team_total MOMENTUM rest_touch  28 0 28 0 0 0  | <=0c:28 | (30,65]s:27 (65,120]s:1
  12-12 NBA team_total RIDE rest_touch  27 0 27 0 0 0  | <=0c:27 | (30,65]s:26 (65,120]s:1
  12-12 NBA total FADE rest_inside  3 0 3 0 0 0  | (0,1]c:3 | (30,65]s:3
  12-12 NBA total FADE rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  12-12 NBA total MODEL_FADE rest_touch  94 0 94 0 0 0  | <=0c:94 | (30,65]s:94
  12-12 NBA total MOMENTUM rest_touch  21 0 21 0 0 0  | <=0c:21 | (30,65]s:21
  12-12 NBA total RIDE rest_touch  10 0 10 0 0 0  | <=0c:10 | (30,65]s:9 >120s:1
  12-12 NHL moneyline MODEL_FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-12 NHL moneyline RIDE rest_touch  21 1 20 0 0 0  | <=0c:20 | (30,65]s:20
  12-12 NHL spread FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-12 NHL spread MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:1 (65,120]s:1
  12-12 NHL spread MOMENTUM rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:21 (65,120]s:1
  12-12 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-12 NHL total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-12 NHL total FADE rest_touch  11 1 10 0 0 0  | <=0c:10 | (30,65]s:10
  12-12 NHL total MODEL_FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:2 (65,120]s:1
  12-12 NHL total MOMENTUM rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-12 NHL total RIDE rest_touch  57 1 56 0 0 0  | <=0c:56 | (30,65]s:53 (65,120]s:3
  12-13 NBA spread FADE rest_inside  12 3 9 0 0 0  | (0,1]c:9 | (30,65]s:9
  12-13 NBA spread FADE rest_touch  70 0 70 0 0 0  | <=0c:70 | (30,65]s:69 (65,120]s:1
  12-13 NBA spread MODEL_FADE rest_touch  63 0 63 0 0 0  | <=0c:63 | (30,65]s:63
  12-13 NBA spread MOMENTUM rest_touch  42 0 42 0 0 0  | <=0c:42 | (30,65]s:42
  12-13 NBA team_total FADE rest_inside  15 0 15 0 0 0  | (0,1]c:13 (1,2]c:2 | (30,65]s:15
  12-13 NBA team_total FADE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-13 NBA team_total MODEL_FADE rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:11 (65,120]s:4
  12-13 NBA team_total MOMENTUM rest_touch  83 0 83 0 0 0  | <=0c:83 | (30,65]s:75 (65,120]s:8
  12-13 NBA team_total RIDE rest_touch  54 0 54 0 0 0  | <=0c:54 | (30,65]s:48 (65,120]s:6
  12-13 NBA total FADE rest_inside  3 0 3 0 0 0  | (0,1]c:3 | (30,65]s:3
  12-13 NBA total FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-13 NBA total MODEL_FADE rest_touch  117 1 116 0 0 0  | <=0c:116 | (30,65]s:116
  12-13 NBA total MOMENTUM rest_touch  54 0 54 0 0 0  | <=0c:54 | (30,65]s:54
  12-13 NBA total RIDE rest_touch  13 0 13 0 0 0  | <=0c:13 | (30,65]s:13
  12-13 NFL spread RIDE earned_leaf_taker  12 12 0 0 0 0
  12-13 NHL moneyline MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-13 NHL moneyline RIDE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-13 NHL spread FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-13 NHL spread MODEL_FADE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-13 NHL spread MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-13 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-13 NHL total FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-13 NHL total MODEL_FADE rest_touch  7 0 6 1 0 0  | <=0c:7 | (30,65]s:5 (65,120]s:2
  12-13 NHL total RIDE rest_touch  29 0 29 0 0 0  | <=0c:29 | (30,65]s:25 (65,120]s:4
  12-14 NBA spread FADE rest_inside  11 1 10 0 0 0  | (0,1]c:10 | (30,65]s:10
  12-14 NBA spread FADE rest_touch  50 0 50 0 0 0  | <=0c:50 | (30,65]s:49 (65,120]s:1
  12-14 NBA spread MODEL_FADE rest_touch  70 0 70 0 0 0  | <=0c:70 | (30,65]s:70
  12-14 NBA spread MOMENTUM rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:18
  12-14 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-14 NBA team_total FADE rest_inside  4 0 4 0 0 0  | (0,1]c:4 | (30,65]s:4
  12-14 NBA team_total FADE rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:17 (65,120]s:1
  12-14 NBA team_total MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-14 NBA team_total MOMENTUM rest_touch  28 0 28 0 0 0  | <=0c:28 | (30,65]s:28
  12-14 NBA team_total RIDE rest_touch  32 0 32 0 0 0  | <=0c:32 | (30,65]s:32
  12-14 NBA total MODEL_FADE rest_touch  149 0 149 0 0 0  | <=0c:149 | (30,65]s:149
  12-14 NBA total MOMENTUM rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-14 NBA total RIDE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:5 (65,120]s:1
  12-14 NFL spread RIDE earned_leaf_taker  1 1 0 0 0 0
  12-14 NHL moneyline MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-14 NHL moneyline RIDE rest_touch  8 1 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-14 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-14 NHL spread MOMENTUM rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:7
  12-14 NHL spread RIDE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-14 NHL total FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-14 NHL total MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-14 NHL total RIDE rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:22
  12-15 NBA spread FADE rest_inside  10 3 7 0 0 0  | (0,1]c:7 | (30,65]s:7
  12-15 NBA spread FADE rest_touch  36 0 36 0 0 0  | <=0c:36 | (30,65]s:36
  12-15 NBA spread MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-15 NBA spread MOMENTUM rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:18
  12-15 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-15 NBA team_total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-15 NBA team_total FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:10 (65,120]s:1
  12-15 NBA team_total MOMENTUM rest_touch  47 0 47 0 0 0  | <=0c:47 | (30,65]s:44 (65,120]s:3
  12-15 NBA team_total RIDE rest_touch  13 0 13 0 0 0  | <=0c:13 | (30,65]s:12 (65,120]s:1
  12-15 NBA total FADE rest_inside  1 1 0 0 0 0
  12-15 NBA total FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-15 NBA total MODEL_FADE rest_touch  32 1 31 0 0 0  | <=0c:31 | (30,65]s:31
  12-15 NBA total MOMENTUM rest_touch  56 1 55 0 0 0  | <=0c:55 | (30,65]s:54 (65,120]s:1
  12-15 NFL spread RIDE earned_leaf_taker  1 1 0 0 0 0
  12-15 NHL moneyline MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-15 NHL moneyline RIDE rest_touch  19 0 19 0 0 0  | <=0c:19 | (30,65]s:19
  12-15 NHL spread FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-15 NHL spread MODEL_FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-15 NHL spread MOMENTUM rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:22
  12-15 NHL spread RIDE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-15 NHL total FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-15 NHL total MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-15 NHL total MOMENTUM rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-15 NHL total RIDE rest_touch  90 0 90 0 0 0  | <=0c:90 | (30,65]s:88 (65,120]s:2
  12-16 NBA spread FADE rest_inside  11 0 11 0 0 0  | (0,1]c:11 | (30,65]s:11
  12-16 NBA spread FADE rest_touch  35 0 35 0 0 0  | <=0c:35 | (30,65]s:35
  12-16 NBA spread MODEL_FADE rest_touch  65 2 63 0 0 0  | <=0c:63 | (30,65]s:62 >120s:1
  12-16 NBA spread MOMENTUM rest_touch  42 0 42 0 0 0  | <=0c:42 | (30,65]s:42
  12-16 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-16 NBA team_total FADE rest_inside  7 0 7 0 0 0  | (0,1]c:7 | (30,65]s:7
  12-16 NBA team_total FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-16 NBA team_total MOMENTUM rest_touch  18 0 18 0 0 0  | <=0c:18 | (30,65]s:17 (65,120]s:1
  12-16 NBA team_total RIDE rest_touch  15 0 15 0 0 0  | <=0c:15 | (30,65]s:13 (65,120]s:2
  12-16 NBA total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-16 NBA total FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-16 NBA total MODEL_FADE rest_touch  196 0 196 0 0 0  | <=0c:196 | (30,65]s:196
  12-16 NBA total MOMENTUM rest_touch  40 0 40 0 0 0  | <=0c:40 | (30,65]s:40
  12-16 NBA total RIDE rest_touch  17 0 17 0 0 0  | <=0c:17 | (30,65]s:17
  12-16 NHL moneyline RIDE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-16 NHL spread FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-16 NHL spread MODEL_FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-16 NHL spread MOMENTUM rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-16 NHL spread RIDE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-16 NHL total FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-16 NHL total MODEL_FADE rest_touch  20 0 20 0 0 0  | <=0c:20 | (30,65]s:18 (65,120]s:2
  12-16 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-16 NHL total RIDE rest_touch  45 0 45 0 0 0  | <=0c:45 | (30,65]s:42 (65,120]s:3
  12-17 NBA spread FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-17 NBA spread FADE rest_touch  26 0 26 0 0 0  | <=0c:26 | (30,65]s:26
  12-17 NBA spread MODEL_FADE rest_touch  31 0 31 0 0 0  | <=0c:31 | (30,65]s:31
  12-17 NBA spread MOMENTUM rest_touch  52 0 52 0 0 0  | <=0c:52 | (30,65]s:52
  12-17 NBA team_total MODEL_FADE rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:4 (65,120]s:2
  12-17 NBA team_total MOMENTUM rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:23 (65,120]s:2
  12-17 NBA team_total RIDE rest_touch  7 0 7 0 0 0  | <=0c:7 | (30,65]s:6 (65,120]s:1
  12-17 NBA total FADE rest_inside  3 0 3 0 0 0  | (0,1]c:3 | (30,65]s:3
  12-17 NBA total FADE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-17 NBA total MODEL_FADE rest_touch  65 2 63 0 0 0  | <=0c:63 | (30,65]s:62 (65,120]s:1
  12-17 NBA total MOMENTUM rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-17 NBA total RIDE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-17 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-17 NHL moneyline RIDE rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  12-17 NHL spread FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-17 NHL spread MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-17 NHL spread MOMENTUM rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-17 NHL spread RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-17 NHL total FADE rest_inside  4 0 4 0 0 0  | (0,1]c:4 | (30,65]s:4
  12-17 NHL total FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-17 NHL total MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-17 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-17 NHL total RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-18 NBA spread FADE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-18 NBA spread MODEL_FADE rest_touch  49 0 49 0 0 0  | <=0c:49 | (30,65]s:49
  12-18 NBA spread MOMENTUM rest_touch  60 0 60 0 0 0  | <=0c:60 | (30,65]s:60
  12-18 NBA total FADE rest_inside  5 0 5 0 0 0  | (0,1]c:5 | (30,65]s:5
  12-18 NBA total FADE rest_touch  26 0 26 0 0 0  | <=0c:26 | (30,65]s:26
  12-18 NBA total MODEL_FADE rest_touch  171 0 171 0 0 0  | <=0c:171 | (30,65]s:170 (65,120]s:1
  12-18 NBA total MOMENTUM rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  12-18 NBA total RIDE rest_touch  13 0 13 0 0 0  | <=0c:13 | (30,65]s:13
  12-18 NFL spread RIDE earned_leaf_taker  3 3 0 0 0 0
  12-18 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-18 NHL moneyline RIDE rest_touch  9 0 9 0 0 0  | <=0c:9 | (30,65]s:9
  12-18 NHL spread FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-18 NHL spread MOMENTUM rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-18 NHL total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-18 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-18 NHL total RIDE rest_touch  14 0 14 0 0 0  | <=0c:14 | (30,65]s:14
  12-19 NBA spread FADE rest_inside  14 2 12 0 0 0  | (0,1]c:12 | (30,65]s:12
  12-19 NBA spread FADE rest_touch  47 3 44 0 0 0  | <=0c:44 | (30,65]s:44
  12-19 NBA spread MODEL_FADE rest_touch  13 2 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-19 NBA spread MOMENTUM rest_touch  66 0 66 0 0 0  | <=0c:66 | (30,65]s:66
  12-19 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-19 NBA team_total RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-19 NBA total FADE rest_inside  6 0 6 0 0 0  | (0,1]c:6 | (30,65]s:6
  12-19 NBA total FADE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-19 NBA total MODEL_FADE rest_touch  57 0 57 0 0 0  | <=0c:57 | (30,65]s:56 (65,120]s:1
  12-19 NBA total MOMENTUM rest_touch  43 6 37 0 0 0  | <=0c:37 | (30,65]s:37
  12-19 NBA total RIDE rest_touch  16 0 16 0 0 0  | <=0c:16 | (30,65]s:16
  12-19 NFL spread RIDE earned_leaf_taker  2 2 0 0 0 0
  12-19 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-19 NHL moneyline RIDE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-19 NHL spread MOMENTUM rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-19 NHL total FADE rest_inside  6 0 6 0 0 0  | (0,1]c:4 (1,2]c:2 | (30,65]s:6
  12-19 NHL total FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-19 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-19 NHL total RIDE rest_touch  33 0 33 0 0 0  | <=0c:33 | (30,65]s:31 (65,120]s:2
  12-20 NBA spread FADE rest_inside  12 0 12 0 0 0  | (0,1]c:11 (1,2]c:1 | (30,65]s:12
  12-20 NBA spread FADE rest_touch  46 0 46 0 0 0  | <=0c:46 | (30,65]s:46
  12-20 NBA spread MOMENTUM rest_touch  97 0 97 0 0 0  | <=0c:97 | (30,65]s:96 (65,120]s:1
  12-20 NBA team_total RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-20 NBA total FADE rest_inside  5 0 5 0 0 0  | (0,1]c:5 | (30,65]s:4 (65,120]s:1
  12-20 NBA total FADE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-20 NBA total MODEL_FADE rest_touch  130 0 130 0 0 0  | <=0c:130 | (30,65]s:129 (65,120]s:1
  12-20 NBA total MOMENTUM rest_touch  22 0 22 0 0 0  | <=0c:22 | (30,65]s:22
  12-20 NBA total RIDE rest_touch  34 0 34 0 0 0  | <=0c:34 | (30,65]s:34
  12-20 NFL spread RIDE earned_leaf_taker  11 11 0 0 0 0
  12-20 NHL moneyline MODEL_FADE rest_touch  4 1 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-20 NHL total FADE rest_inside  1 0 1 0 0 0  | (1,2]c:1 | (30,65]s:1
  12-20 NHL total FADE rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-20 NHL total MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (65,120]s:1
  12-20 NHL total RIDE rest_touch  23 2 21 0 0 0  | <=0c:21 | (30,65]s:19 (65,120]s:2
  12-21 NBA spread FADE rest_inside  8 0 8 0 0 0  | (0,1]c:8 | (30,65]s:8
  12-21 NBA spread FADE rest_touch  74 0 74 0 0 0  | <=0c:74 | (30,65]s:73 >120s:1
  12-21 NBA spread MODEL_FADE rest_touch  12 0 12 0 0 0  | <=0c:12 | (30,65]s:12
  12-21 NBA spread MOMENTUM rest_touch  83 0 83 0 0 0  | <=0c:83 | (30,65]s:82 (65,120]s:1
  12-21 NBA spread RIDE rest_touch  50 0 50 0 0 0  | <=0c:50 | (30,65]s:50
  12-21 NBA team_total RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-21 NBA total FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-21 NBA total FADE rest_touch  65 0 65 0 0 0  | <=0c:65 | (30,65]s:64 (65,120]s:1
  12-21 NBA total MODEL_FADE rest_touch  109 0 109 0 0 0  | <=0c:109 | (30,65]s:109
  12-21 NBA total MOMENTUM rest_touch  26 1 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-21 NBA total RIDE rest_touch  19 0 19 0 0 0  | <=0c:19 | (30,65]s:19
  12-21 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-21 NHL moneyline RIDE rest_touch  8 0 8 0 0 0  | <=0c:8 | (30,65]s:8
  12-21 NHL spread MODEL_FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-21 NHL spread MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-21 NHL total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-21 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-21 NHL total RIDE rest_touch  35 0 35 0 0 0  | <=0c:35 | (30,65]s:32 (65,120]s:3
  12-22 NBA spread FADE rest_touch  29 6 23 0 0 0  | <=0c:23 | (30,65]s:22 (65,120]s:1
  12-22 NBA spread MOMENTUM rest_touch  32 1 31 0 0 0  | <=0c:31 | (30,65]s:31
  12-22 NBA spread RIDE rest_touch  25 0 25 0 0 0  | <=0c:25 | (30,65]s:25
  12-22 NBA total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-22 NBA total FADE rest_touch  13 2 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-22 NBA total MODEL_FADE rest_touch  75 5 70 0 0 0  | <=0c:70 | (30,65]s:69 (65,120]s:1
  12-22 NBA total MOMENTUM rest_touch  20 0 20 0 0 0  | <=0c:20 | (30,65]s:20
  12-22 NBA total RIDE rest_touch  5 0 5 0 0 0  | <=0c:5 | (30,65]s:5
  12-22 NFL spread RIDE earned_leaf_taker  1 1 0 0 0 0
  12-22 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-22 NHL moneyline RIDE rest_touch  11 0 11 0 0 0  | <=0c:11 | (30,65]s:11
  12-22 NHL spread FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-22 NHL spread FADE rest_touch  2 0 2 0 0 0  | <=0c:2 | (30,65]s:2
  12-22 NHL spread MODEL_FADE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-22 NHL spread MOMENTUM rest_touch  3 0 3 0 0 0  | <=0c:3 | (30,65]s:3
  12-22 NHL total FADE rest_inside  3 0 3 0 0 0  | (0,1]c:3 | (30,65]s:3
  12-22 NHL total FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4
  12-22 NHL total MOMENTUM rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-22 NHL total RIDE rest_touch  34 0 34 0 0 0  | <=0c:34 | (30,65]s:34
  12-23 NBA spread FADE rest_inside  1 0 1 0 0 0  | (0,1]c:1 | (30,65]s:1
  12-23 NBA spread FADE rest_touch  19 0 19 0 0 0  | <=0c:19 | (30,65]s:19
  12-23 NBA spread MODEL_FADE rest_touch  73 0 73 0 0 0  | <=0c:73 | (30,65]s:73
  12-23 NBA spread MOMENTUM rest_touch  6 0 6 0 0 0  | <=0c:6 | (30,65]s:6
  12-23 NBA spread RIDE rest_touch  50 0 50 0 0 0  | <=0c:50 | (30,65]s:50
  12-23 NBA total FADE rest_inside  2 0 2 0 0 0  | (0,1]c:2 | (30,65]s:2
  12-23 NBA total FADE rest_touch  13 0 13 0 0 0  | <=0c:13 | (30,65]s:12 (65,120]s:1
  12-23 NBA total MODEL_FADE rest_touch  157 0 157 0 0 0  | <=0c:157 | (30,65]s:157
  12-23 NBA total MOMENTUM rest_touch  14 0 14 0 0 0  | <=0c:14 | (30,65]s:13 (65,120]s:1
  12-23 NBA total RIDE rest_touch  1 0 1 0 0 0  | <=0c:1 | (30,65]s:1
  12-23 NHL moneyline MODEL_FADE rest_touch  4 0 4 0 0 0  | <=0c:4 | (30,65]s:4

peak RSS 54 MB

```
