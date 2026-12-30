# Box task `resting_forward_read` — 20261230T205029Z_resting_forward_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T205029Z_resting_forward_read.toml`
- note: first declared rows after the 12:39 PM run
- ran: 2026-12-30T20:50:55Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/resting_forward.py --read`

```
[mem-wait] waited 0s; MemAvailable=646MB floor=250MB max_wait=40s
{
 "arms": {
  "assists": {
   "REST": {
    "cancel": 30,
    "fill": null,
    "games": 0,
    "net": null,
    "nights": 0,
    "offer": "one cent inside",
    "orders": 0,
    "se": null,
    "side": "no",
    "start": "4 to 5 h before",
    "touched": null
   }
  },
  "points": {
   "REST": {
    "cancel": 30,
    "fill": null,
    "games": 0,
    "net": null,
    "nights": 0,
    "offer": "one cent inside",
    "orders": 0,
    "se": null,
    "side": "no",
    "start": "4 to 5 h before",
    "touched": null
   }
  },
  "rebounds": {
   "REST": {
    "cancel": 30,
    "fill": null,
    "games": 0,
    "net": null,
    "nights": 0,
    "offer": "one cent inside",
    "orders": 0,
    "se": null,
    "side": "no",
    "start": "4 to 5 h before",
    "touched": null
   }
  },
  "threes": {
   "REST": {
    "cancel": 30,
    "fill": null,
    "games": 0,
    "net": null,
    "nights": 0,
    "offer": "one cent inside",
    "orders": 0,
    "se": null,
    "side": "no",
    "start": "4 to 5 h before",
    "touched": null
   }
  }
 },
 "box_mismatches": 0,
 "judged_nights": 0,
 "of": 92,
 "pooled": {
  "fill": null,
  "games": 0,
  "net": null,
  "nights": 0,
  "orders": 0,
  "se": null,
  "touched": null
 },
 "pulled_at_news_not_judged": {
  "net": null,
  "orders": 0,
  "same_orders_as_declared": null
 },
 "verdict": "not at the judged number"
}
declared 33 scored 0 waiting 33

```
