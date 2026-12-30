# Box task `resting_forward_run` — 20261230T200614Z_resting_forward_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T200614Z_resting_forward_run.toml`
- note: first run, so the budget check sees a write
- ran: 2026-12-30T20:06:49Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/resting_forward.py --run`

```
[mem-wait] waited 0s; MemAvailable=616MB floor=250MB max_wait=40s
resting_forward: {'due': 0, 'scored': 0, 'void': 0, 'no_candles': 0, 'not_settled': 0, 'nights_written': 0} peak_mb=58

```
