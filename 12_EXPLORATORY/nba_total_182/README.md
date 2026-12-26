# The NBA total, built the way it should have been (window pilot, 2026-12-25)

W182.2 added five straight-line corrections to the leftover error of our shipped total and got a clearly worse price. That was the window's design. This is the model an NBA totals
desk starts from: possessions times points per possession, moving through the season. First build, about 60 lines, no absences yet. Same 3,642 games.

| Total, typical miss in points | 2022-23 to 2024-25 (3,642) | 2025-26 beside (863 with a Kalshi total) | Distance to Kalshi |
|---|---|---|---|
| shipped today | 18.479 | 19.206 | 4.41 |
| W182.2's corrections | 18.554 | 19.258 | |
| this model alone | 18.482 | 19.145 | 4.09 |
| **shipped moved about half way to it** | **18.403** | **19.111** | **3.95** |
| Kalshi | | 18.752 | |

Squared error, blend minus shipped: **-2.80 [-4.88, -0.79]**, 95% by date. From 1 February: -1.87 [-4.95, +1.24], not clear. 2025-26: -3.34 [-6.95, +0.60], not clear.

**Read with care.** The judged seasons were already opened by W182.2 and by this pilot (two versions looked at: alone and blended). Settings came from 2021-22 only. It runs 2.9 points high
in 2022-23 and 1.7 in 2024-25: the league level is not right yet. Nothing here is wired.
**Truth check:** the totals this is graded on equal ESPN's on 4,855 of 4,855 games matched on the same day.
