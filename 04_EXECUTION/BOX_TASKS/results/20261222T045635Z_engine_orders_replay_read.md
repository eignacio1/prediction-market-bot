# Box task `engine_orders_replay_read` — 20261222T045635Z_engine_orders_replay_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T045635Z_engine_orders_replay_read.toml`
- note: SW-11: Wave 166/167 box steps, one per push
- ran: 2026-12-22T04:57:19Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/engine_orders_replay.py`

```
[mem-wait] waited 0s; MemAvailable=478MB floor=250MB max_wait=40s
{
 "by_sport_family_arm": {},
 "ledger_present": false,
 "not_replayed": [
  "demo_host",
  "kill_switch",
  "listing",
  "cash",
  "demo_book_and_mid_gap"
 ],
 "since": "2026-12-14",
 "skip_reasons": {},
 "totals": {}
}

```
