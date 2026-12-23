# Box task `desk_confirm_gate1_read` — 20261223T065943Z_desk_confirm_gate1_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T065943Z_desk_confirm_gate1_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:07:49Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/desk_confirm_read.py --gate1`

```
[mem-wait] waited 0s; MemAvailable=519MB floor=250MB max_wait=40s
{"best": [{"cell": "NHL NHL_PUCK_LINE|RIDE", "col": "taker", "games": 166, "group": "by_family_arm", "net": 0.0575, "p": 0.0231}, {"cell": "NHL|NHL_PUCK_LINE|T2|3|down|RIDE", "col": "taker", "games": 166, "group": "by_leaf_arm", "net": 0.0575, "p": 0.0231}, {"cell": "NHL|NHL_PUCK_LINE|T2|4|down|MODEL_FADE", "col": "taker", "games": 150, "group": "by_leaf_arm", "net": 0.0433, "p": 0.0511}, {"cell": "NHL|NHL_MONEYLINE|T2|3|flat|RIDE", "col": "taker", "games": 44, "group": "by_leaf_arm", "net": 0.1097, "p": 0.0539}, {"cell": "MLB|MLB_GAME_TOTAL|T1|4|na|RIDE", "col": "taker", "games": 22, "group": "by_leaf_arm", "net": 0.0435, "p": 0.0885}, {"cell": "NHL|NHL_GAME_TOTAL|T3|4|flat|RIDE", "col": "taker", "games": 262, "group": "by_leaf_arm", "net": 0.013, "p": 0.1079}, {"cell": "NHL|NHL_GAME_TOTAL|T2|4|flat|RIDE", "col": "taker", "games": 252, "group": "by_leaf_arm", "net": 0.0119, "p": 0.1386}, {"cell": "NBA|NBA_GAME_TOTAL|T2|2|down|MOMENTUM", "col": "taker", "games": 103, "group": "by_leaf_arm", "net": 0.0642, "p": 0.1651}, {"cell": "NHL NHL_PUCK_LINE|RIDE", "col": "taker_plus_sure_rest", "games": 166, "group": "by_family_arm", "net": 0.0575, "p": 0.0231}, {"cell": "NHL|NHL_PUCK_LINE|T2|3|down|RIDE", "col": "taker_plus_sure_rest", "games": 166, "group": "by_leaf_arm", "net": 0.0575, "p": 0.0231}, {"cell": "NHL|NHL_PUCK_LINE|T2|4|down|MODEL_FADE", "col": "taker_plus_sure_rest", "games": 150, "group": "by_leaf_arm", "net": 0.0433, "p": 0.0511}, {"cell": "NHL|NHL_MONEYLINE|T2|3|flat|RIDE", "col": "taker_plus_sure_rest", "games": 44, "group": "by_leaf_arm", "net": 0.1097, "p": 0.0539}, {"cell": "MLB|MLB_GAME_TOTAL|T1|4|na|RIDE", "col": "taker_plus_sure_rest", "games": 22, "group": "by_leaf_arm", "net": 0.0435, "p": 0.0885}, {"cell": "NHL|NHL_GAME_TOTAL|T3|4|flat|RIDE", "col": "taker_plus_sure_rest", "games": 262, "group": "by_leaf_arm", "net": 0.013, "p": 0.1079}, {"cell": "NHL|NHL_GAME_TOTAL|T2|4|flat|RIDE", "col": "taker_plus_sure_rest", "games": 252, "group": "by_leaf_arm", "net": 0.0119, "p": 0.1386}, {"cell": "NBA|NBA_GAME_TOTAL|T2|2|down|MOMENTUM", "col": "taker_plus_sure_rest", "games": 103, "group": "by_leaf_arm", "net": 0.0642, "p": 0.1651}], "survivors": [], "tested": {"all|taker": 153, "all|taker_plus_sure_rest": 153, "by_arm|taker": 4, "by_arm|taker_plus_sure_rest": 4, "by_family_arm|taker": 36, "by_family_arm|taker_plus_sure_rest": 36, "by_leaf_arm|taker": 113, "by_leaf_arm|taker_plus_sure_rest": 113}}

[stderr]
[net_read] MLB done, peak RSS 29 MB, records 498
[net_read] NBA done, peak RSS 202 MB, records 47357
[net_read] NFL done, peak RSS 202 MB, records 71814
[net_read] NHL done, peak RSS 299 MB, records 122575

```
