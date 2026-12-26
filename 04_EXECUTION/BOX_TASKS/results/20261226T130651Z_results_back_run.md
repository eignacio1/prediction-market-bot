# Box task `results_back_run` — 20261226T130651Z_results_back_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T130651Z_results_back_run.toml`
- note: W183.4: first lessons from settled shared-game rows
- ran: 2026-12-26T13:07:33Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 1
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/results_back.py`

```
[mem-wait] waited 0s; MemAvailable=542MB floor=250MB max_wait=40s

[stderr]
Traceback (most recent call last):
  File "/opt/prediction-market-bot/scripts/results_back.py", line 161, in <module>
    raise SystemExit(main())
                     ^^^^^^
  File "/opt/prediction-market-bot/scripts/results_back.py", line 137, in main
    total[k] = total.get(k, 0) + v
               ~~~~~~~~~~~~~~~~^~~
TypeError: unsupported operand type(s) for +: 'int' and 'dict'

```
