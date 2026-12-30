# Box task `results_back_run` — 20261229T074905Z_results_back_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T074905Z_results_back_run.toml`
- note: Measure the real peak with new results to settle, before the install
- ran: 2026-12-29T07:54:00Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 255
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/results_back.py`

```
[mem-wait] waited 0s; MemAvailable=612MB floor=250MB max_wait=40s

[stderr]
Read from remote host 157.230.91.33: Connection reset by peer
client_loop: send disconnect: Broken pipe

```
