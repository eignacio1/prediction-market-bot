# W186.2 step 3: the price with no absences, with the chance, and with who really played

Games 5248. Log loss, change against **unknown** (negative is better), 95% by date. Old injury file: its four days (12-26..29) have no game in the store (it ends 11-01): n/a.

| family | unknown (level) | last-game chance | who really played |
|---|---|---|---|
| winner | 0.66583 | +0.00022 [-0.00034, +0.00082] | -0.00099 [-0.00225, +0.00023] |
| spreads | 0.54714 | +0.00041 [-0.00006, +0.00091] | -0.00060 [-0.00163, +0.00041] |
| totals | 0.61290 | -0.00010 [-0.00052, +0.00032] | -0.00049 [-0.00118, +0.00020] |
| team totals | 0.60740 | +0.00018 [-0.00017, +0.00054] | -0.00074 [-0.00142, -0.00005] |

All families summed: the chance gains -0.00072 [-0.00215, +0.00067], who really played gains +0.00281 [-0.00002, +0.00565].
**Kept -26%** of the ceiling's gain (middle 95% of resamples -335% to 192%; the ceiling gain was zero or below in 2.9% of them).

Unknown (form alone) against today's engine with nothing: -0.00920 [-0.01350, -0.00491].

## Summed change against unknown, by season

| season | chance | ceiling |
|---|---|---|
| 2022 | -0.00113 [-0.00215, -0.00012] | -0.00592 [-0.00934, -0.00254] |
| 2023 | +0.00091 [-0.00205, +0.00381] | +0.00087 [-0.00564, +0.00769] |
| 2024 | -0.00007 [-0.00194, +0.00178] | -0.00754 [-0.01208, -0.00296] |
| 2025 | +0.00317 [-0.00119, +0.00771] | +0.00135 [-0.00622, +0.00903] |

## Weights per judged season (absences: margin, total)

| season | chance | ceiling |
|---|---|---|
| 2022 | +0.32, +0.73 | +1.50, +1.27 |
| 2023 | +1.16, +0.99 | +2.15, +1.53 |
| 2024 | +0.35, +1.12 | +1.39, +1.11 |
| 2025 | +1.85, +0.64 | +2.69, +1.08 |

Live weights (all four): w 0.25, form 1.145, abs_margin 0.910, abs_total 0.866.
Size of the move against unknown, per game: margin rms 0.074 goals, total rms 0.063.
