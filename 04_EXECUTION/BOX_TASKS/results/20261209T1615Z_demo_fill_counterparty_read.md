# Box task `demo_fill_counterparty_read` — 20261209T1615Z_demo_fill_counterparty_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T1615Z_demo_fill_counterparty_read.toml`
- note: W154.1 refile: first run found no script (box not yet synced to main); read-only, one job alone
- ran: 2026-12-09T16:19:39Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_fill_counterparty_read.py`

```
[mem-wait] waited 0s; MemAvailable=394MB floor=250MB max_wait=40s
demo fill counterparty read 2026-12-09T16:16:19Z  days 2026-11-29..2026-12-08  arm orders in range 5375
demo fills endpoint: 49895 fills paged (50 pages), 49660 not arm orders; oldest 2026-05-19T01:09Z newest 2026-12-08T19:35Z complete=True
demo tape = DEMO base URL, authenticated GET /markets/trades. production = separate exchange, COUNTERFACTUAL (GG-527), in no E1-E3 row.

FILLS (our arm fills; taker = is_taker; fast = within 1 s of submit; other = non-arm fills on our tickers)
day         orders fills taker maker taker%  fast  lat_med_s  other_on_our_tickers
2026-11-29     955   116   115     1    99%   115       0.52  0
2026-11-30     582    17    16     1    94%    16        0.6  0
2026-12-01     657    77    50    27    65%    50       0.76  0
2026-12-02     925     8     4     4    50%     6       0.64  0
2026-12-03     492     4     3     1    75%     3       0.52  0
2026-12-04     285     1     1     0   100%     1       0.05  0
2026-12-05     415     0     0     0      -     0       None  0
2026-12-06     504     1     1     0   100%     1       0.15  0
2026-12-07     455     0     0     0      -     0       None  0
2026-12-08     105     1     1     0   100%     1       0.41  0

WINDOW (demo prints +-2 s of each fill)
day         fills checked print@price no_print taker_side_ok/bad self_cross(sub) self_live paired_own other_acct_opp prints_med
2026-11-29    116     116         116        0        116/0                0         0          0              0        1.0
2026-11-30     17      17          17        0         17/0                0         0          0              0        1.0
2026-12-01     77      77          77        0         77/0                0         0          0              0        1.2
2026-12-02      8       8           8        0          8/0                0         0          0              0        1.0
2026-12-03      4       4           4        0          4/0                0         0          0              0        1.0
2026-12-04      1       1           1        0          1/0                0         0          0              0        1.0
2026-12-05      0       0           0        0          0/0                0         0          0              0       None
2026-12-06      1       1           1        0          1/0                0         0          0              0        1.0
2026-12-07      0       0           0        0          0/0                0         0          0              0       None
2026-12-08      1       1           1        0          1/0                0         0          0              0        1.0
signature per fill: own_cross=0 other_account_order=0 external_print=225 no_print_at_price=0 no_tape=0  (fills not checked, budget/cap: 0)

FLOW (demo prints in our order windows, deterministic ticker sample; the same cap every day)
day         tickers(sampled/read/all) orders prints orders_with_print  share  filled filled_with_print
2026-11-29      60/60  /892             61      9                9    15%      9                 9
2026-11-30      60/60  /551             66      2                2     3%      2                 2
2026-12-01      60/60  /614             63     15                3     5%      3                 3
2026-12-02      60/60  /879             64      0                0     0%      0                 0
2026-12-03      60/60  /441             62     11                1     2%      1                 1
2026-12-04      60/60  /247             69      1                0     0%      0                 0
2026-12-05      60/60  /390             64      0                0     0%      0                 0
2026-12-06      60/60  /463             63      0                0     0%      0                 0
2026-12-07      60/60  /431             65      2                0     0%      0                 0
2026-12-08      60/60  /92              73      2                1     1%      1                 1

PRODUCTION context only (counterfactual; sample of our orders vs production tape in the same minute)
day         sampled ticker_on_prod print_in_minute  match%  gap_med_c gap_abs_med_c (n)
2026-11-29       12             12               1    100%        -2             2 (1)
2026-11-30       12             12               0    100%      None          None (0)
2026-12-01       12             12               0    100%      None          None (0)
2026-12-02       12             12               0    100%      None          None (0)
2026-12-03       12             12               1    100%         0             0 (1)
2026-12-04       12             12               0    100%      None          None (0)
2026-12-05       12             12               2    100%      -1.0           1.0 (2)
2026-12-06       12             12               1    100%         0             0 (1)
2026-12-07       12             12               0    100%      None          None (0)
2026-12-08       12             12               2    100%       0.0           0.0 (2)

demo tape calls: {'calls': 825}
production calls: {'calls': 120}
Not in the public API: the counterparty's identity. 'external_print' = a print at our price with no own-order signature; a demo market maker and real flow look the same there.

peak RSS 64 MB

```
