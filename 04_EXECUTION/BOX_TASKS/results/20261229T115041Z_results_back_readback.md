# Box task `results_back_readback` — 20261229T115041Z_results_back_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T115041Z_results_back_readback.toml`
- note: First scheduled run, 11:20Z
- ran: 2026-12-29T11:51:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/results_back_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=499MB floor=250MB max_wait=40s
CRONTAB LINE: installed
RUN {"judged": {"judged": 8007, "no_price": 3728}, "ledger": {"logged": 24881, "sealed": 6756, "settled": 16670, "unsettled": 1455}, "lessons": 234, "peak_mb": 106.6, "settle": {"already_settled": 14783, "api_calls": 1197, "call_cap_hits": 0, "newly_settled": 1887, "not_started": 1455, "sealed": 6756, "unsettled": 0}, "ts": "2026-12-29T11:23:36Z"}
TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) {"nba": {"checked": 2001, "differ": 0, "examples": []}, "nhl": {"checked": 525, "differ": 0, "examples": []}}

```
