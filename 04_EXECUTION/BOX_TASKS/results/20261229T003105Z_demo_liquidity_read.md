# Box task `demo_liquidity_read` — 20261229T003105Z_demo_liquidity_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T003105Z_demo_liquidity_read.toml`
- note: error text from the demo exchange, live
- ran: 2026-12-29T00:31:57Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_liquidity_read.py`

```
[mem-wait] waited 0s; MemAvailable=551MB floor=250MB max_wait=40s
demo liquidity read 2026-12-29T00:31:52Z  crossing days 2026-11-25..2026-12-08  tape days 2026-11-25..2026-12-02
orders in window 5721  tickers ever traded 14135  fills pull {'n_total': 0, 'pages': 0, 'complete': False, 'error': '{\'error\': \'HTTP 410\', \'body\': \'{"error":{"code":"read_endpoint_moved","message":"Use https://external-api-read.demo.kalshi.co with the same request path."}}\'}'}
demo = DEMO base URL, authenticated GETs. production = separate exchange, COUNTERFACTUAL (GG-527), in no E1-E3 row.

CROSSING (our price = the PRODUCTION touch at submit; fills from the demo endpoint; cents, own side)
day         orders at_prod_bid fills taker improved% impr_med ask-fill_med bid-fill_med fill_n_med  fill bands (taker fills)
2026-11-25     153        144     0     0        -     None         None         None        None  
2026-11-26      51         49     0     0        -     None         None         None        None  
2026-11-27      43         43     0     0        -     None         None         None        None  
2026-11-28      99         98     0     0        -     None         None         None        None  
2026-11-29     955        912     0     0        -     None         None         None        None  
2026-11-30     582        558     0     0        -     None         None         None        None  
2026-12-01     657        608     0     0        -     None         None         None        None  
2026-12-02     925        824     0     0        -     None         None         None        None  
2026-12-03     492        464     0     0        -     None         None         None        None  
2026-12-04     285        260     0     0        -     None         None         None        None  
2026-12-05     415        390     0     0        -     None         None         None        None  
2026-12-06     504        475     0     0        -     None         None         None        None  
2026-12-07     455        432     0     0        -     None         None         None        None  
2026-12-08     105        105     0     0        -     None         None         None        None  

SNAPSHOT NOW (authenticated demo order books; 'new' = listed after 2026-12-02; production comparison is counterfactual)
cell               listed sampled read two_sided empty/1side spread bid_sz ask_sz depth_yes3 depth_no3 | vs_prod crossable_yes crossable_no
never_old               0       0    0         0          0   None   None   None       None      None |       0             0            0
never_new               0       0    0         0          0   None   None   None       None      None |       0             0            0
traded_old              0       0    0         0          0   None   None   None       None      None |       0             0            0
traded_new              0       0    0         0          0   None   None   None       None      None |       0             0            0
unknown_open_time       0       0    0         0          0   None   None   None       None      None |       0             0            0

TAPE traded heavily (demo prints, all participants): tickers 40 read 0 failed 40 with a print 0
day         tickers_printing prints contracts size_med extreme(<=5|>=95)
2026-11-25                 0      0         0     None             None
2026-11-26                 0      0         0     None             None
2026-11-27                 0      0         0     None             None
2026-11-28                 0      0         0     None             None
2026-11-29                 0      0         0     None             None
2026-11-30                 0      0         0     None             None
2026-12-01                 0      0         0     None             None
2026-12-02                 0      0         0     None             None

TAPE same-family tickers we NEVER traded (0 listed; sample): tickers 0 read 0 failed 0 with a print 0
day         tickers_printing prints contracts size_med extreme(<=5|>=95)
2026-11-25                 0      0         0     None             None
2026-11-26                 0      0         0     None             None
2026-11-27                 0      0         0     None             None
2026-11-28                 0      0         0     None             None
2026-11-29                 0      0         0     None             None
2026-11-30                 0      0         0     None             None
2026-12-01                 0      0         0     None             None
2026-12-02                 0      0         0     None             None

demo calls: {'list_failed': 12, 'last_error': '{\'error\': \'HTTP 410\', \'body\': \'{"error":{"code":"read_endpoint_moved","message":"Use https://external-api-read.demo.kals', 'failed': 40}
production calls: {}
Not answerable from the API: who posted the liquidity, and how long an order had rested. Sizes and price bands are inference only.

peak RSS 53 MB

```
