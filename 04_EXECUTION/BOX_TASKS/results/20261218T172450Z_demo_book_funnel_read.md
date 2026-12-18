# Box task `demo_book_funnel_read` — 20261218T172450Z_demo_book_funnel_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261218T172450Z_demo_book_funnel_read.toml`
- note: SW-11: first night under DEMO_BOOK_PRICING (counts only)
- ran: 2026-12-18T17:26:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/demo_book_funnel_read.py`

```
[mem-wait] waited 10s; MemAvailable=279MB floor=250MB max_wait=40s
demo book funnel 2026-12-18T17:25:28Z  flip (first demo-book row in the logs) 2026-12-17T06:11:46Z
COUNTS ONLY. Population = orders priced off the signed DEMO book (book_at_submit.book_source = demo). A night runs 04Z to 04Z and is labelled by its start date. No price, outcome, settlement or P&L is read. Fills are the venue's own rows joined on order_id.

FILLS PULL pages 1 rows 11 complete=True err=None  (a night before the oldest fill row is UNMEASURED, not zero)

NIGHT (04Z start)   orders refused | demo_book_empty read_failed | filled_orders fill_rows taker_rows taker_share
  2026-12-17     308     0 |    370      0 |    5     5    3  0.60
  2026-12-18     133     0 |     53      0 |    0     0    0    na

DBF_JSON: {"schema":"demo_book_funnel/1","read_utc":"2026-12-18T17:25:28Z","label":"COUNTS ONLY. Population = orders priced off the signed DEMO book (book_at_submit.book_source = demo). A night runs 04Z to 04Z and is labelled by its start date. No price, outcome, settlement or P&L is read. Fills are the venue's own rows joined on order_id.","flip_derived_utc":"2026-12-17T06:11:46Z","rows_classified":{"game_arms":864},"fills_pull":{"pages":1,"rows_seen":11,"complete":true,"error":null,"oldest":"2026-12-17T06:30:58Z"},"per_night":[{"night":"2026-12-17","orders":308,"refused":0,"demo_book_empty":370,"demo_book_read_failed":0,"filled_orders":5,"fill_rows":5,"taker_rows":3,"taker_share":0.6,"fills_per_order":0.016},{"night":"2026-12-18","orders":133,"refused":0,"demo_book_empty":53,"demo_book_read_failed":0,"filled_orders":0,"fill_rows":0,"taker_rows":0,"taker_share":null,"fills_per_order":0.0}],"per_night_log":[{"night":"2026-12-17","log":"game_arms","orders":308,"refused":0,"demo_book_empty":370,"demo_book_read_failed":0},{"night":"2026-12-18","log":"game_arms","orders":133,"refused":0,"demo_book_empty":53,"demo_book_read_failed":0}]}

```
