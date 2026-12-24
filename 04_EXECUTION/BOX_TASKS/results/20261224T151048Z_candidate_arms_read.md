# Box task `candidate_arms_read` — 20261224T151048Z_candidate_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T151048Z_candidate_arms_read.toml`
- note: SW-12: do props rows still carry the nba_props pick
- ran: 2026-12-24T15:12:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/candidate_arms_read.py`

```
[mem-wait] waited 0s; MemAvailable=538MB floor=250MB max_wait=40s
{
 "candidates": {
  "NBA|leaf_challenger_w141": {
   "arms": {
    "NO_BET": 29277
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "challenger_w141"
   ],
   "rows": 29277,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 3834,
   "same_as_v1": 23533,
   "sha12": [
    "c9817e45262d"
   ]
  },
  "NBA|nba_depth": {
   "arms": {
    "FADE": 1327,
    "MODEL_FADE": 3390,
    "MOMENTUM": 711,
    "NO_BET": 23189,
    "RIDE": 660
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "v1+nba_depth"
   ],
   "rows": 29277,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 3447,
   "same_as_v1": 25915,
   "sha12": [
    "14cb271e963a"
   ]
  },
  "NBA|nba_props": {
   "arms": {
    "MOMENTUM": 212,
    "NO_BET": 7212,
    "RIDE": 806
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "nba_props"
   ],
   "rows": 8230,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 0,
   "same_as_v1": 7212,
   "sha12": [
    "f6cff8645c3c"
   ]
  },
  "NBA|pot_of_gold": {
   "arms": {},
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 10559,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 10559,
   "rows_excluded_own_arm_unknown": {
    "excluded_leaf_not_in_artifact": 10559
   },
   "rows_split_overrode_post_arm": 0,
   "same_as_v1": 0,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NBA|router_v2": {
   "arms": {
    "NO_BET": 29277
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 29277,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 6435,
   "same_as_v1": 23533,
   "sha12": [
    "79f46cb4ae1f"
   ]
  },
  "NFL|leaf_challenger_w141": {
   "arms": {
    "NO_BET": 1588
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "challenger_w141"
   ],
   "rows": 1588,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 299,
   "same_as_v1": 1032,
   "sha12": [
    "c9817e45262d"
   ]
  },
  "NFL|pot_of_gold": {
   "arms": {},
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 598,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 598,
   "rows_excluded_own_arm_unknown": {
    "excluded_leaf_not_in_artifact": 598
   },
   "rows_split_overrode_post_arm": 0,
   "same_as_v1": 0,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NFL|router_v2": {
   "arms": {
    "NO_BET": 1588
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 1588,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 863,
   "same_as_v1": 1032,
   "sha12": [
    "79f46cb4ae1f"
   ]
  },
  "NHL|leaf_challenger_w141": {
   "arms": {
    "NO_BET": 1664
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "challenger_w141"
   ],
   "rows": 1664,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 389,
   "same_as_v1": 862,
   "sha12": [
    "c9817e45262d"
   ]
  },
  "NHL|nhl_depth": {
   "arms": {
    "NO_BET": 1664
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "nhl_v2"
   ],
   "rows": 1664,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 532,
   "same_as_v1": 862,
   "sha12": [
    "646eb3fcf347"
   ]
  },
  "NHL|nhl_v2": {
   "arms": {
    "NO_BET": 1664
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "nhl_v2"
   ],
   "rows": 1664,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 532,
   "same_as_v1": 862,
   "sha12": [
    "646eb3fcf347"
   ]
  },
  "NHL|pot_of_gold": {
   "arms": {},
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 516,
   "map_versions": [
    "pot_of_gold"
   ],
   "rows": 516,
   "rows_excluded_own_arm_unknown": {
    "excluded_leaf_not_in_artifact": 516
   },
   "rows_split_overrode_post_arm": 0,
   "same_as_v1": 0,
   "sha12": [
    "86a63cac71c5"
   ]
  },
  "NHL|router_v2": {
   "arms": {
    "NO_BET": 1664
   },
   "errors": 0,
   "legacy_rows_arm_may_be_split_override": 0,
   "map_versions": [
    "v2"
   ],
   "rows": 1664,
   "rows_excluded_own_arm_unknown": {},
   "rows_split_overrode_post_arm": 532,
   "same_as_v1": 862,
   "sha12": [
    "79f46cb4ae1f"
   ]
  }
 },
 "read_utc": "2026-12-24T15:11:16Z",
 "rows_in_window": {
  "NBA": 29277,
  "NFL": 1588,
  "NHL": 1664
 },
 "window_hours": 72
}

```
