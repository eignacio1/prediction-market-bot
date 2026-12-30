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

## Diagnosis and the declared rule (written 2026-12-29, before any 2023-24 / 2024-25 score)

Where the fault was, on 2021-22 and 2022-23 (46,874 player-games; `diag.py`, `DIAG.txt`):

1. **The draw's blowout trim is the biggest fault.** Expected minutes already match minutes played for settled stars; the trim takes about 2.3 points more off them.
2. For cold stars the expected minutes themselves run 1.4 to 2.2 minutes low.
3. A downward form move hurts the price of a cold star. An upward move helps a hot player. For everyone else recent games help.
4. The opponent term applied twice (`opp2` on top of the rate's own) is a code difference from how 184.4 fitted, but it does no harm here. Left as is.

**The one rule** (settled = usage >= 24 and minutes >= 24 over the last ten; no other player is touched):

- a form move below zero counts for nothing (form weight 0); a move above zero is unchanged;
- expected minutes below the player's season minutes go three quarters of the way back up (w = 0.75); season minutes are the mean of this season's games in the box.

"Minutes changed or only shooting" is carried by the two parts: the minutes weight is the minutes part, the form weight the shooting part.

**For one set of minutes (GG-2203):** the game draw centres its blowout trim (`blow_center`), so a player's mean minutes in the draw are the minutes the prop was priced on.

**How it was chosen:** the smallest squared miss on points for cold stars among settings whose all-star miss is no worse than (w=0, form weight 1).
**Other versions tried** (`fit.py`, `FIT.txt`): w in {0, .25, .5, .75, 1} crossed with form weight in {0, .25, .5, .75, 1}; the best all-star setting was w=.5, weight .75 (flat). No other family was tried after this.

**Note, added before the judge:** settled also needs eight games played this season (`player_form.GAMES`). The fit already had it (`diag.labels` filters games >= 8); the rule above did not say so.

**Judge construction, added before the judge runs:**

- The means are the prop price's own: 180.1's saved rows (real injury reports; `v2` reproduces exactly from `props_v2.mean`), with the season minutes, usage, form and opponent terms joined from `walk.py`. The fit used no-report minutes; the judge uses reported ones because the 13 cells are priced that way. The no-report version runs beside it.
- Two comparisons, both against `PM_NBA_TRIES` alone. **Prop price:** no trim on either side. **Board:** TRIES with the draw's trim against the rule with the trim centred. The trim is approximated as `1 - 0.19502 * 0.37 * clip((minutes-20)/12, -1, 1)`; 0.37 is one game's mean blowout share (12-28).
- The `vac` and `rest` terms of the tries factor are left out of both sides (the rule does not touch them).
- Minutes verdict (step 4): the rule with the trim against the rule without, all players, each stat.
- 2023-24 was inside the fit of the tries coefficients (and of the price's constants), so each season is printed too; 2024-25 is the cleaner one for those.
