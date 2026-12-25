# W179.3 step 4: form and who is out in one price (SPEC.md)

Games 5248. Changes are with the version minus today's engine (negative is better). Leave one season out; 95% by date.

| version | margin sq. error | seasons below 0 | total log loss | seasons below 0 | winner log loss | rule |
|---|---|---|---|---|---|---|
| JUDGED: form + absences, skater capped | -0.0807 [-0.1215, -0.0403] | 4/4 | -0.00172 [-0.00325, -0.00016] | 4/4 | -0.00429 [-0.00651, -0.00195] | PASS |
| listed: form alone | -0.0706 [-0.1066, -0.0346] | 4/4 | -0.00010 [-0.00040, +0.00021] | 2/4 | -0.00367 [-0.00575, -0.00160] | n/a |
| listed: absences alone, skater capped | -0.0146 [-0.0324, +0.0032] | 4/4 | -0.00162 [-0.00315, -0.00008] | 4/4 | -0.00082 [-0.00184, +0.00015] | n/a |
| listed: form + absences, skater uncapped | -0.0822 [-0.1225, -0.0421] | 4/4 | -0.00201 [-0.00370, -0.00031] | 4/4 | -0.00436 [-0.00661, -0.00202] | n/a |

Smallest gain these games could show (80% power, one-sided 5%): margin sq. error 0.0500, total log loss 0.00202, winner log loss 0.00287.

## Judged version by season
| season | margin sq. error | total log loss | winner log loss | w | form weight | absence weight, margin | absence weight, total |
|---|---|---|---|---|---|---|---|
| 2022 | -0.0754 [-0.1482, -0.0004] | -0.00197 [-0.00455, +0.00065] | -0.00353 [-0.00748, +0.00054] | 0.25 | +1.13 | +1.43 | +2.05 |
| 2023 | -0.1065 [-0.1834, -0.0257] | -0.00122 [-0.00453, +0.00210] | -0.00610 [-0.01025, -0.00181] | 0.25 | +1.02 | +1.84 | +2.17 |
| 2024 | -0.0756 [-0.1507, -0.0015] | -0.00199 [-0.00571, +0.00168] | -0.00323 [-0.00767, +0.00105] | 0.25 | +1.15 | +1.26 | +2.24 |
| 2025 | -0.0656 [-0.1622, +0.0330] | -0.00171 [-0.00452, +0.00105] | -0.00431 [-0.00992, +0.00136] | 0.25 | +1.16 | +2.09 | +2.08 |

## Goals likelihood (regulation goals, both sides; change per game)
- JUDGED: form + absences, skater capped: -0.00755 [-0.01125, -0.00377]
- listed: form alone: -0.00483 [-0.00782, -0.00197]
- listed: absences alone, skater capped: -0.00306 [-0.00523, -0.00092]
- listed: form + absences, skater uncapped: -0.00795 [-0.01173, -0.00410]

## The second ruler: distance to Kalshi, 2025-26, goals of margin
| version | games | rms gap before | after | slope of gap on the margin shift | t (by date) |
|---|---|---|---|---|---|
| JUDGED: form + absences, skater capped | 1309 | 0.3875 | 0.3615 | +0.58 | +24.4 |
| listed: form alone | 1309 | 0.3875 | 0.3437 | +0.69 | +22.3 |
| listed: absences alone, skater capped | 1309 | 0.3875 | 0.3870 | +0.51 | +7.5 |
| listed: form + absences, skater uncapped | 1309 | 0.3875 | 0.3576 | +0.60 | +24.9 |
