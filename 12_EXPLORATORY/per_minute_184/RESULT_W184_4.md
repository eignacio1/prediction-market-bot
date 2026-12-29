# W184.4: what a player does per minute

**Last reviewed:** 2026-12-28. Measure: DEPTH D1 (NBA). Spec: `SPEC.md` (committed before any code). Bet test: none.
**Status: passed, OFF, so not finished.** No shadow or demo decision changes until `PM_NBA_TRIES` is set on the box.

## Ceiling (2023-24, 18,713 player-games): where the squared miss comes from
| Stat | Miss | Minutes | Tries (opportunity per minute) | Makes (conversion) |
|---|---|---|---|---|
| Points | 41.18 | 27% | 37% | 36% |
| Threes | 1.75 | 11% | 37% | 52% |
| Rebounds | 6.70 | 22% | 3% | 75% |
| Assists | 3.97 | 14% | -2% | 88% |

The pilot's "about half is whether shots went in" holds for threes and is high for points. Rebound and assist chances are a rough box proxy
(missed field goals in the game, teammates' attempts, scaled by minutes), so their 3% and -2% say the proxy explains nothing, not that
chances do not matter.

## Kept and not
- **Points: recent volume and the opponent pay.** Against the better player price (`props_v2`) with expected minutes, 2024-25 and 2025-26,
  36,236 player-games: recent form -0.18 of 41.36 [-0.25, -0.11]; opponent on top -0.07 [-0.11, -0.02]; together -0.24 [-0.33, -0.16].
- **Rebounds: nothing over the v2 price.** +0.007 [+0.001, +0.013], slightly worse with expected minutes (-0.006 with real minutes).
  Recent form, opponent, vacated work and rest: hypothesis closed (W184.4, parked for R&D).
- **Assists: nothing clear over the v2 price.** -0.005 [-0.010, +0.000]. Hypothesis closed (W184.4, parked for R&D).
- **Threes: nothing over the v2 price** (1.8532 against 1.853). Hypothesis closed (W184.4, parked for R&D).
- On the fit seasons the form term for rebounds, assists and threes was already not clear (-0.001 or smaller, interval across zero). The
  code keeps it because the rule was "lowers squared miss"; it does nothing measurable.
- **Tried and left out:** the player's own level shift (points +0.02, assists +0.004, both worse), rest (points), vacated tries (points
  +0.028, worse), an opponent term centred on the league (points +0.053 against uncentred). K of 50, 100, 200, 400: flat.
- **PAM: not tested.** No point-in-time roles on the fit seasons. It already enters through the star-out shares.
- **Overlap with v2's opponent term:** the new one still adds on points (-0.16 [-0.21, -0.11], correlation 0.07).

## The shared game's player means, before and after (what the board reads)
Both means follow the game (`follow_game`) and points are held to the team's points, 30,314 rows:

| Stat | Shared game today | With the switch | v2 price alone | New minus today |
|---|---|---|---|---|
| Points | 47.20 | 40.81 | 41.01 | -6.39 [-7.46, -5.32] |
| Rebounds | 7.010 | 6.758 | 6.751 | -0.252 [-0.29, -0.21] |
| Assists | 4.008 | 3.869 | 3.870 | -0.139 [-0.161, -0.117] |
| Threes | 1.869 | 1.853 | 1.852 | -0.015 [-0.026, -0.005] |

- **The bar passes on all four. Most of it is the v2 price reaching the board (GG-2203), not this block's new terms,** which add on points only.
- Mean points error goes from +0.59 to -0.06. Rows where points had to be cut to fit the team fall from 32% to 21%.
- **Margin and total:** identical off and on (same draws; a test asserts the row). Pace is not counted twice: this changes players only.

## Against Kalshi (2025-26, 13,550 quotes, 1,020 games)
Distance to Kalshi's 4-hour mid: 0.0888 to 0.0884. Brier 0.2421 to 0.2417 (Kalshi 0.2396), change not clear. Tight books (under 6c,
9,102 quotes): 0.0799 to 0.0792. Reported, not the verdict.

## One real game (`one_game.py`, `ONE_GAME.txt`): WAS at TOR, data to 12-22
Game margin (+3.0) and total (223.2) are stand-ins from season scoring and are identical off and on.
- All 20 players move. Anthony Davis 21.5 to 20.6 points and 10.3 to 9.5 rebounds; Barnes 5.1 to 5.6 assists; Sarr 9.8 to 10.7 points.
- Sarr 10+ points: 48.2% to 56.5%. Walter 9+ points: 54.7% to 47.4%.
- **Parlay** (total 223+, Barnes 23+ points, Quickley 7+ assists): 13.38% to 14.70%.

## Muse's NBA files already in this repository (none added a term)
| File or group | For tonight's volume |
|---|---|
| Play types, tracking | No use: season-end only, and the matchup class is a frozen forward test. |
| Who guards whom | Too thin: season-end, prior season only. |
| Defense dashboard, hustle | No use here: about makes, season-level; already read by the defense-tier test. |
| Zone table | No use here: shot location by team, prior season only. |
| Lineups, on/off | Too thin: nothing after 12-08, season file is one date. |
| Player and team advanced | No use: season-end; the bot's own box store covers usage. |
| Referees | Could feed free throws later: crews are stamped only from Nov 2026, so nothing to fit on yet. |
| PAM | See above: no history on the fit seasons. |

## What changes and what it takes
- `PM_NBA_TRIES` (default OFF) puts `props_v2`'s points, rebounds, assists, threes and minutes, times the tries factor, into the shared
  game's roster before `follow_game`, and applies the same factor to the prop price. Off is byte-identical.
- The window sets it for `run_board_engines` and `run_nba_engine_props_shadow`. Box memory is not measured (one read of box.json).
- Then the 13 NBA player cells at T1-T3 and every NBA parlay leg price off these means.

## Not verified, and limits
- The full board path (`nba()`) was not run end to end: this Mac has no current team store. `_tries` ran on real data; tests cover `nba()`.
- The live opponent's position comes from the athlete record; the fit used the box position.
- On the board the vacated-work term is off: the absence rules already move the work.
- The player points on a team can sum past its total; the joint draw scales them to fit, so the printed means are below the input means.
- 2025-26 is not fresh to the program, and 2024-25 fitted `props_v2`'s width and opponent term.
- Box scoring of playoff and play-in rows was added to the loader before any score was read.
- Not run: raw recent rebound and assist rates as the form term.

LIBRARY: M2 (shrunk opportunity rate, weights fit on earlier seasons, clustered by game). Lesson: run the level shift beside every recent-form
term, and compare on the reader's own path (following, held to team points), not only on the bare mean.
