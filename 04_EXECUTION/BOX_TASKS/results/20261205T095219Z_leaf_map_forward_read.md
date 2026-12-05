# Box task `leaf_map_forward_read` — 20261205T095219Z_leaf_map_forward_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T095219Z_leaf_map_forward_read.toml`
- note: SW-10 Wave 145 close (after #717/#719/#720/#721 merged)
- ran: 2026-12-05T09:53:17Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/leaf_map_forward_read.py`

```
[mem-wait] waited 0s; MemAvailable=431MB floor=250MB max_wait=40s
LEAF-MAP-FWD forward scorer | map sha256 14cb271e963a (matches frozen) | freeze 2026-11-12T00:25:00+00:00 | read 2026-12-05T09:52Z
forward rows after dedupe: 66857 | skipped: {"after_dedupe_rows": 66857} | tests: 120
TESTS REACHED (counts only): {"family": {"reached": 3, "tests": 3, "with_games": 3}, "leaf": {"reached": 107, "tests": 113, "with_games": 107}, "pooled": {"reached": 2, "tests": 4, "with_games": 3}}
FIRST LOOKS THIS RUN: 29 tests (29 scored, 0 reached n with no position); BH pool 110 (recorded + this run)
  interval above 0: none
  BH-rejected (q 0.10): none
  POOLED|NBA | routed | 148 (144) 15159 | -0.0114 [-0.0254, +0.0020] p 0.9090 | BH None | pooled
  POOLED|NHL | routed | 168 (167) 10982 | -0.0265 [-0.0446, -0.0090] p 0.9950 | BH None | pooled
RECORDED LOOKS CARRIED (never re-scored): 83
games per test (id | arm | forward games / judged n | status), tests with games only:
  FAM|NFL|NFL_MONEYLINE | RIDE | 44/40 | recorded
  FAM|NHL|NHL_MONEYLINE | MOMENTUM | 169/40 | recorded
  FAM|NHL|NHL_PUCK_LINE | MODEL_FADE | 169/40 | recorded
  L|NBA|NBA_GAME_TOTAL|T1|4|na | MODEL_FADE | 144/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|2|down | MOMENTUM | 73/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|3|down | MOMENTUM | 79/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|3|up | FADE | 82/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|4|down | RIDE | 89/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|4|flat | MODEL_FADE | 78/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T2|4|up | FADE | 97/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|2|down | MOMENTUM | 75/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|2|flat | RIDE | 46/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|2|up | MODEL_FADE | 69/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|3|down | MOMENTUM | 79/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|3|flat | RIDE | 59/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|3|up | FADE | 76/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|4|down | MOMENTUM | 91/15 | recorded
  L|NBA|NBA_GAME_TOTAL|T3|4|flat | MODEL_FADE | 94/15 | recorded
  L|NBA|NBA_SPREAD|T2|2|flat | FADE | 56/15 | recorded
  L|NBA|NBA_SPREAD|T2|2|up | MOMENTUM | 103/15 | recorded
  L|NBA|NBA_SPREAD|T2|3|down | FADE | 109/15 | recorded
  L|NBA|NBA_SPREAD|T2|3|up | MOMENTUM | 127/15 | recorded
  L|NBA|NBA_SPREAD|T2|4|down | FADE | 123/15 | recorded
  L|NBA|NBA_SPREAD|T2|4|up | MOMENTUM | 124/15 | recorded
  L|NBA|NBA_SPREAD|T3|2|flat | MODEL_FADE | 65/15 | recorded
  L|NBA|NBA_SPREAD|T3|3|down | FADE | 102/15 | recorded
  L|NBA|NBA_SPREAD|T3|3|up | MOMENTUM | 116/15 | recorded
  L|NBA|NBA_SPREAD|T3|4|flat | FADE | 116/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T2|2|down | MOMENTUM | 85/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T2|3|down | MOMENTUM | 91/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T2|4|down | RIDE | 107/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T2|4|up | FADE | 109/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T3|2|down | MOMENTUM | 98/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T3|2|flat | RIDE | 61/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T3|2|up | MOMENTUM | 95/15 | recorded
  L|NBA|NBA_TEAM_TOTAL|T3|3|flat | MODEL_FADE | 78/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T1|3|na | FADE | 44/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T1|4|na | RIDE | 44/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|2|down | RIDE | 32/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|2|flat | FADE | 27/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|3|flat | FADE | 27/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|3|up | FADE | 27/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|4|flat | RIDE | 44/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T2|4|up | MODEL_FADE | 36/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|2|down | FADE | 24/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|2|flat | RIDE | 27/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|2|up | MOMENTUM | 25/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|3|up | FADE | 22/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|4|down | MOMENTUM | 31/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|4|flat | MODEL_FADE | 42/15 | recorded
  L|NFL|NFL_GAME_TOTAL|T3|4|up | RIDE | 30/15 | recorded
  L|NFL|NFL_SPREAD|T1|4|na | RIDE | 44/15 | recorded
  L|NFL|NFL_SPREAD|T2|2|down | FADE | 32/15 | recorded
  L|NFL|NFL_SPREAD|T2|2|flat | RIDE | 23/15 | recorded
  L|NFL|NFL_SPREAD|T2|3|down | FADE | 41/15 | recorded
  L|NFL|NFL_SPREAD|T2|3|flat | RIDE | 34/15 | recorded
  L|NFL|NFL_SPREAD|T2|4|down | RIDE | 42/15 | recorded
  L|NFL|NFL_SPREAD|T2|4|flat | RIDE | 39/15 | recorded
  L|NFL|NFL_SPREAD|T3|2|down | RIDE | 25/15 | recorded
  L|NFL|NFL_SPREAD|T3|2|flat | FADE | 35/15 | recorded
  L|NFL|NFL_SPREAD|T3|3|down | RIDE | 39/15 | recorded
  L|NFL|NFL_SPREAD|T3|3|up | MODEL_FADE | 33/15 | recorded
  L|NFL|NFL_SPREAD|T3|4|down | RIDE | 39/15 | recorded
  L|NFL|NFL_SPREAD|T3|4|flat | RIDE | 42/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T1|4|na | RIDE | 44/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|2|down | MOMENTUM | 37/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|2|flat | RIDE | 26/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|2|up | MOMENTUM | 35/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|3|down | MOMENTUM | 37/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|3|flat | RIDE | 31/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|3|up | FADE | 34/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|4|down | RIDE | 43/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T2|4|flat | RIDE | 42/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|2|down | RIDE | 32/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|2|flat | RIDE | 35/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|2|up | FADE | 30/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|3|up | MODEL_FADE | 29/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|4|down | RIDE | 36/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|4|flat | RIDE | 42/15 | recorded
  L|NFL|NFL_TEAM_TOTAL|T3|4|up | MODEL_FADE | 42/15 | recorded
  L|NHL|NHL_GAME_TOTAL|T1|4|na | MODEL_FADE | 144/15 | recorded
  L|NHL|NHL_GAME_TOTAL|T2|2|down | MOMENTUM | 90/15 | recorded
  L|NHL|NHL_GAME_TOTAL|T2|2|flat | RIDE | 122/15 | recorded
  L|NHL|NHL_GAME_TOTAL|T2|2|up | MOMENTUM | 77/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T2|3|flat | FADE | 121/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T2|3|up | RIDE | 89/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T2|4|down | RIDE | 109/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T2|4|flat | RIDE | 125/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T2|4|up | RIDE | 127/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T3|3|down | FADE | 66/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T3|3|up | MOMENTUM | 76/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T3|4|down | RIDE | 102/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T3|4|flat | RIDE | 148/15 | REACHED
  L|NHL|NHL_GAME_TOTAL|T3|4|up | MODEL_FADE | 115/15 | REACHED
  L|NHL|NHL_MONEYLINE|T2|2|down | MODEL_FADE | 75/15 | REACHED
  L|NHL|NHL_MONEYLINE|T2|2|flat | RIDE | 115/15 | REACHED
  L|NHL|NHL_MONEYLINE|T2|2|up | MODEL_FADE | 62/15 | REACHED
  L|NHL|NHL_MONEYLINE|T2|3|flat | RIDE | 25/15 | REACHED
  L|NHL|NHL_MONEYLINE|T3|2|flat | MODEL_FADE | 122/15 | REACHED
  L|NHL|NHL_MONEYLINE|T3|3|flat | MODEL_FADE | 25/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T1|4|na | MODEL_FADE | 155/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T2|2|down | FADE | 36/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T2|2|flat | FADE | 61/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T2|3|down | RIDE | 98/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T2|3|up | MOMENTUM | 100/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T2|4|down | MODEL_FADE | 88/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T3|2|flat | FADE | 67/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T3|3|up | MOMENTUM | 81/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T3|4|down | FADE | 35/15 | REACHED
  L|NHL|NHL_PUCK_LINE|T3|4|flat | MODEL_FADE | 140/15 | REACHED
  POOLED|NBA | routed | 148/60 | REACHED
  POOLED|NFL | routed | 44/60 | not yet judged
  POOLED|NHL | routed | 168/60 | REACHED
LOOKS (id | arm | games (with position) rows | mean 90% [lo, hi] p | BH):
  L|NHL|NHL_GAME_TOTAL|T2|2|up | MOMENTUM | 77 (77) 138 | +0.0763 [-0.0184, +0.1663] p 0.0985 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T2|3|flat | FADE | 121 (121) 997 | -0.0064 [-0.0619, +0.0480] p 0.5827 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T2|3|up | RIDE | 89 (89) 172 | -0.0578 [-0.1253, +0.0038] p 0.9320 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T2|4|down | RIDE | 109 (109) 360 | -0.0273 [-0.0684, +0.0104] p 0.8721 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T2|4|flat | RIDE | 125 (125) 2676 | -0.0235 [-0.0551, +0.0061] p 0.9015 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T2|4|up | RIDE | 127 (127) 471 | -0.0381 [-0.0800, -0.0019] p 0.9630 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T3|3|down | FADE | 66 (66) 88 | -0.0225 [-0.1009, +0.0620] p 0.6822 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T3|3|up | MOMENTUM | 76 (76) 110 | -0.0145 [-0.1011, +0.0734] p 0.6062 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T3|4|down | RIDE | 102 (102) 166 | -0.0295 [-0.0813, +0.0190] p 0.8361 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T3|4|flat | RIDE | 148 (148) 1536 | -0.0206 [-0.0492, +0.0055] p 0.8876 | BH False | routed-away
  L|NHL|NHL_GAME_TOTAL|T3|4|up | MODEL_FADE | 115 (105) 174 | -0.0503 [-0.0909, -0.0102] p 0.9820 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T2|2|down | MODEL_FADE | 75 (49) 56 | -0.1269 [-0.2418, +0.0034] p 0.9465 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T2|2|flat | RIDE | 115 (115) 500 | -0.0255 [-0.1073, +0.0553] p 0.6802 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T2|2|up | MODEL_FADE | 62 (53) 66 | -0.2231 [-0.3253, -0.1104] p 0.9985 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T2|3|flat | RIDE | 25 (25) 97 | -0.1636 [-0.3533, +0.0272] p 0.9180 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T3|2|flat | MODEL_FADE | 122 (94) 218 | -0.1015 [-0.1860, -0.0138] p 0.9785 | BH False | routed-away
  L|NHL|NHL_MONEYLINE|T3|3|flat | MODEL_FADE | 25 (19) 45 | -0.0691 [-0.2737, +0.1187] p 0.7171 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T1|4|na | MODEL_FADE | 155 (94) 113 | +0.0051 [-0.0507, +0.0598] p 0.4283 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T2|2|down | FADE | 36 (36) 50 | -0.0965 [-0.2017, +0.0242] p 0.9115 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T2|2|flat | FADE | 61 (61) 312 | +0.0346 [-0.0610, +0.1303] p 0.2874 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T2|3|down | RIDE | 98 (98) 166 | -0.0412 [-0.1122, +0.0289] p 0.8311 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T2|3|up | MOMENTUM | 100 (100) 182 | -0.0060 [-0.0742, +0.0682] p 0.5687 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T2|4|down | MODEL_FADE | 88 (78) 100 | +0.0016 [-0.0644, +0.0595] p 0.4733 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T3|2|flat | FADE | 67 (67) 196 | +0.0131 [-0.0706, +0.1010] p 0.4048 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T3|3|up | MOMENTUM | 81 (81) 94 | -0.0241 [-0.1002, +0.0564] p 0.7101 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T3|4|down | FADE | 35 (35) 40 | -0.0138 [-0.1057, +0.0911] p 0.6167 | BH False | routed-away
  L|NHL|NHL_PUCK_LINE|T3|4|flat | MODEL_FADE | 140 (123) 400 | -0.0014 [-0.0506, +0.0478] p 0.4713 | BH False | routed-away

```
