# Box task `finals_lag_read` — 20261205T170321Z_finals_lag_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T170321Z_finals_lag_read.toml`
- note: W146.5 finals_lag_read
- ran: 2026-12-05T17:04:08Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.finals_lag`

```
[mem-wait] waited 0s; MemAvailable=411MB floor=250MB max_wait=40s
  ok NFL: 9599/10437 settled, 0 overdue unsettled (newest settled game 2026-12-03)
  ALARM MLB: 32 game markets more than a day past their end have NO settled row (oldest game 2026-10-16; newest settled game 2026-10-28); Kalshi's cached result exists for 0 of them; e.g. KXMLBGAME-26OCT161800TBCLE-CLE, KXMLBGAME-26OCT161800TBCLE-TB, KXMLBSPREAD-26OCT161800TBCLE-CLE2
  ok NBA: 33337/34245 settled, 0 overdue unsettled (newest settled game 2026-12-04)

```
