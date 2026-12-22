# Box task `props_score_nba` — 20261222T043640Z_props_score_nba

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T043640Z_props_score_nba.toml`
- note: SW-11: Wave 166/167 box steps, one per push
- ran: 2026-12-22T04:37:18Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=450M -p MemorySwapMax=0 nice -n 10 env PYTHONPATH=src:. venv/bin/python 12_EXPLORATORY/props_collect/score_nba.py --engine-deadline-s 600`

```
[mem-wait] waited 0s; MemAvailable=637MB floor=250MB max_wait=40s
REFUSED: no collected NBA records in out/nba_*of*.jsonl. Run props_collect_nba_2025_26 first.

```
