# Box task `leaf_map_v2_forward_read` — 20261205T173422Z_leaf_map_v2_forward_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T173422Z_leaf_map_v2_forward_read.toml`
- note: W146.2 second read after #729 (map-arm fix); fixed code shows the split-override counter and an all-NO_BET arm mix
- ran: 2026-12-05T17:35:00Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/leaf_map_v2_forward_read.py`

```
[mem-wait] waited 0s; MemAvailable=380MB floor=250MB max_wait=40s
LEAF-MAP-V2-FWD forward scorer | challenger sha256 c9817e45262d (matches frozen) | forward after 2026-12-04T15:05:40+00:00 | read 2026-12-05T17:34Z
forward challenger rows after dedupe: 1052 | population/skips: {"after_dedupe_rows": 1052, "logged_arm_differs_from_map_arm_split_override": 93, "no_challenger_block": 263} | tests: 442
TESTS REACHED (counts only): {"pair": {"reached": 0, "tests": 415, "with_games": 332}, "ta": {"reached": 0, "tests": 24, "with_games": 24}, "ta_pooled": {"reached": 0, "tests": 3, "with_games": 1}}
leaves with forward games: 83 | at judged n (15 games): 0 | max games in a leaf: 4
challenger arm mix on forward rows: {"NO_BET": 1052}
FIRST LOOKS THIS RUN: 0 tests (0 scored, 0 reached n with no position); BH pools (recorded + this run): {"A": 0, "E": 0, "EP": 0}
  EARNED (interval above 0 and BH): none
  interval above 0 (not earned): none
RECORDED LOOKS CARRIED (never re-scored): 0
ARM TABLE, leaves at n (leaf | games | best arm by mean | earned arms): 0 leaves
T-A / T-E LOOKS (id | games (with position) rows | mean 90% [lo, hi] p | BH | flag), full set in /opt/prediction-market-bot/exp_output/LEAF_MAP_V2_FWD/result.json:

```
