# W186.3 — how much a cold or hot stretch counts, and one set of minutes

Written 2026-12-29, before any code or score of this block.

## Expert sheet

1. Discipline: head of NBA player props at a sportsbook (player-mean release).
2. Terms: regression to the mean, role change (minutes moved) against a shooting stretch (minutes level, makes down), settled player (long history, high minutes, high usage), tail calibration (P(20+), P(25+), P(30+) against what happened).
3. Chosen: one declared rule on the recent-form term of `tries_v1`, fit on 2021-22 and 2022-23, judged once on 2023-24 and 2024-25 together, paired squared error clustered by game. A plain level shift per group runs beside it (M2). Rejected: a new blend weight per player; a second rule picked after seeing the judge; re-opening form on rebounds, assists, threes where 184.4 kept none beyond its fitted coefficients.
4. Evidence: "beats" = 90% interval of the paired difference wholly below 0 (the block's bar); "no worse" = interval not wholly above 0. A star's tail is right within 2 points of the observed rate.
5. Reference class: recency weighting in projection systems. Web search 2026-12-29 (under 10 min): no peer-reviewed study of NBA prop form weighting; practitioner pages treat minutes as the main input and recent minutes as the role signal (fivethirtyeight.com 2022-23 forecast notes, fantasy.fangraphs.com on recency in pitching projections). Weak evidence; the judge decides.
6. Failure modes: (a) a weight fitted on all players and used on stars (185.4's Jokic); (b) a mean that improves while P(25+) gets worse; (c) reading a role change as a cold streak; (d) minutes counted twice between the form term and the minutes; (e) scoring on fit dates.
7. Have: player boxes 2016 to 2026, 184.4's walk and fit, 182.3's saved 2025-26 quotes (13,550). Lack: injury reports as the server saw them. Proxy: minutes played on the row (form judged at known minutes), and the replay of 12-28 for the path.

## Declared before any score

- **Star:** usage >= 24 and minutes >= 24 over the player's last 10 games (`shot_volume.STAR_USG`, `STAR_MIN`; the code's own line). Not the pilot's 22 points a game.
- **Stretch:** last five games' points against this season's average before the game, at least 8 games played. Cold: 4 or more under. Hot: 4 or more over. Level: the rest.
- **Minutes changed:** |last five minutes - season minutes| >= 3.
- **Diagnosis:** 2021-22 and 2022-23. **Fit:** the same two. **Judge once:** 2023-24 and 2024-25 together. 2025-26 shown beside, marked already seen.
- **One rule**, chosen from the diagnosis on the fit seasons only and written here before the judge runs.
- **Comparator:** `PM_NBA_TRIES` alone; a level shift per group; the season average.
- **Bar:** stars in a cold week miss by less than with TRIES alone, 90% interval below zero; all players no worse on any stat; P(20+) and P(25+) for stars within 2 points of what happened; game margin and total identical; board under 300 MB.
