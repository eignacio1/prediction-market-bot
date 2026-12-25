# Lead: our own NFL game number (SW-12, 2026-12-25)

**Why.** The simulated NFL board has no opinion on who wins (EXP-037's simple rating runs beside it and never reaches it). `draws_adapter` tilts the simulation until its median margin and total ARE the market's spread and total. The richer rating built in W73 to W77 stayed in research (`12_EXPLORATORY/nfl_engine/`).

**What.** Offence and defence per team by ridge, walking forward by week, target half points and half expected points, 240-day half-life, plus the starting quarterback's own shrunk expected points per dropback. Free play-by-play, 2021 to 2025; scored on 1,139 games, 2022 to 2025.

| Rating | Margin: misses results by | Closing line misses by | Distance to the close | Total: ours | Close | Distance |
|---|---|---|---|---|---|---|
| teams, 120 days | 12.98 | 12.42 | 3.12 | 13.42 | 13.03 | 3.54 |
| teams, 240 days | 13.06 | 12.42 | 3.36 | 13.40 | 13.03 | 3.42 |
| **teams + quarterback, 240 days** | **12.89** | 12.42 | **2.93** | 13.38 | 13.03 | 3.50 |

**Read with care.** Three versions were run and none was held out. The quarterback is the one who threw most in the game, which is known before kickoff nearly always, not always. No injuries, rest, weather or season reset are in it. The close is the bookmakers' closing line, not Kalshi's.
