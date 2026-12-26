# Box task `board_ledger_settle_run` — 20261226T082004Z_board_ledger_settle_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T082004Z_board_ledger_settle_run.toml`
- note: W183.4: settle every unsealed shared-game row
- ran: 2026-12-26T08:27:26Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_ledger_settle.py --run`

```
[mem-wait] waited 0s; MemAvailable=532MB floor=250MB max_wait=40s
{
 "event": "BOARD_LEDGER_SETTLE",
 "ledger": "/opt/prediction-market-bot/exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl",
 "newly_settled": 4787,
 "already_settled": 0,
 "unsettled": 0,
 "not_started": 2323,
 "sealed": 2616,
 "api_calls": 2533,
 "call_cap_hits": 0
}

```
