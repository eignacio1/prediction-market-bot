# Box task `nhl_late_reprice_install_readback` — 20261230T200524Z_nhl_late_reprice_install_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T200524Z_nhl_late_reprice_install_readback.toml`
- note: first readback
- ran: 2026-12-30T20:05:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_nhl_late_reprice.py --cron readback`

```
[mem-wait] waited 0s; MemAvailable=644MB floor=250MB max_wait=40s
CRONTAB BLOCK: not installed
  exp_output/BOARD_DRAWS/nhl/26DEC29STLCOL.npz  60674 bytes  mtime 2026-12-29T14:31Z
  exp_output/BOARD_DRAWS/nhl/26DEC29PHISEA.npz  59770 bytes  mtime 2026-12-29T14:31Z
  exp_output/BOARD_DRAWS/nhl/26DEC29TORANA.npz  61771 bytes  mtime 2026-12-29T14:31Z
  exp_output/BOARD_DRAWS/nhl/26DEC30WSHNYI.npz  61856 bytes  mtime 2026-12-30T14:32Z
  exp_output/BOARD_DRAWS/nhl/26DEC30BUFFLA.npz  62483 bytes  mtime 2026-12-30T14:32Z
  exp_output/BOARD_DRAWS/nhl/26DEC30EDMBOS.npz  61359 bytes  mtime 2026-12-30T14:32Z
  exp_output/BOARD_DRAWS/nhl/26DEC30SEAVAN.npz  60260 bytes  mtime 2026-12-30T14:32Z
  exp_output/BOARD_DRAWS/nhl/26DEC30TORLA.npz  60148 bytes  mtime 2026-12-30T14:32Z
LOG TAIL (logs/nhl_late_reprice.log):
  (no log yet)

```
