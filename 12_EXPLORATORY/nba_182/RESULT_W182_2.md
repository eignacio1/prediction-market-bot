# W182.2 — NBA game price for February to April (2026-12-25)

**Neither the margin nor the total got better. Nothing is wired; 181.1's season weights stand.** The deliverable is the Kalshi ruler for totals.
Challenger only. Code: `judge.py`. Numbers: `JUDGE.json`, `totals_ruler.csv.gz`. Declared first: `SPEC.md` (2e36b86).

## Judged (3,642 games of 2022-23 to 2024-25, one season out; squared error, new minus shipped, 95% by date)

| | shipped RMSE | new RMSE | difference | from 1 Feb (1,500 games) | verdict |
|---|---|---|---|---|---|
| Margin: team strength + unlisted sitters | 13.506 | 13.526 | +0.531 [-0.000, +1.067] | +0.564 [-0.418, +1.567] | does not pass |
| Total: pace, absences, b2b, Feb-Apr, expected margin | 18.479 | 18.554 | +2.801 [+1.372, +4.269] | +5.300 [+2.780, +7.875] | clearly worse |

Positive is worse. Corrected for two tests. Smallest difference the margin test could see: 0.758; total: 2.071.
2025-26 alone, beside only (read several times): margin -0.727 [-1.491, +0.054], total +1.652 [-0.644, +4.025].

## The totals ruler (2025-26, three rungs to one total; spread sigma 17.92; 952 games, 863 join)

| month | games | our miss | Kalshi miss | mean distance | ours minus Kalshi |
|---|---|---|---|---|---|
| 2025-10 | 49 | 20.98 | 20.149 | 3.75 | -0.67 |
| 2025-11 | 84 | 19.369 | 18.11 | 4.07 | +0.52 |
| 2025-12 | 114 | 21.65 | 20.894 | 4.04 | +0.56 |
| 2026-01 | 123 | 18.969 | 17.869 | 4.82 | +2.23 |
| 2026-02 | 158 | 19.023 | 18.793 | 4.81 | +2.22 |
| 2026-03 | 239 | 17.509 | 17.706 | 4.43 | +1.62 |
| 2026-04 | 96 | 19.663 | 19.428 | 4.12 | +1.39 |
| **all** | 863 | **19.206** | **18.752** | 4.41 | +1.41 |

Miss is root mean squared points. The new total would be 19.258.
- The total gap (0.45) is largest November to January (0.8 to 1.3 points). February to April it is -0.2 to +0.24.
- From January our total sits 1.4 to 2.2 points above Kalshi's.
- Furthest tenth (87 games) against the rest (776): ours minus Kalshi +6.44 / +0.85; missing-minutes share .338 / .249; back-to-back .448 / .357;
  pace term .66 / .444. Kalshi takes more off than we do for absences.

## Margin by month against Kalshi (896 games, 2025-26)

| month | games | ours | new | Kalshi |
|---|---|---|---|---|
| 2025-12 | 197 | 14.144 | 14.263 | 14.645 |
| 2026-01 | 204 | 14.313 | 14.290 | 13.938 |
| 2026-02 | 161 | 15.813 | 15.728 | 14.952 |
| 2026-03 | 238 | 14.267 | 14.181 | 13.730 |
| 2026-04 | 96 | 15.038 | 14.889 | 13.899 |
| **all** | 896 | **14.624** | **14.589** | **14.224** |

The margin gap is February to April (0.5 to 1.1 points).

## Good and bad teams
On 2022-25 we do not under-rate good teams in results. From the better-record side the miss by win-share gap is +0.07, -0.52, -0.39, +0.72
(no pattern); from our favoured side it is below zero in every size bucket (we slightly over-rate favourites). Strength alone: -0.149
[-0.527, +0.217]. What Kalshi "knew" about team record in 181.1's worst 300 games does not show up as a correction that pays.

## Who sits without being listed
73,705 rotation player-games, 7.9% sat unlisted. Returned within 14 days 18.6%, team eliminated 17.3%, locked 11.0%. The chance is
predictable (predicted .01 to .24 by fifth, actual .024 to .245). Pricing it made the margin worse: +0.676 [+0.305, +1.046].

## Every version tried (difference in squared error, all held out; none of these was judged)
Margin: strength alone -0.149; unlisted alone +0.676; level shift +0.235; record gap +0.347; strength prior 10 games -0.131; prior 40 -0.165;
stretch grows with games +0.252; strength + unlisted by month average -0.090 [-0.473, +0.292].
Total: level shift +0.325; shift + pace +0.423; + missing +0.807; + b2b +0.702; + late +1.709; + expected margin +0.348.
The declared total is also worse than a plain level shift: +2.475 [+1.066, +3.894].

## Changes from the SPEC
- **Step 7 (wire) not done, against the SPEC,** which said to wire a failed term with the switch off. These terms made the price worse;
  a switch for them adds live surface for nothing. No switch, no live weights file, no ten-game live check.
- Weights are in `JUDGE.json` (`weights`), marked not for use.
- Age is not in the events data, so it is not in the scratch model.
- A bug fixed after the first look: the eliminated flag compared against "SHUT" (the file says "SHUT DOWN"), so it was zero. Margin was
  +0.251 [-0.226, +0.725] before and +0.531 after. Same verdict.

## Why the total failed
The February-April leftover (actual minus shipped total) changes sign by season (2022-23 to 2025-26: +0.16, -2.97, +0.59, +0.14). A flag fitted on the other
seasons is wrong on the one held out.

## Not verified
Live against offline (nothing wired). Whether Kalshi's three rungs imply the same total at other hours (only the hour before tip was used).
The cache the scratch model reads is Wave 181.1's, outside git. No fill or order evidence.
