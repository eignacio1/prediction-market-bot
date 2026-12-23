# Box task `board_engines_install_readback` — 20261223T201926Z_board_engines_install_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T201926Z_board_engines_install_readback.toml`
- note: confirm
- ran: 2026-12-23T20:19:54Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/board_engines_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=611MB floor=250MB max_wait=40s
CRONTAB BLOCK (2 lines):
# BEGIN W168.1 BOARD ENGINES LINE
5 7 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PYTHONPATH=/opt/prediction-market-bot/src:/opt/pre
30 14 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PYTHONPATH=/opt/prediction-market-bot/src:/opt/p
# END W168.1 BOARD ENGINES LINE
  exp_output/BOARD_ENGINES: (none yet)
  exp_output/BOARD_CHALLENGER: (none yet)
LOG TAIL (logs/board_engines.log):
  (no log yet)

```
