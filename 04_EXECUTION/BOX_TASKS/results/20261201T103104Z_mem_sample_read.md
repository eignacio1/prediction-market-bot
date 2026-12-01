# Box task `mem_sample_read` — 20261201T103104Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T103104Z_mem_sample_read.toml`
- note: SW-10 GREEN read after the 11-30 slate
- ran: 2026-12-01T10:31:24Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
samples 587  12-01 00:45Z -> 12-01 10:31Z
MIN MemAvailable 29 MB at 12-01 10:24Z (swapfree 487 MB, load 2.63, top run_nba_pregame_shadow_settle.py 519 MB)
samples under 250 MB: 30
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:423 12-01 06:415 12-01 07:472 12-01 08:515 12-01 09:489 12-01 10:29
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
