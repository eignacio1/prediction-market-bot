# Box task `mem_sample_read` — 20261201T0526Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T0526Z_mem_sample_read.toml`
- note: W135.4: min MemAvailable since deploy (box HEAD 655724a includes 80b23c8)
- ran: 2026-12-01T05:26:52Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
samples 282  12-01 00:45Z -> 12-01 05:26Z
MIN MemAvailable 105 MB at 12-01 00:45Z (swapfree 1352 MB, load 8.20, top run_nba_player_points_shadow.py 194 MB)
samples under 250 MB: 1
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:448
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
