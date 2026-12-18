# Box task `demo_liquidity_read_tape_1208` — 20261217T042138Z_demo_liquidity_read_tape_1208

- request: `04_EXECUTION/BOX_TASKS/requests/20261217T042138Z_demo_liquidity_read_tape_1208.toml`
- note: SW-11 04Z: demo liquidity tape to 12-08
- ran: 2026-12-17T04:23:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_liquidity_read.py --tape-to 2026-12-08`

```
[mem-wait] waited 0s; MemAvailable=639MB floor=250MB max_wait=40s
demo liquidity read 2026-12-17T04:22:35Z  crossing days 2026-11-25..2026-12-08  tape days 2026-11-25..2026-12-08
orders in window 5721  tickers ever traded 11847  fills pull {'n_total': 49976, 'pages': 50, 'complete': True, 'error': None}
demo = DEMO base URL, authenticated GETs. production = separate exchange, COUNTERFACTUAL (GG-527), in no E1-E3 row.

CROSSING (our price = the PRODUCTION touch at submit; fills from the demo endpoint; cents, own side)
day         orders at_prod_bid fills taker improved% impr_med ask-fill_med bid-fill_med fill_n_med  fill bands (taker fills)
2026-11-25     153        144    16    15      38%      0.0          1.0          0.0         2.0  0-5:1 21-50:6 51-80:3 6-20:3 81-94:2
2026-11-26      51         49     1     1     100%        1            2            1         4.0  21-50:1
2026-11-27      43         43     1     1     100%        4            5            4         1.0  21-50:1
2026-11-28      99         98    10    10      50%      0.5          2.0          0.5         1.0  21-50:3 51-80:6 95-100:1
2026-11-29     955        912   116   115      67%      1.0          3.0          1.0         2.0  0-5:4 21-50:46 51-80:40 6-20:16 81-94:8 95-100:1
2026-11-30     582        558    17    16      29%        0            1            0         2.0  21-50:8 51-80:5 6-20:3
2026-12-01     657        608    77    50      36%        0            3            0        1.02  0-5:1 21-50:25 51-80:15 6-20:6 81-94:3
2026-12-02     925        824     8     4       0%      0.0          1.0         -0.5         7.0  21-50:3 51-80:1
2026-12-03     492        464     4     3      50%      0.5          1.5          0.5         1.0  21-50:1 51-80:2
2026-12-04     285        260     1     1     100%        1            2            1         1.0  51-80:1
2026-12-05     415        390     0     0        -     None         None         None        None  
2026-12-06     504        475     1     1       0%        0            1            0         1.0  51-80:1
2026-12-07     455        432     0     0        -     None         None         None        None  
2026-12-08     105        105     1     1       0%        0            1            0         1.0  51-80:1

SNAPSHOT NOW (authenticated demo order books; 'new' = listed after 2026-12-02; production comparison is counterfactual)
cell               listed sampled read two_sided empty/1side spread bid_sz ask_sz depth_yes3 depth_no3 | vs_prod crossable_yes crossable_no
never_old               2       2    2         0          2   None   None   None       None      None |       0             0            0
never_new            1126      25   25         8         17    1.0  297.2 291.77     875.31    981.46 |       4             0            0
traded_old              0       0    0         0          0   None   None   None       None      None |       0             0            0
traded_new            366      25   25        20          5    1.0 389.12 288.62      818.5   1289.91 |       8             2            1
unknown_open_time       0       0    0         0          0   None   None   None       None      None |       0             0            0

TAPE traded heavily (demo prints, all participants): tickers 40 read 40 failed 0 with a print 38
day         tickers_printing prints contracts size_med extreme(<=5|>=95)
2026-11-25                 0      0         0     None             None
2026-11-26                 0      0         0     None             None
2026-11-27                 0      0         0     None             None
2026-11-28                 0      0         0     None             None
2026-11-29                 0      0         0     None             None
2026-11-30                 0      0         0     None             None
2026-12-01                 0      0         0     None             None
2026-12-02                18   6107     35699     1.01             0.53
2026-12-03                24  14826     16241     1.02            0.343
2026-12-04                17  11223     13977     1.02            0.498
2026-12-05                11  18010     20640     1.03            0.295
2026-12-06                 1   2135      2435     1.05            0.184
2026-12-07                 0      0         0     None             None
2026-12-08                 0      0         0     None             None
our TAKER contracts / all print contracts per ticker: n 38 median 0.0 >=0.9: 0 <0.1: 38; tickers where we filled but the tape shows no print: 0

TAPE same-family tickers we NEVER traded (3310 listed; sample): tickers 40 read 40 failed 0 with a print 13
day         tickers_printing prints contracts size_med extreme(<=5|>=95)
2026-11-25                 0      0         0     None             None
2026-11-26                 1      3         8     1.94              0.0
2026-11-27                 0      0         0     None             None
2026-11-28                 3    526      2068     1.08            0.072
2026-11-29                 2    508      1094     1.03              0.0
2026-11-30                 0      0         0     None             None
2026-12-01                 0      0         0     None             None
2026-12-02                 3   2001      8412     1.04            0.123
2026-12-03                 2    192       194     0.99              1.0
2026-12-04                 2    957       981     0.97            0.568
2026-12-05                 1      2        20     10.0              0.0
2026-12-06                 2   1745      1750     0.99            0.622
2026-12-07                 2    571       574     0.99            0.622
2026-12-08                 2    473     13720     7.49            0.964

demo calls: {'list_calls': 16, 'book_calls': 52, 'calls': 115}
production calls: {'calls': 52}
Not answerable from the API: who posted the liquidity, and how long an order had rested. Sizes and price bands are inference only.

peak RSS 68 MB

```
