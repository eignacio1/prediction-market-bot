# W179.3 step 3: form on the margin (SPEC.md)

Games 5248. Change = margin squared error with form minus without (goals^2, negative is better); leave one season out; 95% by date.

| version | pooled change | 2022-23 | 2023-24 | 2024-25 | 2025-26 | rule | weight by held-out season |
|---|---|---|---|---|---|---|---|
| v1 raw residual (listed) | -0.0343 [-0.0601, -0.0091] | -0.0280 | -0.0349 | -0.0314 | -0.0429 | n/a | w=1 b=+0.49, w=1 b=+0.48, w=1 b=+0.49, w=1 b=+0.46 |
| v2 luck trusted less (judged) | -0.0706 [-0.1066, -0.0346] | -0.0549 | -0.1054 | -0.0500 | -0.0720 | PASS | w=0.25 b=+1.16, w=0.25 b=+1.05, w=0.25 b=+1.17, w=0.25 b=+1.16 |

## The second ruler: distance to Kalshi, 2025-26, goals of margin (weights from 2022-23..2024-25 results; Kalshi never fits anything)
| version | games | sd of the shift | rms gap before | after | slope of gap on shift | t (by date) | smallest change the pass rule could see |
|---|---|---|---|---|---|---|---|
| v1 raw residual (listed) | 1309 | 0.185 | 0.3875 | 0.3336 | +1.07 | +22.9 | 0.0320 |
| v2 luck trusted less (judged) | 1309 | 0.267 | 0.3875 | 0.3437 | +0.69 | +22.3 | 0.0454 |
