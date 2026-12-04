# Box task `candidate_arms_read` — 20261204T1507Z_candidate_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1507Z_candidate_arms_read.toml`
- note: W141.2: does leaf_challenger_w141 appear on box shadow rows, arm NO_BET, sha c9817e45
- ran: 2026-12-04T15:07:57Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/candidate_arms_read.py`

```
{
 "candidates": {
  "NBA|leaf_challenger_w141": {
   "arms": {
    "NO_BET": 406
   },
   "errors": 0,
   "map_versions": [
    "challenger_w141"
   ],
   "rows": 406,
   "same_as_v1": 406,
   "sha12": [
    "c9817e45262d"
   ]
  },
  "NBA|nba_depth": {
   "arms": {
    "FADE": 736,
    "MODEL_FADE": 1175,
    "MOMENTUM": 895,
    "NO_BET": 19413,
    "RIDE": 1165
   },
   "errors": 0,
   "map_versions": [
    "v1+nba_depth"
   ],
   "rows": 23384,
   "same_as_v1": 23061,
   "sha12": [
    "14cb271e963a"
   ]
  },
  "NBA|nba_props": {
   "arms": {
    "MOMENTUM": 156,
    "NO_BET": 7496,
    "RIDE": 363
   },
   "errors": 0,
   "map_versions": [
    "nba_props"
   ],
   "rows": 8015,
   "same_as_v1": 7496,
   "sha12": [
    "f6cff8645c3c"
   ]
  },
  "NBA|pot_of_gold": {
   "arms": {
    "NO_BET": 8136
   },
   "errors": 0,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 8136,
   "same_as_v1": 6659,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NBA|router_v2": {
   "arms": {
    "MODEL_FADE": 1249,
    "MOMENTUM": 216,
    "NO_BET": 20546,
    "RIDE": 1373
   },
   "errors": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 23384,
   "same_as_v1": 19585,
   "sha12": [
    "79f46cb4ae1f"
   ]
  },
  "NFL|pot_of_gold": {
   "arms": {
    "NO_BET": 363
   },
   "errors": 0,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 363,
   "same_as_v1": 172,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NFL|router_v2": {
   "arms": {
    "NO_BET": 315,
    "RIDE": 745
   },
   "errors": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 1060,
   "same_as_v1": 582,
   "sha12": [
    "79f46cb4ae1f"
   ]
  },
  "NHL|leaf_challenger_w141": {
   "arms": {
    "NO_BET": 185,
    "RIDE": 9
   },
   "errors": 0,
   "map_versions": [
    "challenger_w141"
   ],
   "rows": 194,
   "same_as_v1": 175,
   "sha12": [
    "c9817e45262d"
   ]
  },
  "NHL|nhl_depth": {
   "arms": {
    "MOMENTUM": 35,
    "NO_BET": 3358,
    "RIDE": 894
   },
   "errors": 0,
   "map_versions": [
    "nhl_v2"
   ],
   "rows": 4287,
   "same_as_v1": 2581,
   "sha12": [
    "646eb3fcf347"
   ]
  },
  "NHL|nhl_v2": {
   "arms": {
    "MOMENTUM": 35,
    "NO_BET": 3358,
    "RIDE": 894
   },
   "errors": 0,
   "map_versions": [
    "nhl_v2"
   ],
   "rows": 4287,
   "same_as_v1": 2581,
   "sha12": [
    "646eb3fcf347"
   ]
  },
  "NHL|pot_of_gold": {
   "arms": {
    "NO_BET": 1339
   },
   "errors": 0,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 1339,
   "same_as_v1": 466,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NHL|router_v2": {
   "arms": {
    "MOMENTUM": 35,
    "NO_BET": 3358,
    "RIDE": 894
   },
   "errors": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 4287,
   "same_as_v1": 2581,
   "sha12": [
    "79f46cb4ae1f"
   ]
  }
 },
 "read_utc": "2026-12-04T15:07:28Z",
 "rows_in_window": {
  "NBA": 23384,
  "NFL": 1060,
  "NHL": 4287
 },
 "window_hours": 72
}

```
