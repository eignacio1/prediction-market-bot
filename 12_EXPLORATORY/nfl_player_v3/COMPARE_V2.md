# W160.5 v3 player layer vs board_v2 layer, 2025 week 15 (16 games, n=8000 draws, anchored to the closing line)

Model against model, same roster (point in time: games before the week), neutral weather / matchup. NOT scored against outcomes.

| stat | v1 gate | players | mean v3 | mean v2 | v3/v2 | corr(v3, v2) across players | mean |P(v3) - P(v2)| at k = round(v2 mean) |
|---|---|---|---|---|---|---|---|
| PASSATT | pass | 32 | 34.05 | 31.81 | 1.07 | 0.29 | 0.210 |
| PASSCOMP | pass | 32 | 21.91 | 20.44 | 1.07 | 0.51 | 0.190 |
| PASSYDS | FAILED (v1 disabled) | 32 | 229.65 | 226.51 | 1.01 | 0.77 | 0.149 |
| PASSTDS | FAILED (v1 disabled) | 32 | 1.46 | 1.39 | 1.05 | 0.95 | 0.101 |
| REC | pass | 223 | 2.63 | 2.79 | 0.95 | 0.99 | 0.040 |
| RECYDS | FAILED (v1 disabled) | 223 | 27.69 | 29.58 | 0.94 | 0.93 | 0.108 |
| RSHATT | pass | 122 | 6.10 | 6.85 | 0.89 | 0.99 | 0.097 |
| RSHYDS | FAILED (v1 disabled) | 122 | 25.47 | 29.99 | 0.85 | 0.95 | 0.117 |
| RRYDS | pass | 235 | 39.68 | 46.18 | 0.86 | 0.92 | 0.086 |
| TD | pass | 235 | 0.30 | 0.27 | 1.09 | 0.71 | 0.066 |

Read: a ratio near 1 and a high correlation mean the two models agree on who gets how much; a gap in the ratio is a level difference to
be scored against actuals by a PREREG (PREREG_DRAFT_NFL_PROPS_FASTLANE_1), not a verdict here.
