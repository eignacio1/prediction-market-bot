# Box task `pot_of_gold_rfq_answers_read` — 20261222T043724Z_pot_of_gold_rfq_answers_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T043724Z_pot_of_gold_rfq_answers_read.toml`
- note: SW-11: Wave 166/167 box steps, one per push
- ran: 2026-12-22T04:37:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/pot_of_gold_rfq_answers_read.py`

```
[mem-wait] waited 0s; MemAvailable=618MB floor=250MB max_wait=40s
RFQ answers since 2026-11-25T04:04:18.361152+00:00 (last 2026-12-21T18:27:52.457263+00:00); ledger /opt/prediction-market-bot/exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl
day         sent answered rate  no_quote not_listed failed  lat_med lat_p90 lat_max  yes_px  eng_p  yes-eng yes-prod overround
2026-11-25    12        3  0.25         0          0      0      9.0     9.1     9.1    0.45  0.349   0.101   0.1022      1.0
2026-11-26     3        3   1.0         0          0      0      1.1     4.6     4.6   0.514 0.4788  0.0445   0.0447      1.0
2026-11-29    12       12   1.0         0          0      0      5.4     7.2     7.6    0.45 0.2333   0.227   0.2189      1.0
2026-11-30    12       12   1.0         0          0      0      8.9    10.5    10.8    0.45  0.135  0.3565   0.3581      1.0
2026-12-01    12       12   1.0         0          0      0      6.4     6.7     6.7    0.45 0.2607  0.2123   0.2065      1.0
2026-12-02     0        0  None         0          0      0     None    None    None    None   None    None     None     None
2026-12-03     0        0  None         0          0      0     None    None    None    None   None    None     None     None
2026-12-04    12        8 0.667         4          0      0     14.6    19.6    20.0    0.45 0.0892  0.3608   0.3734      1.0
2026-12-05     0        0  None         0         12      0     None    None    None    None   None    None     None     None
2026-12-06    12       12   1.0         0          0      0      3.5     4.5     4.6    0.45 0.2285  0.2055   0.1995      1.0
2026-12-07    12       11 0.917         1          0      0      5.9     6.9     7.0    0.45 0.1338  0.3163   0.3098      1.0
2026-12-08    12       12   1.0         0          0      0      4.9     6.6     7.1    0.45 0.1015  0.3518   0.3501      1.0
2026-12-09     8        7 0.875         1          0      0      1.9     2.7     4.7    0.45  0.462  -0.012   0.0435      1.0
2026-12-10    12       12   1.0         0          0      0      6.1     7.3     9.8    0.45 0.2253  0.1527   0.1646      1.0
2026-12-11    12       12   1.0         0          0      0      3.5     3.7     3.8    0.45 0.1963  0.2562   0.2582      1.0
2026-12-12    12       12   1.0         0          0      0      4.5     6.2     6.2    0.45 0.3013  0.1803   0.1765      1.0
2026-12-13    12       12   1.0         0          0      0      6.0     7.8     7.9    0.45 0.2645  0.1935   0.1991      1.0
2026-12-14     8        7 0.875         1          4      0      2.5     3.7     4.3    0.45 0.6512 -0.1818  -0.1796      1.0
2026-12-15    12       12   1.0         0          0      0      7.1     8.3     8.6    0.45 0.2637  0.1863   0.2014      1.0
2026-12-16    12       12   1.0         0          0      0      4.9     6.7    22.2    0.45 0.3837  0.0615   0.0631      1.0
2026-12-17    12       12   1.0         0          0      0      3.5     4.6     4.9    0.45 0.2908  0.1593   0.1706      1.0
2026-12-18    12       12   1.0         0          0      0      5.9     7.9     9.5    0.45 0.1968  0.1113   0.1076      1.0
2026-12-19    12       10 0.833         2          0      0      4.8     5.6     5.9    0.45 0.3073  0.1427   0.1882      1.0
2026-12-20    12       12   1.0         0          0      0      5.4     6.2     6.5    0.45 0.0757  0.3275   0.3196      1.0
2026-12-21    12       12   1.0         0          0      0      4.6     6.0     6.5    0.45 0.1492  0.1913   0.1992      1.0
POT_OF_GOLD_RFQ_ANSWERS_JSON {"answer_rate": 0.927, "answered": 229, "lat_med_s": 4.9, "lat_p90_s": 7.9, "nights": 25, "no_quote": 9, "not_listed": 16, "overround_med": 1.0, "rfq_failed": 0, "sent": 247, "yes_minus_engine_med": 0.1935, "yes_minus_product_med": 0.1974}
peak_rss_mb=16.9

```
