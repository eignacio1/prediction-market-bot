# Box task `map_arm_contamination_read` — 20261205T223256Z_map_arm_contamination_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T223256Z_map_arm_contamination_read.toml`
- note: SW-10: per-candidate contaminated rows after #736 (W147.2 left it)
- ran: 2026-12-05T22:34:10Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/map_arm_contamination_read.py`

```
[mem-wait] waited 0s; MemAvailable=399MB floor=250MB max_wait=40s
{
 "candidates": {
  "NBA|leaf_challenger_w141": {
   "first_ts": "2026-12-04T10:21:02.489809+00:00",
   "last_ts": "2026-12-05T22:27:07.298616+00:00",
   "leaf_not_in_artifact": 1403,
   "legacy_arm_ne_artifact": 151,
   "new_map_arm_ne_artifact": 0,
   "rows": 6922,
   "rows_legacy": 6814,
   "rows_new": 108
  },
  "NBA|nba_depth": {
   "first_ts": "2026-11-19T06:11:06.500795+00:00",
   "last_ts": "2026-12-05T22:27:07.298616+00:00",
   "leaf_not_in_artifact": 56801,
   "legacy_arm_ne_artifact": 7431,
   "new_map_arm_ne_artifact": 7,
   "rows": 101995,
   "rows_legacy": 101887,
   "rows_new": 108
  },
  "NBA|nba_props": {
   "first_ts": "2026-11-20T16:27:06.215813+00:00",
   "last_ts": "2026-12-05T22:27:07.298616+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 0,
   "new_map_arm_ne_artifact": 0,
   "rows": 36457,
   "rows_legacy": 36410,
   "rows_new": 47
  },
  "NBA|pot_of_gold": {
   "first_ts": "2026-11-23T00:11:11.242109+00:00",
   "last_ts": "2026-12-05T18:11:06.900415+00:00",
   "leaf_not_in_artifact": 2694,
   "legacy_arm_ne_artifact": 0,
   "new_map_arm_ne_artifact": 0,
   "rows": 2694,
   "rows_legacy": 2694,
   "rows_new": 0
  },
  "NBA|router_v2": {
   "first_ts": "2026-11-19T06:11:06.500795+00:00",
   "last_ts": "2026-12-05T22:27:07.298616+00:00",
   "leaf_not_in_artifact": 38294,
   "legacy_arm_ne_artifact": 11705,
   "new_map_arm_ne_artifact": 0,
   "rows": 101995,
   "rows_legacy": 101887,
   "rows_new": 108
  },
  "NFL|leaf_challenger_w141": {
   "first_ts": "2026-12-04T18:05:08.453802+00:00",
   "last_ts": "2026-12-05T18:05:07.938961+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 442,
   "new_map_arm_ne_artifact": 0,
   "rows": 3762,
   "rows_legacy": 3762,
   "rows_new": 0
  },
  "NFL|pot_of_gold": {
   "first_ts": "2026-11-20T18:05:06.313841+00:00",
   "last_ts": "2026-12-05T18:05:07.938961+00:00",
   "leaf_not_in_artifact": 5107,
   "legacy_arm_ne_artifact": 0,
   "new_map_arm_ne_artifact": 0,
   "rows": 5107,
   "rows_legacy": 5107,
   "rows_new": 0
  },
  "NFL|router_v2": {
   "first_ts": "2026-11-19T06:05:04.704517+00:00",
   "last_ts": "2026-12-05T18:05:07.938961+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 17483,
   "new_map_arm_ne_artifact": 0,
   "rows": 34582,
   "rows_legacy": 34582,
   "rows_new": 0
  },
  "NHL|leaf_challenger_w141": {
   "first_ts": "2026-12-04T14:00:17.958417+00:00",
   "last_ts": "2026-12-05T22:04:39.640935+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 156,
   "new_map_arm_ne_artifact": 0,
   "rows": 2052,
   "rows_legacy": 2052,
   "rows_new": 0
  },
  "NHL|nhl_depth": {
   "first_ts": "2026-11-26T01:36:23.935081+00:00",
   "last_ts": "2026-12-05T22:04:39.640935+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 1598,
   "new_map_arm_ne_artifact": 0,
   "rows": 8692,
   "rows_legacy": 8692,
   "rows_new": 0
  },
  "NHL|nhl_v2": {
   "first_ts": "2026-11-19T14:00:17.773105+00:00",
   "last_ts": "2026-12-05T22:04:39.640935+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 2152,
   "new_map_arm_ne_artifact": 0,
   "rows": 12186,
   "rows_legacy": 12186,
   "rows_new": 0
  },
  "NHL|pot_of_gold": {
   "first_ts": "2026-11-21T14:00:18.222335+00:00",
   "last_ts": "2026-12-05T14:00:17.984292+00:00",
   "leaf_not_in_artifact": 369,
   "legacy_arm_ne_artifact": 0,
   "new_map_arm_ne_artifact": 0,
   "rows": 369,
   "rows_legacy": 369,
   "rows_new": 0
  },
  "NHL|router_v2": {
   "first_ts": "2026-11-19T14:00:17.773105+00:00",
   "last_ts": "2026-12-05T22:04:39.640935+00:00",
   "leaf_not_in_artifact": 0,
   "legacy_arm_ne_artifact": 2152,
   "new_map_arm_ne_artifact": 0,
   "rows": 12186,
   "rows_legacy": 12186,
   "rows_new": 0
  }
 },
 "read_utc": "2026-12-05T22:33:15Z",
 "window_hours": 1440
}

```
