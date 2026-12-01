# Box task `mem_sample_install` — 20261201T0040Z_mem_sample_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T0040Z_mem_sample_install.toml`
- note: W134.6 operator approved mem_sample_install by name 2026-11-30 (proceed with recommendation = yes)
- ran: 2026-12-01T00:40:39Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 2
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_install.py install`

```

[stderr]
venv/bin/python: can't open file '/opt/prediction-market-bot/scripts/mem_sample_install.py': [Errno 2] No such file or directory

```
