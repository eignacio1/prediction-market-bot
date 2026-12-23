# Box task `desk_explore_how_read` — 20261223T071738Z_desk_explore_how_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T071738Z_desk_explore_how_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:22:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/desk_explore.py DESK-HOW --stdout-only`

```
[mem-wait] waited 0s; MemAvailable=425MB floor=250MB max_wait=40s
# EXPLORATORY — DESK-HOW round, 2026-12-23T07:22:05Z

EXPLORATORY | replay, theoretical, never a verdict and never execution evidence. Difference = candidate minus 'taker at the touch', $ per contract.
EXPLORATORY | counts: {'rows_read': 244488, 'no_position': 49860, 'opportunities': 59635, 'tape_window_opps': 339, 'sealed_not_computed': 130901}
EXPLORATORY | BH q=0.10 over 36 family x arm cells with >= 15 games. Survivors (both fill readings): none
EXPLORATORY | not explored (fields missing): none

## EXPLORATORY shortlist, ranked (top of 36 tested cells)

| label | rank | candidate | family / arm | games | n | diff (sure) | survivor |
|---|---|---|---|---|---|---|---|
| EXPLORATORY | 1 | cross_if_edge | NBA NBA_GAME_TOTAL / MODEL_FADE | 147 | 1625 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 2 | cross_if_edge | NBA NBA_SPREAD / MODEL_FADE | 77 | 198 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 3 | cross_if_edge | NBA NBA_TEAM_TOTAL / MODEL_FADE | 76 | 195 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 4 | cross_if_edge | NFL NFL_GAME_TOTAL / MODEL_FADE | 81 | 411 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 5 | cross_if_edge | NFL NFL_SPREAD / MODEL_FADE | 52 | 108 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 6 | cross_if_edge | NFL NFL_TEAM_TOTAL / MODEL_FADE | 73 | 336 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 7 | cross_if_edge | NHL NHL_GAME_TOTAL / MODEL_FADE | 227 | 525 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 8 | cross_if_edge | NHL NHL_MONEYLINE / MODEL_FADE | 191 | 802 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 9 | cross_if_edge | NHL NHL_PUCK_LINE / MODEL_FADE | 257 | 1609 | +0.0000 [+0.0000, +0.0000] | no |
| EXPLORATORY | 10 | cross_if_edge | NBA NBA_TEAM_TOTAL / FADE | 119 | 1102 | +0.0185 [-0.0179, +0.0525] | no |

## EXPLORATORY all cells

| label | candidate | family / arm | n | taken | games | unknown | baseline net | candidate net | diff (sure) | diff (maybe) |
|---|---|---|---|---|---|---|---|---|---|---|
| EXPLORATORY | cross_if_edge | ALL / ALL | 59635 | 21937 | 541 | 0 | +0.0083 | +0.0004 | -0.0079 [-0.0174, +0.0016] | -0.0079 [-0.0174, +0.0016] |
| EXPLORATORY | cross_if_edge | ALL / FADE | 12616 | 4796 | 535 | 0 | +0.0068 | -0.0005 | -0.0073 [-0.0237, +0.0084] | -0.0073 [-0.0237, +0.0084] |
| EXPLORATORY | cross_if_edge | ALL / MODEL_FADE | 5809 | 5809 | 510 | 0 | +0.0086 | +0.0086 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | ALL / MOMENTUM | 10156 | 2864 | 509 | 0 | +0.0121 | -0.0012 | -0.0132 [-0.0406, +0.0128] | -0.0132 [-0.0406, +0.0128] |
| EXPLORATORY | cross_if_edge | ALL / RIDE | 31054 | 8468 | 523 | 0 | +0.0076 | -0.0003 | -0.0079 [-0.0176, +0.0025] | -0.0079 [-0.0176, +0.0025] |
| EXPLORATORY | cross_if_edge | MLB MLB_GAME_TOTAL / FADE | 73 | 41 | 22 | 0 | +0.0471 | +0.0553 | +0.0082 [-0.0749, +0.0822] | +0.0082 [-0.0749, +0.0822] |
| EXPLORATORY | cross_if_edge | MLB MLB_GAME_TOTAL / RIDE | 162 | 40 | 22 | 0 | +0.0310 | -0.0029 | -0.0339 [-0.0819, +0.0157] | -0.0339 [-0.0819, +0.0157] |
| EXPLORATORY | cross_if_edge | MLB MLB_RUN_LINE / RIDE | 66 | 2 | 22 | 0 | +0.0590 | +0.0087 | -0.0503 [-0.1437, +0.0444] | -0.0503 [-0.1437, +0.0444] |
| EXPLORATORY | cross_if_edge | MLB MLB_TEAM_TOTAL / RIDE | 197 | 71 | 22 | 0 | +0.0088 | +0.0068 | -0.0020 [-0.0629, +0.0591] | -0.0020 [-0.0629, +0.0591] |
| EXPLORATORY | cross_if_edge | NBA NBA_GAME_TOTAL / FADE | 1730 | 589 | 142 | 0 | +0.0087 | -0.0020 | -0.0107 [-0.0489, +0.0236] | -0.0107 [-0.0489, +0.0236] |
| EXPLORATORY | cross_if_edge | NBA NBA_GAME_TOTAL / MODEL_FADE | 1625 | 1625 | 147 | 0 | -0.0017 | -0.0017 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NBA NBA_GAME_TOTAL / MOMENTUM | 3076 | 320 | 149 | 0 | +0.0183 | +0.0063 | -0.0119 [-0.0611, +0.0383] | -0.0119 [-0.0611, +0.0383] |
| EXPLORATORY | cross_if_edge | NBA NBA_GAME_TOTAL / RIDE | 1178 | 286 | 137 | 0 | -0.0022 | -0.0019 | +0.0004 [-0.0307, +0.0358] | +0.0004 [-0.0307, +0.0358] |
| EXPLORATORY | cross_if_edge | NBA NBA_SPREAD / FADE | 3227 | 1414 | 162 | 0 | +0.0148 | +0.0022 | -0.0127 [-0.0404, +0.0121] | -0.0127 [-0.0404, +0.0121] |
| EXPLORATORY | cross_if_edge | NBA NBA_SPREAD / MODEL_FADE | 198 | 198 | 77 | 0 | +0.0355 | +0.0355 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NBA NBA_SPREAD / MOMENTUM | 2601 | 1316 | 162 | 0 | +0.0160 | -0.0031 | -0.0191 [-0.0497, +0.0114] | -0.0191 [-0.0497, +0.0114] |
| EXPLORATORY | cross_if_edge | NBA NBA_TEAM_TOTAL / FADE | 1102 | 304 | 119 | 0 | -0.0194 | -0.0008 | +0.0185 [-0.0179, +0.0525] | +0.0185 [-0.0179, +0.0525] |
| EXPLORATORY | cross_if_edge | NBA NBA_TEAM_TOTAL / MODEL_FADE | 195 | 195 | 76 | 0 | +0.0282 | +0.0282 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NBA NBA_TEAM_TOTAL / MOMENTUM | 1999 | 581 | 139 | 0 | -0.0033 | -0.0107 | -0.0074 [-0.0502, +0.0362] | -0.0074 [-0.0502, +0.0362] |
| EXPLORATORY | cross_if_edge | NBA NBA_TEAM_TOTAL / RIDE | 1070 | 276 | 127 | 0 | -0.0041 | +0.0002 | +0.0043 [-0.0222, +0.0328] | +0.0043 [-0.0222, +0.0328] |
| EXPLORATORY | cross_if_edge | NFL NFL_GAME_TOTAL / FADE | 1040 | 502 | 87 | 0 | -0.0143 | -0.0316 | -0.0173 [-0.0599, +0.0229] | -0.0173 [-0.0599, +0.0229] |
| EXPLORATORY | cross_if_edge | NFL NFL_GAME_TOTAL / MODEL_FADE | 411 | 411 | 81 | 0 | -0.0094 | -0.0094 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NFL NFL_GAME_TOTAL / MOMENTUM | 309 | 124 | 72 | 0 | +0.0390 | +0.0149 | -0.0241 [-0.0933, +0.0424] | -0.0241 [-0.0933, +0.0424] |
| EXPLORATORY | cross_if_edge | NFL NFL_GAME_TOTAL / RIDE | 1562 | 537 | 87 | 0 | -0.0032 | -0.0001 | +0.0031 [-0.0258, +0.0348] | +0.0031 [-0.0258, +0.0348] |
| EXPLORATORY | cross_if_edge | NFL NFL_SPREAD / FADE | 694 | 356 | 84 | 0 | +0.0123 | -0.0318 | -0.0441 [-0.0934, +0.0081] | -0.0441 [-0.0934, +0.0081] |
| EXPLORATORY | cross_if_edge | NFL NFL_SPREAD / MODEL_FADE | 108 | 108 | 52 | 0 | +0.0004 | +0.0004 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NFL NFL_SPREAD / RIDE | 3236 | 857 | 87 | 0 | +0.0156 | +0.0012 | -0.0144 [-0.0409, +0.0129] | -0.0144 [-0.0409, +0.0129] |
| EXPLORATORY | cross_if_edge | NFL NFL_TEAM_TOTAL / FADE | 272 | 129 | 78 | 0 | -0.0089 | +0.0058 | +0.0148 [-0.0394, +0.0614] | +0.0148 [-0.0394, +0.0614] |
| EXPLORATORY | cross_if_edge | NFL NFL_TEAM_TOTAL / MODEL_FADE | 336 | 336 | 73 | 0 | -0.0014 | -0.0014 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NFL NFL_TEAM_TOTAL / MOMENTUM | 564 | 161 | 87 | 0 | +0.0109 | -0.0060 | -0.0169 [-0.0671, +0.0407] | -0.0169 [-0.0671, +0.0407] |
| EXPLORATORY | cross_if_edge | NFL NFL_TEAM_TOTAL / RIDE | 3704 | 1270 | 87 | 0 | +0.0031 | -0.0066 | -0.0097 [-0.0252, +0.0079] | -0.0097 [-0.0252, +0.0079] |
| EXPLORATORY | cross_if_edge | NHL NHL_GAME_TOTAL / FADE | 2880 | 982 | 260 | 0 | +0.0079 | +0.0061 | -0.0018 [-0.0420, +0.0357] | -0.0018 [-0.0420, +0.0357] |
| EXPLORATORY | cross_if_edge | NHL NHL_GAME_TOTAL / MODEL_FADE | 525 | 525 | 227 | 0 | +0.0130 | +0.0130 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NHL NHL_GAME_TOTAL / MOMENTUM | 1088 | 298 | 257 | 0 | +0.0133 | -0.0030 | -0.0163 [-0.0575, +0.0226] | -0.0163 [-0.0575, +0.0226] |
| EXPLORATORY | cross_if_edge | NHL NHL_GAME_TOTAL / RIDE | 17999 | 4281 | 265 | 0 | +0.0074 | -0.0013 | -0.0087 [-0.0225, +0.0054] | -0.0087 [-0.0225, +0.0054] |
| EXPLORATORY | cross_if_edge | NHL NHL_MONEYLINE / MODEL_FADE | 802 | 802 | 191 | 0 | +0.0350 | +0.0350 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NHL NHL_MONEYLINE / RIDE | 1594 | 667 | 251 | 0 | +0.0171 | +0.0152 | -0.0020 [-0.0485, +0.0428] | -0.0020 [-0.0485, +0.0428] |
| EXPLORATORY | cross_if_edge | NHL NHL_PUCK_LINE / FADE | 1598 | 479 | 176 | 0 | +0.0166 | +0.0142 | -0.0023 [-0.0586, +0.0553] | -0.0023 [-0.0586, +0.0553] |
| EXPLORATORY | cross_if_edge | NHL NHL_PUCK_LINE / MODEL_FADE | 1609 | 1609 | 257 | 0 | +0.0061 | +0.0061 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| EXPLORATORY | cross_if_edge | NHL NHL_PUCK_LINE / MOMENTUM | 519 | 64 | 222 | 0 | -0.0027 | +0.0000 | +0.0027 [-0.0509, +0.0508] | +0.0027 [-0.0509, +0.0508] |
| EXPLORATORY | cross_if_edge | NHL NHL_PUCK_LINE / RIDE | 286 | 181 | 166 | 0 | +0.0575 | +0.0456 | -0.0119 [-0.0446, +0.0223] | -0.0119 [-0.0446, +0.0223] |
| EXPLORATORY | rest_inside_60 | ALL / ALL | 0 | 0 | 0 | 59635 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | ALL / FADE | 0 | 0 | 0 | 12616 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | ALL / MODEL_FADE | 0 | 0 | 0 | 5809 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | ALL / MOMENTUM | 0 | 0 | 0 | 10156 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | ALL / RIDE | 0 | 0 | 0 | 31054 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | MLB MLB_GAME_TOTAL / FADE | 0 | 0 | 0 | 73 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | MLB MLB_GAME_TOTAL / RIDE | 0 | 0 | 0 | 162 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | MLB MLB_RUN_LINE / RIDE | 0 | 0 | 0 | 66 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | MLB MLB_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 197 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_GAME_TOTAL / FADE | 0 | 0 | 0 | 1730 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 1625 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 3076 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1178 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_SPREAD / FADE | 0 | 0 | 0 | 3227 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_SPREAD / MODEL_FADE | 0 | 0 | 0 | 198 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_SPREAD / MOMENTUM | 0 | 0 | 0 | 2601 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_TEAM_TOTAL / FADE | 0 | 0 | 0 | 1102 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 195 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 1999 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NBA NBA_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 1070 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_GAME_TOTAL / FADE | 0 | 0 | 0 | 1040 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 411 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 309 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1562 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_SPREAD / FADE | 0 | 0 | 0 | 694 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_SPREAD / MODEL_FADE | 0 | 0 | 0 | 108 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_SPREAD / RIDE | 0 | 0 | 0 | 3236 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_TEAM_TOTAL / FADE | 0 | 0 | 0 | 272 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 336 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 564 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NFL NFL_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 3704 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_GAME_TOTAL / FADE | 0 | 0 | 0 | 2880 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 525 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 1088 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 17999 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_MONEYLINE / MODEL_FADE | 0 | 0 | 0 | 802 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_MONEYLINE / RIDE | 0 | 0 | 0 | 1594 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_PUCK_LINE / FADE | 0 | 0 | 0 | 1598 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_PUCK_LINE / MODEL_FADE | 0 | 0 | 0 | 1609 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_PUCK_LINE / MOMENTUM | 0 | 0 | 0 | 519 | - | - | - | - |
| EXPLORATORY | rest_inside_60 | NHL NHL_PUCK_LINE / RIDE | 0 | 0 | 0 | 286 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | ALL / ALL | 0 | 0 | 0 | 59635 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | ALL / FADE | 0 | 0 | 0 | 12616 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | ALL / MODEL_FADE | 0 | 0 | 0 | 5809 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | ALL / MOMENTUM | 0 | 0 | 0 | 10156 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | ALL / RIDE | 0 | 0 | 0 | 31054 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | MLB MLB_GAME_TOTAL / FADE | 0 | 0 | 0 | 73 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | MLB MLB_GAME_TOTAL / RIDE | 0 | 0 | 0 | 162 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | MLB MLB_RUN_LINE / RIDE | 0 | 0 | 0 | 66 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | MLB MLB_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 197 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_GAME_TOTAL / FADE | 0 | 0 | 0 | 1730 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 1625 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 3076 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1178 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_SPREAD / FADE | 0 | 0 | 0 | 3227 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_SPREAD / MODEL_FADE | 0 | 0 | 0 | 198 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_SPREAD / MOMENTUM | 0 | 0 | 0 | 2601 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_TEAM_TOTAL / FADE | 0 | 0 | 0 | 1102 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 195 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 1999 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NBA NBA_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 1070 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_GAME_TOTAL / FADE | 0 | 0 | 0 | 1040 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 411 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 309 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1562 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_SPREAD / FADE | 0 | 0 | 0 | 694 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_SPREAD / MODEL_FADE | 0 | 0 | 0 | 108 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_SPREAD / RIDE | 0 | 0 | 0 | 3236 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_TEAM_TOTAL / FADE | 0 | 0 | 0 | 272 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 336 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 564 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NFL NFL_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 3704 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_GAME_TOTAL / FADE | 0 | 0 | 0 | 2880 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 525 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 1088 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 17999 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_MONEYLINE / MODEL_FADE | 0 | 0 | 0 | 802 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_MONEYLINE / RIDE | 0 | 0 | 0 | 1594 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_PUCK_LINE / FADE | 0 | 0 | 0 | 1598 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_PUCK_LINE / MODEL_FADE | 0 | 0 | 0 | 1609 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_PUCK_LINE / MOMENTUM | 0 | 0 | 0 | 519 | - | - | - | - |
| EXPLORATORY | rest_touch_20 | NHL NHL_PUCK_LINE / RIDE | 0 | 0 | 0 | 286 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | ALL / ALL | 0 | 0 | 0 | 59635 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | ALL / FADE | 0 | 0 | 0 | 12616 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | ALL / MODEL_FADE | 0 | 0 | 0 | 5809 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | ALL / MOMENTUM | 0 | 0 | 0 | 10156 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | ALL / RIDE | 0 | 0 | 0 | 31054 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | MLB MLB_GAME_TOTAL / FADE | 0 | 0 | 0 | 73 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | MLB MLB_GAME_TOTAL / RIDE | 0 | 0 | 0 | 162 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | MLB MLB_RUN_LINE / RIDE | 0 | 0 | 0 | 66 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | MLB MLB_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 197 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_GAME_TOTAL / FADE | 0 | 0 | 0 | 1730 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 1625 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 3076 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1178 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_SPREAD / FADE | 0 | 0 | 0 | 3227 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_SPREAD / MODEL_FADE | 0 | 0 | 0 | 198 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_SPREAD / MOMENTUM | 0 | 0 | 0 | 2601 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_TEAM_TOTAL / FADE | 0 | 0 | 0 | 1102 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 195 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 1999 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NBA NBA_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 1070 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_GAME_TOTAL / FADE | 0 | 0 | 0 | 1040 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 411 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 309 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1562 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_SPREAD / FADE | 0 | 0 | 0 | 694 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_SPREAD / MODEL_FADE | 0 | 0 | 0 | 108 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_SPREAD / RIDE | 0 | 0 | 0 | 3236 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_TEAM_TOTAL / FADE | 0 | 0 | 0 | 272 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 336 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 564 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NFL NFL_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 3704 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_GAME_TOTAL / FADE | 0 | 0 | 0 | 2880 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 525 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 1088 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 17999 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_MONEYLINE / MODEL_FADE | 0 | 0 | 0 | 802 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_MONEYLINE / RIDE | 0 | 0 | 0 | 1594 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_PUCK_LINE / FADE | 0 | 0 | 0 | 1598 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_PUCK_LINE / MODEL_FADE | 0 | 0 | 0 | 1609 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_PUCK_LINE / MOMENTUM | 0 | 0 | 0 | 519 | - | - | - | - |
| EXPLORATORY | rest_touch_300 | NHL NHL_PUCK_LINE / RIDE | 0 | 0 | 0 | 286 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | ALL / ALL | 0 | 0 | 0 | 59635 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | ALL / FADE | 0 | 0 | 0 | 12616 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | ALL / MODEL_FADE | 0 | 0 | 0 | 5809 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | ALL / MOMENTUM | 0 | 0 | 0 | 10156 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | ALL / RIDE | 0 | 0 | 0 | 31054 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | MLB MLB_GAME_TOTAL / FADE | 0 | 0 | 0 | 73 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | MLB MLB_GAME_TOTAL / RIDE | 0 | 0 | 0 | 162 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | MLB MLB_RUN_LINE / RIDE | 0 | 0 | 0 | 66 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | MLB MLB_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 197 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_GAME_TOTAL / FADE | 0 | 0 | 0 | 1730 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 1625 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 3076 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1178 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_SPREAD / FADE | 0 | 0 | 0 | 3227 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_SPREAD / MODEL_FADE | 0 | 0 | 0 | 198 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_SPREAD / MOMENTUM | 0 | 0 | 0 | 2601 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_TEAM_TOTAL / FADE | 0 | 0 | 0 | 1102 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 195 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 1999 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NBA NBA_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 1070 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_GAME_TOTAL / FADE | 0 | 0 | 0 | 1040 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 411 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 309 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 1562 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_SPREAD / FADE | 0 | 0 | 0 | 694 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_SPREAD / MODEL_FADE | 0 | 0 | 0 | 108 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_SPREAD / RIDE | 0 | 0 | 0 | 3236 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_TEAM_TOTAL / FADE | 0 | 0 | 0 | 272 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_TEAM_TOTAL / MODEL_FADE | 0 | 0 | 0 | 336 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_TEAM_TOTAL / MOMENTUM | 0 | 0 | 0 | 564 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NFL NFL_TEAM_TOTAL / RIDE | 0 | 0 | 0 | 3704 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_GAME_TOTAL / FADE | 0 | 0 | 0 | 2880 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_GAME_TOTAL / MODEL_FADE | 0 | 0 | 0 | 525 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_GAME_TOTAL / MOMENTUM | 0 | 0 | 0 | 1088 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_GAME_TOTAL / RIDE | 0 | 0 | 0 | 17999 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_MONEYLINE / MODEL_FADE | 0 | 0 | 0 | 802 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_MONEYLINE / RIDE | 0 | 0 | 0 | 1594 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_PUCK_LINE / FADE | 0 | 0 | 0 | 1598 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_PUCK_LINE / MODEL_FADE | 0 | 0 | 0 | 1609 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_PUCK_LINE / MOMENTUM | 0 | 0 | 0 | 519 | - | - | - | - |
| EXPLORATORY | rest_touch_60 | NHL NHL_PUCK_LINE / RIDE | 0 | 0 | 0 | 286 | - | - | - | - |


[stderr]
[desk_explore] MLB done, peak RSS 30 MB
[desk_explore] NBA done, peak RSS 97 MB
[desk_explore] NFL done, peak RSS 97 MB
[desk_explore] NHL done, peak RSS 110 MB

```
