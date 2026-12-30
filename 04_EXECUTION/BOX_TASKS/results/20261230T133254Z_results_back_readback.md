# Box task `results_back_readback` — 20261230T133254Z_results_back_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T133254Z_results_back_readback.toml`
- note: first full-day run
- ran: 2026-12-30T13:33:23Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/results_back_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=514MB floor=250MB max_wait=40s
CRONTAB LINE: installed
RUN {"judged": {"judged": 8007, "no_price": 3728}, "ledger": {"logged": 24881, "sealed": 6756, "settled": 16670, "unsettled": 1455}, "lessons": 234, "peak_mb": 106.6, "settle": {"already_settled": 14783, "api_calls": 1197, "call_cap_hits": 0, "newly_settled": 1887, "not_started": 1455, "sealed": 6756, "unsettled": 0}, "ts": "2026-12-29T11:23:36Z"}
TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) {"nba": {"checked": 2001, "differ": 0, "examples": []}, "nhl": {"checked": 525, "differ": 0, "examples": []}}
RUN {"judged": {"judged": 9284, "no_price": 4385}, "ledger": {"logged": 29784, "sealed": 8139, "settled": 19489, "unsettled": 2156}, "lessons": 240, "night_rows": 202, "peak_mb": 116.7, "settle": {"already_settled": 16670, "api_calls": 1763, "call_cap_hits": 0, "newly_settled": 2819, "not_started": 2156, "sealed": 8139, "unsettled": 0}, "ts": "2026-12-30T11:25:34Z"}
TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) {"nba": {"checked": 2622, "differ": 0, "examples": []}, "nhl": {"checked": 756, "differ": 0, "examples": []}}

```
