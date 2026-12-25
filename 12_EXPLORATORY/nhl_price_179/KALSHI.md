# W179.3 steps 5 and 6: the judged price against the market, 2025-26 (SPEC.md, amendment 3)

## Families (log loss per game; gap = ours minus the market's, negative means we are better; 95% by date)
| family | priced by | games | market | ours today | ours judged | gap today | gap judged |
|---|---|---|---|---|---|---|---|
| winner | Kalshi mid | 1309 | 0.6819 | 0.6839 | 0.6796 | +0.0020 [-0.0045, +0.0086] | -0.0023 [-0.0081, +0.0036] |
| winner | sportsbook close (stand-in) | 1309 | 0.6817 | 0.6839 | 0.6796 | +0.0022 [-0.0039, +0.0083] | -0.0021 [-0.0078, +0.0036] |
| total | sportsbook close (stand-in) | 1263 | 0.6891 | 0.6940 | 0.6918 | +0.0049 [-0.0003, +0.0101] | +0.0027 [-0.0025, +0.0081] |
| puck line | sportsbook close (stand-in) | 1309 | 0.6284 | 0.6319 | 0.6249 | +0.0035 [-0.0079, +0.0151] | -0.0035 [-0.0129, +0.0062] |

## By month
| month | games | Kalshi winner log loss | ours today | ours judged | margin rms gap to Kalshi, today | judged |
|---|---|---|---|---|---|---|
| 2025-10 | 180 | 0.6871 | 0.6781 | 0.6763 | 0.366 | 0.385 |
| 2025-11 | 223 | 0.6848 | 0.6897 | 0.6900 | 0.318 | 0.308 |
| 2025-12 | 226 | 0.6872 | 0.6860 | 0.6834 | 0.365 | 0.309 |
| 2026-01 | 240 | 0.6900 | 0.6945 | 0.6885 | 0.365 | 0.327 |
| 2026-02 | 74 | 0.6305 | 0.6372 | 0.6154 | 0.332 | 0.350 |
| 2026-03 | 241 | 0.6965 | 0.6953 | 0.6964 | 0.428 | 0.343 |
| 2026-04 | 125 | 0.6462 | 0.6629 | 0.6470 | 0.534 | 0.498 |

Whole season: margin rms gap 0.3875 today, 0.3537 judged; mean gap -0.0334 to -0.0371 (home minus away). Sd of home win probability: ours today 0.065, judged 0.089, Kalshi 0.094.

## What is still between our price and Kalshi's (after the judged version)
| rank | candidate (home minus away) | goals of margin per 1 sd | share of the gap's variance | t (by date) |
|---|---|---|---|---|
| 1 | same team missed again (its last 5 gaps; diagnosis only) | +0.201 | 0.328 | +25.8 |
| 2 | starter tonight minus previous starter | +0.132 | 0.141 | +15.5 |
| 3 | last season's goal margin | +0.127 | 0.130 | +12.6 |
| 4 | who is out (our absence margin, left over) | -0.102 | 0.084 | -11.7 |
| 5 | our margin late in the season (margin x share played) | -0.088 | 0.063 | -8.7 |
| 6 | size of our favourite (our expected margin) | -0.079 | 0.051 | -8.6 |
| 7 | this season's goal margin so far | +0.043 | 0.015 | +4.5 |
| 8 | days of rest | -0.019 | 0.003 | -2.2 |

## The one build: starter tonight minus previous starter
- Margin squared error against the judged version: +0.0011 [-0.0057, +0.0075]; by season 2022 -0.0040, 2023 +0.0154, 2024 -0.0026, 2025 -0.0044; **FAIL**. Weights by held-out season: +3.77, +8.31, +4.35, +2.27. Smallest change the rule could see: 0.0083.
- Kalshi: margin rms gap 0.3537 to 0.3465; winner log loss 0.6796 to 0.6794 (Kalshi 0.6819).
