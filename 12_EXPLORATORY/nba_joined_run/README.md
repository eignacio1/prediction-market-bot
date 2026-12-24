# The Wave 177 joined run (SW-12, 2026-12-24)

**Last reviewed:** 2026-12-24. EXPLORATORY, descriptive, nothing ordered. 2025-26 regular season; the season has been read before.

**What it says.** Telling the engine who is playing closes about 40% of its gap to Kalshi (winner Brier gap .0180 to .0108, spread .0242 to .0153,
an hour before tip, 896 and 750 games). It still does not pay to bet its disagreements: -2.5c a contract on winners, -3.3c on spreads.
**What is left is mostly one thing: from February the engine stops recognising the teams.** (`gap_anatomy.json`)

| 2025-26 | Dec | Jan | Feb | Mar | Apr |
|---|---|---|---|---|---|
| engine Brier (winner) | .2407 | .2207 | .2031 | .1748 | .1690 |
| Kalshi Brier | .2452 | .2153 | .1926 | .1562 | .1334 |
| spread of the engine's margins, points | 7.0 | 6.4 | 6.3 | 7.1 | 7.0 |
| spread of Kalshi's margins | 8.2 | 7.3 | 7.9 | 11.0 | 12.7 |

The teams Kalshi marks down and we do not: Milwaukee, Memphis, Washington, Sacramento, Dallas, Brooklyn, Utah. Up: Cleveland, Houston, Orlando, San Antonio.
Why: `ratings.add_ratings` weighs every game of a season the same and has no idea a team has quit or changed.

**Pilot on 2022-23 to 2024-25** (`pilot.py`; the gap was found on 2025-26, about eight versions compared here; each season judged with weights from the others): carrying forward how
far a team has beaten the engine in its last 25 games lowers squared error by 1.37 [0.33, 2.47] on all 3,642 games, and -1.86 [-3.81, +0.05] on the 1,380 after a team's 50th. A crude "bottom eight, under
.420" flag is worth +0.8, -1.6, -3.2 and -5.0 points in 2023 to 2026: real lately, growing, and too crude to help held out.

**One night** (`ONE_NIGHT.md`): 11 games, every new layer on, no bet. The reason score that would have placed one failed its test (177.2).

| File | What |
|---|---|
| `season_table.csv.gz` | **the shared yardstick**: 4,855 games, four seasons, `eng_margin` / `eng_total` (cross-season fit: each season priced by coefficients from the other seasons, so 2022-23 uses later ones; ratings and absences as of the date), result, Kalshi's margin for 896 games |
| `engine_vs_kalshi.py`, `.json` | the engine at Kalshi's own strikes: four line types, four times |
| `gap_anatomy.py`, `.json` | where the gap is, by month and team |
| `pilot.py` | the test above |

Rebuild needs the NBA event store (`nba_event_store --min-season 2021`) and `nba_who_plays/reproduce.py`'s cache. The table does not.
