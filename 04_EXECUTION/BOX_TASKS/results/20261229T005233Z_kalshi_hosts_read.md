# Box task `kalshi_hosts_read` — 20261229T005233Z_kalshi_hosts_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T005233Z_kalshi_hosts_read.toml`
- note: GG-2206: production reads moved
- ran: 2026-12-29T00:53:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/kalshi_hosts_read.py`

```
[mem-wait] waited 0s; MemAvailable=432MB floor=250MB max_wait=40s
demo trading                         410 0.29s "{\"error\":{\"code\":\"read_endpoint_moved\",\"message\":\"Use https://external-api-read.demo.kalshi.co with the same request path.\"}}"
demo read            USED FOR READS  200 0.24s {"exchange_active": true, "exchange_index_statuses": [{"description": "Default", "exchange_active": true, "exchange_index": 0, "intra_exchange_transfers_active": true, "trading_active": true}, {"descr
production trading   USED FOR READS  200 0.06s {"exchange_active": true, "exchange_index_statuses": [{"description": "Default", "exchange_active": true, "exchange_index": 0, "intra_exchange_transfers_active": true, "trading_active": true}, {"descr
production read                      200 0.07s {"exchange_active": true, "exchange_index_statuses": [{"description": "Default", "exchange_active": true, "exchange_index": 0, "intra_exchange_transfers_active": true, "trading_active": true}, {"descr
production shared    USED FOR READS  200 0.04s {"exchange_active": true, "exchange_index_statuses": [{"description": "Default", "exchange_active": true, "exchange_index": 0, "intra_exchange_transfers_active": true, "trading_active": true}, {"descr
same market from each production address: KXNBAGAME-27JAN01LACTOR-TOR
  production trading   200 {'status': 'active', 'yes_bid_dollars': '0.5100', 'yes_ask_dollars': '0.7000', 'volume_fp': '0.00'}
  production read      200 {'status': 'active', 'yes_bid_dollars': '0.5100', 'yes_ask_dollars': '0.7000', 'volume_fp': '0.00'}
  production shared    200 {'status': 'active', 'yes_bid_dollars': '0.5100', 'yes_ask_dollars': '0.7000', 'volume_fp': '0.00'}

```
