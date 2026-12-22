# Box task `board_draws_nhl_scratch_read` — 20261222T041159Z_board_draws_nhl_scratch_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T041159Z_board_draws_nhl_scratch_read.toml`
- note: SW-11: Wave 166/167 box steps, one per push
- ran: 2026-12-22T04:12:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_challenger_family_read.py --ledger exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl --last-run --draws-root exp_output/BOARD_DRAWS_SCRATCH_NHL --sport nhl`

```
[mem-wait] waited 0s; MemAvailable=423MB floor=250MB max_wait=40s
{
 "engine_priced": 330,
 "event": "BOARD_CHALLENGER_FAMILY_READ",
 "families": {
  "KXNHL1PSPREAD": {
   "anchor_status": {
    "ok": 22
   },
   "engine_p": {
    "max": 0.1419,
    "median": 0.1139,
    "min": 0.0825
   },
   "engine_priced": 22,
   "engine_route_side": {
    "None": 22
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 22
   },
   "rows": 22,
   "unpriced": {}
  },
  "KXNHL1PTOTAL": {
   "anchor_status": {
    "ok": 33
   },
   "engine_p": {
    "max": 0.8433,
    "median": 0.515,
    "min": 0.2356
   },
   "engine_priced": 33,
   "engine_route_side": {
    "None": 33
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 33
   },
   "rows": 33,
   "unpriced": {}
  },
  "KXNHLGAME": {
   "anchor_status": {
    "ok": 22
   },
   "engine_p": {
    "max": 0.5975,
    "median": 0.5,
    "min": 0.4026
   },
   "engine_priced": 22,
   "engine_route_side": {
    "None": 22
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 22
   },
   "rows": 22,
   "unpriced": {}
  },
  "KXNHLSPREAD": {
   "anchor_status": {
    "ok": 44
   },
   "engine_p": {
    "max": 0.3256,
    "median": 0.184,
    "min": 0.0822
   },
   "engine_priced": 44,
   "engine_route_side": {
    "None": 44
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 44
   },
   "rows": 44,
   "unpriced": {}
  },
  "KXNHLTEAMTOTAL": {
   "anchor_status": {
    "ok": 110
   },
   "engine_p": {
    "max": 0.8589,
    "median": 0.3811,
    "min": 0.0528
   },
   "engine_priced": 110,
   "engine_route_side": {
    "None": 110
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 110
   },
   "rows": 110,
   "unpriced": {}
  },
  "KXNHLTOTAL": {
   "anchor_status": {
    "ok": 99
   },
   "engine_p": {
    "max": 0.9887,
    "median": 0.5454,
    "min": 0.0628
   },
   "engine_priced": 99,
   "engine_route_side": {
    "None": 99
   },
   "errors": 0,
   "games": 11,
   "route_basis": {
    "anchored": 99
   },
   "rows": 99,
   "unpriced": {}
  }
 },
 "ledger": "exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl",
 "rows": 330,
 "run_ts": "2026-12-22T04:11:39Z",
 "store": {
  "bytes": 670459,
  "games": 11
 }
}

```
