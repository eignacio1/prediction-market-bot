# W178.5 run

Games 5248; team-games with a positive-value skater out (clean set): 87%; mean skaters 2.51; mean missing value 0.071 goals (90th pct 0.159, max 0.670).

## judged (netted, one b): b by held-out season 1.63, 2.05, 1.80, 1.85
rms move in win probability 0.0214; rms goals shift per side 0.099; largest 0.350
| slice | games | winner log loss change [95% by date] | total log loss change [95% by date] |
|---|---|---|---|
| 2022-26 | 5248 | -0.00092 [-0.00212, +0.00022] | -0.00178 [-0.00322, -0.00034] |
| 2022-23 | 1312 | -0.00059 [-0.00229, +0.00104] | -0.00216 [-0.00423, +0.00002] |
| 2023-24 | 1312 | -0.00041 [-0.00273, +0.00200] | -0.00113 [-0.00439, +0.00204] |
| 2024-25 | 1312 | -0.00148 [-0.00405, +0.00109] | -0.00188 [-0.00535, +0.00146] |
| 2025-26 (latest, apart) | 1312 | -0.00122 [-0.00392, +0.00151] | -0.00195 [-0.00457, +0.00065] |

**PASS RULE: FAIL**: winner -0.00092 [-0.00212, +0.00022]; seasons below zero 4/4; pooled total -0.00178.
Smallest winner log-loss gain these 5248 games could show at this model's spread (80% power, one-sided 2.5%): 0.00165.

## listed: raw missing value: b by held-out season 1.11, 1.30, 1.33, 1.49
rms move in win probability 0.0190; rms goals shift per side 0.091; largest 0.350
| slice | games | winner log loss change [95% by date] | total log loss change [95% by date] |
|---|---|---|---|
| 2022-26 | 5248 | -0.00072 [-0.00174, +0.00025] | -0.00129 [-0.00266, +0.00007] |
| 2022-23 | 1312 | +0.00025 [-0.00130, +0.00182] | -0.00373 [-0.00579, -0.00161] |
| 2023-24 | 1312 | -0.00135 [-0.00316, +0.00041] | -0.00080 [-0.00321, +0.00165] |
| 2024-25 | 1312 | -0.00068 [-0.00291, +0.00161] | -0.00021 [-0.00372, +0.00307] |
| 2025-26 (latest, apart) | 1312 | -0.00111 [-0.00359, +0.00132] | -0.00043 [-0.00340, +0.00253] |

## listed: separate off/def b: b by held-out season 1.67/1.54, 3.07/1.31, 2.51/1.63, 2.67/1.07
rms move in win probability 0.0250; rms goals shift per side 0.117; largest 0.350
| slice | games | winner log loss change [95% by date] | total log loss change [95% by date] |
|---|---|---|---|
| 2022-26 | 5248 | -0.00080 [-0.00221, +0.00060] | -0.00155 [-0.00336, +0.00024] |
| 2022-23 | 1312 | -0.00059 [-0.00232, +0.00107] | -0.00228 [-0.00439, -0.00006] |
| 2023-24 | 1312 | -0.00051 [-0.00334, +0.00246] | -0.00006 [-0.00413, +0.00403] |
| 2024-25 | 1312 | -0.00159 [-0.00461, +0.00147] | -0.00212 [-0.00656, +0.00210] |
| 2025-26 (latest, apart) | 1312 | -0.00049 [-0.00379, +0.00287] | -0.00175 [-0.00522, +0.00165] |

## Second reading (does not change the pass rule): goals likelihood, all four seasons
b = 1.799, se 0.327 (ignores clustering), 95% 1.16 to 2.44. b = 1 means a missing goal of value costs a goal.

## l25 (form, reported only)
Margin miss per unit of l25: +0.48 [+0.30, +0.67]; correlation +0.0729; l25 sd 0.386 goals.
