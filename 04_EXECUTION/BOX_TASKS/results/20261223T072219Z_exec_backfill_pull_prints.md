# Box task `exec_backfill_pull_prints` — 20261223T072219Z_exec_backfill_pull_prints

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T072219Z_exec_backfill_pull_prints.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:24:49Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 255
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/archive_dense_capture.py --mode history --max-seconds 700`

```
[mem-wait] waited 0s; MemAvailable=317MB floor=250MB max_wait=40s

[stderr]
[history] 250/66338 pulled, 32 s
[history] 500/66338 pulled, 64 s

```
