# Box task `props_parlays_score_read` — 20261219T041525Z_props_parlays_score_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261219T041525Z_props_parlays_score_read.toml`
- note: SW-11 04Z chain: props_parlays_score_read
- ran: 2026-12-19T04:30:50Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 124
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=700M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python 12_EXPLORATORY/props_parlays/run.py score --sports nba nfl --nba-raw auto --combos --pages 60 --sample 400 --budget-s 3300 --cache 12_EXPLORATORY/props_parlays/out --out 12_EXPLORATORY/props_parlays/out/`

```
[mem-wait] waited 0s; MemAvailable=597MB floor=250MB max_wait=40s

```
