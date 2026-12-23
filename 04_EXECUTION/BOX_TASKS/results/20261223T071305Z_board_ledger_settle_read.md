# Box task `board_ledger_settle_read` — 20261223T071305Z_board_ledger_settle_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T071305Z_board_ledger_settle_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:13:37Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_ledger_settle.py --counts`

```
[mem-wait] waited 0s; MemAvailable=417MB floor=250MB max_wait=40s
{"error": "ledger_missing", "ledger": "/opt/prediction-market-bot/exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl"}

```
