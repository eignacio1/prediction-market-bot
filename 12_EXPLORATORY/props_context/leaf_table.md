# W175.5 leaf table (description only, EXPLORATORY)

## Sport averages

| sport | n | games | paid | mid | bid+1c |
|---|---|---|---|---|---|
| NFL | 1170 | 390 | 19.6 | 17.9 | +2.88 |
| NHL | 846 | 287 | 19.1 | 17.9 | +3.04 |

## All rows

Cents a contract. `diff` = bid+1c net minus the sport's other rows. BH = kept at 10% false discovery.

| sport | leaf | value | n | games | paid | mid | at mid | bid+1c | shrunk | se | diff | p | BH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFL | player_type | PIT-QB-QUICK | 45 | 45 | 13.3 | 11.5 | +1.80 | +2.39 | +2.88 | 4.98 | -0.96 | 0.853 | no |
| NFL | player_type | PIT-TE-SEAM | 41 | 39 | 19.5 | 20.2 | -0.66 | +0.26 | +2.88 | 6.10 | -3.19 | 0.610 | no |
| NFL | player_type | PIT-TE-VOL | 83 | 78 | 24.5 | 24.3 | +0.20 | +1.21 | +2.88 | 4.60 | -2.32 | 0.623 | no |
| NFL | player_type | PIT-TE-YAC | 44 | 41 | 22.7 | 16.9 | +5.85 | +7.37 | +2.88 | 6.79 | +4.29 | 0.536 | no |
| NFL | player_type | PIT-WR-SLOT | 51 | 51 | 14.2 | 16.1 | -1.82 | -0.72 | +2.88 | 4.57 | -4.27 | 0.379 | no |
| NFL | player_type | PIT-WR-VERT | 123 | 108 | 24.9 | 19.4 | +5.44 | +6.33 | +2.88 | 3.82 | +3.55 | 0.397 | no |
| NFL | player_type | PIT-WR-VOL | 125 | 114 | 29.8 | 29.5 | +0.33 | +1.85 | +2.88 | 4.07 | -1.70 | 0.687 | no |
| NFL | player_type | PIT-WR-YAC | 89 | 82 | 22.5 | 18.8 | +3.65 | +4.58 | +2.88 | 4.36 | +1.43 | 0.755 | no |
| NFL | role (repeat) | depth | 506 | 229 | 14.9 | 15.6 | -0.66 | +0.40 | +0.83 | 1.43 | -5.70 | 0.133 | no |
| NFL | role (repeat) | star | 186 | 139 | 31.3 | 26.3 | +5.07 | +6.10 | +4.37 | 3.34 | +5.70 | 0.133 | no |
| NFL | opp_defence | leaky | 146 | 82 | 22.1 | 18.6 | +3.53 | +5.40 | +2.88 | 3.07 | +3.35 | 0.316 | no |
| NFL | opp_defence | neutral | 774 | 311 | 18.8 | 17.9 | +0.85 | +1.93 | +2.88 | 1.32 | -2.04 | 0.407 | no |
| NFL | opp_defence | tight | 154 | 83 | 18.4 | 17.0 | +1.42 | +2.61 | +2.88 | 2.91 | +0.13 | 0.967 | no |
| NFL | fav (repeat) | favourite | 333 | 204 | 18.7 | 19.1 | -0.39 | +0.64 | +2.76 | 1.83 | -2.81 | 0.329 | no |
| NFL | fav (repeat) | underdog | 348 | 207 | 20.3 | 17.9 | +2.36 | +3.45 | +2.90 | 2.04 | +2.81 | 0.329 | no |
| NFL | usage_trend | down | 179 | 124 | 19.8 | 18.9 | +0.95 | +2.12 | +2.88 | 2.71 | -0.21 | 0.953 | no |
| NFL | usage_trend | flat | 103 | 89 | 21.4 | 19.4 | +2.04 | +2.93 | +2.88 | 3.75 | +0.87 | 0.842 | no |
| NFL | usage_trend | up | 186 | 136 | 21.8 | 21.0 | +0.86 | +2.00 | +2.88 | 2.87 | -0.42 | 0.912 | no |
| NHL | player_type | PIT-NHL-D-MIN | 61 | 58 | 11.5 | 8.8 | +2.65 | +4.08 | +3.04 | 4.03 | +0.82 | 0.848 | no |
| NHL | player_type | PIT-NHL-D-OFF | 48 | 46 | 12.7 | 10.3 | +2.35 | +3.87 | +3.04 | 4.92 | +0.58 | 0.907 | no |
| NHL | player_type | PIT-NHL-F-DEF | 117 | 102 | 14.6 | 14.2 | +0.40 | +2.39 | +3.04 | 3.10 | -1.09 | 0.748 | no |
| NHL | player_type | PIT-NHL-F-PHYS | 55 | 53 | 7.8 | 10.5 | -2.75 | -0.75 | +3.04 | 3.62 | -4.37 | 0.260 | no |
| NHL | player_type | PIT-NHL-F-PP | 173 | 140 | 24.3 | 25.4 | -1.11 | +0.90 | +3.04 | 3.30 | -3.08 | 0.406 | no |
| NHL | player_type | PIT-NHL-F-SLOT | 105 | 95 | 23.2 | 19.8 | +3.43 | +5.61 | +3.04 | 4.17 | +2.62 | 0.551 | no |
| NHL | player_type | PIT-NHL-F-VOL | 204 | 159 | 26.1 | 22.2 | +3.90 | +5.80 | +3.04 | 3.10 | +3.31 | 0.329 | no |
| NHL | role (repeat) | depth | 521 | 246 | 17.2 | 14.5 | +2.66 | +4.74 | +3.04 | 1.64 | +2.34 | 0.500 | no |
| NHL | role (repeat) | star | 220 | 166 | 27.7 | 27.2 | +0.51 | +2.40 | +3.04 | 3.09 | -2.34 | 0.500 | no |
| NHL | opp_defence | leaky | 99 | 59 | 19.2 | 18.2 | +1.02 | +3.23 | +3.04 | 3.82 | -0.13 | 0.974 | no |
| NHL | opp_defence | neutral | 630 | 258 | 19.0 | 18.0 | +1.00 | +2.89 | +3.04 | 1.54 | -1.96 | 0.552 | no |
| NHL | opp_defence | tight | 93 | 46 | 22.7 | 17.4 | +5.25 | +6.58 | +3.04 | 4.71 | +3.64 | 0.454 | no |
| NHL | fav (repeat) | favourite | 372 | 218 | 20.9 | 19.1 | +1.84 | +3.73 | +3.04 | 2.02 | -0.95 | 0.753 | no |
| NHL | fav (repeat) | underdog | 360 | 220 | 19.9 | 17.4 | +2.51 | +4.68 | +3.04 | 2.22 | +0.95 | 0.753 | no |
| NHL | usage_trend | down | 117 | 98 | 19.9 | 14.5 | +5.41 | +7.64 | +3.04 | 3.71 | +4.04 | 0.325 | no |
| NHL | usage_trend | flat | 454 | 227 | 20.8 | 19.4 | +1.38 | +3.48 | +3.04 | 1.98 | -2.24 | 0.486 | no |
| NHL | usage_trend | up | 132 | 104 | 20.7 | 18.7 | +2.04 | +4.02 | +3.04 | 3.52 | -0.31 | 0.937 | no |

## Cheap rows (mid 20c or less)

Cents a contract. `diff` = bid+1c net minus the sport's other rows. BH = kept at 10% false discovery.

| sport | leaf | value | n | games | paid | mid | at mid | bid+1c | shrunk | se | diff | p | BH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFL | player_type | PIT-WR-VERT | 63 | 60 | 16.5 | 12.3 | +4.22 | +5.30 | +3.07 | 4.52 | +1.89 | 0.697 | no |
| NFL | player_type | PIT-WR-YAC | 55 | 53 | 21.8 | 13.8 | +7.98 | +9.09 | +3.07 | 5.63 | +6.18 | 0.287 | no |
| NFL | role (repeat) | depth | 358 | 201 | 9.9 | 10.6 | -0.69 | +0.22 | +0.31 | 1.50 | -13.55 | 0.019 | no |
| NFL | role (repeat) | star | 53 | 50 | 27.0 | 14.2 | +12.80 | +13.77 | +10.44 | 5.78 | +13.55 | 0.019 | no |
| NFL | opp_defence | leaky | 83 | 61 | 13.3 | 10.7 | +2.58 | +4.30 | +3.07 | 3.42 | +1.70 | 0.643 | no |
| NFL | opp_defence | neutral | 482 | 266 | 12.7 | 11.1 | +1.60 | +2.59 | +3.07 | 1.52 | -0.81 | 0.778 | no |
| NFL | opp_defence | tight | 100 | 69 | 12.4 | 10.7 | +1.64 | +2.65 | +3.07 | 3.47 | -0.19 | 0.960 | no |
| NFL | fav (repeat) | favourite | 188 | 140 | 8.6 | 10.9 | -2.29 | -1.38 | -0.51 | 1.94 | -6.42 | 0.045 | no |
| NFL | fav (repeat) | underdog | 214 | 157 | 15.2 | 11.1 | +4.09 | +5.04 | +4.48 | 2.50 | +6.42 | 0.045 | no |
| NFL | usage_trend | down | 101 | 84 | 11.4 | 10.7 | +0.66 | +1.70 | +3.07 | 3.16 | -0.57 | 0.887 | no |
| NFL | usage_trend | flat | 57 | 53 | 17.7 | 11.8 | +5.92 | +7.07 | +3.07 | 4.93 | +6.52 | 0.210 | no |
| NFL | usage_trend | up | 92 | 80 | 10.4 | 12.2 | -1.79 | -0.71 | +3.07 | 3.07 | -4.34 | 0.295 | no |
| NHL | player_type | PIT-NHL-D-MIN | 58 | 55 | 12.1 | 8.1 | +3.96 | +5.33 | +4.83 | 4.18 | +0.23 | 0.959 | no |
| NHL | player_type | PIT-NHL-D-OFF | 47 | 45 | 13.0 | 10.1 | +2.88 | +4.43 | +4.83 | 5.00 | -0.77 | 0.883 | no |
| NHL | player_type | PIT-NHL-F-DEF | 102 | 91 | 12.8 | 12.4 | +0.41 | +2.51 | +4.83 | 3.26 | -3.30 | 0.369 | no |
| NHL | player_type | PIT-NHL-F-PHYS | 53 | 51 | 8.1 | 10.1 | -1.98 | +0.08 | +4.83 | 3.71 | -5.66 | 0.167 | no |
| NHL | player_type | PIT-NHL-F-SLOT | 57 | 53 | 19.6 | 14.1 | +5.44 | +8.02 | +4.83 | 5.16 | +3.28 | 0.538 | no |
| NHL | player_type | PIT-NHL-F-VOL | 92 | 83 | 21.7 | 14.6 | +7.10 | +9.29 | +4.83 | 4.36 | +5.14 | 0.269 | no |
| NHL | role (repeat) | depth | 403 | 218 | 15.1 | 11.5 | +3.61 | +5.73 | +4.83 | 1.75 | +0.10 | 0.988 | no |
| NHL | role (repeat) | star | 41 | 37 | 19.5 | 16.3 | +3.23 | +5.63 | +4.83 | 6.43 | -0.10 | 0.988 | no |
| NHL | opp_defence | leaky | 60 | 40 | 11.7 | 12.8 | -1.09 | +1.28 | +4.72 | 4.22 | -4.30 | 0.345 | no |
| NHL | opp_defence | neutral | 385 | 211 | 16.1 | 11.8 | +4.29 | +6.28 | +5.04 | 1.84 | +5.01 | 0.141 | no |
| NHL | opp_defence | tight | 62 | 37 | 11.4 | 11.3 | +0.10 | +1.26 | +4.71 | 4.05 | -4.35 | 0.308 | no |
| NHL | fav (repeat) | favourite | 207 | 146 | 16.1 | 11.8 | +4.32 | +6.33 | +4.83 | 2.44 | +0.65 | 0.850 | no |
| NHL | fav (repeat) | underdog | 231 | 163 | 15.4 | 12.0 | +3.38 | +5.68 | +4.83 | 2.45 | -0.65 | 0.850 | no |
| NHL | usage_trend | down | 91 | 79 | 18.0 | 11.3 | +6.68 | +9.09 | +4.83 | 4.27 | +3.14 | 0.503 | no |
| NHL | usage_trend | flat | 245 | 165 | 15.2 | 12.1 | +3.11 | +5.36 | +4.83 | 2.33 | -3.15 | 0.409 | no |
| NHL | usage_trend | up | 77 | 68 | 18.3 | 12.6 | +5.67 | +7.82 | +4.83 | 4.23 | +1.45 | 0.760 | no |

## Sample a forward test needs (80% power, one-sided 5%, clustered by game)

Games to see a 5c and a 10c bid+1c net above zero inside one cheap value, at that value's own spread.

| sport | leaf | value | rows per game | games for 5c | games for 10c |
|---|---|---|---|---|---|
| NFL | role | star | 1.1 | 439 | 110 |
| NFL | usage_trend | flat | 1.1 | 330 | 83 |
| NFL | fav | underdog | 1.4 | 229 | 57 |
| NFL | player_type | PIT-WR-YAC | 1.0 | 423 | 106 |
| NHL | player_type | PIT-NHL-F-VOL | 1.1 | 406 | 102 |
| NHL | opp_defence | neutral | 1.8 | 179 | 45 |
