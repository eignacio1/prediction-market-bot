# W188.3: football's ratings, passers and quarterback dates rebuild themselves

Built, OFF. Nothing is switched on, no order, no server touch. Pillar: DEPTH D4 (NFL), PLUMBING for the job itself.

## What it is
`.github/workflows/nfl_ratings_weekly.yml`, Tuesday 15:23Z and Friday 23:23Z (runs only with the repo variable `PM_NFL_WEEKLY_REBUILD=on`, or by hand):
fetch nflverse (about 60 files, no state kept) and Muse's replies, rebuild, check, commit only a whole build (ratings, who-is-out list, dated changes,
changes still waiting for a date). Code: `rebuild.py`; the maths is `weekly.py` and `who_is_out.py` unchanged. A full run on this Mac took about 5 minutes.

## Proof on week 17 (`prove.py`)
Rebuilt as of the hand build (12-25 19:44Z) from release files cut back to that day, weeks 16 and 17 are identical to the file in git: largest team
rating difference 0.000, passer values 0.000, 16/16 games, margin and total moved 0.000, no passer named differently.
Only difference: 139 passers listed against 32 (W186.1 added every recent passer after the hand build). Forecast winds were carried over, not refetched.

## It refuses broken input (tests/test_nfl_weekly_188.py, 9 passed)
Half a week's games missing; a rating moved more than 2.5 points in a week; an empty who-is-out list; also a missing source file. Old files stay, job red.
The session scan (`scripts/nfl_store_staleness.py`) turns RED when the file in git is over 5 days old or unreadable, and counts changes waiting for a date.

## Age of the ratings file on each football day (the price refuses over 9 days)
| Day | Games | By hand (file of 12-25) | With the job |
|---|---|---|---|
| 12-31 to 01-03 | week 17 | 6 to 9 days | needs the hand rebuild before 01-03 ends |
| 01-04 | week 17 | 10: refused | hand rebuild |
| 01-10 | week 18 | refused | 2 days (Friday build) |
| 01-16 to 01-18 | wild card | refused | 1 to 3 |
| 01-23, 01-24 | divisional | refused | 1, 2 |
| 01-31 | conference | refused | 2 |
| 02-14 | Super Bowl | refused | 2 |

Playoff dates are the league calendar; they are not yet in nflverse's games file. A round appears there only after the round before it.
The who-is-out list comes from the same run. A Friday build sees Friday's designations; a Monday night or Saturday change after it waits for Tuesday.

## Quarterback dates
A new change in Muse's replies goes into `nfl_qb_change_dates.csv` with its published date. One with no date, or a date after the game, stays out and is
listed in `nfl_qb_needs_date.csv`. No quote or page text is kept. Today: 0 added, 8 waiting (NO, NE, PIT, PHI for weeks 17 and 18).
**Needs a hand:** no standing Muse job dates new changes (`MUSE_JOBS.md`), so those ids need a Muse ask.

## Dome and cold: not added
Sizes fit on 2018-2023 (1,657 games): dome +2.45 points, cold -0.33 per 10F below. Judged once on 678 games, 2024 to October 2026:
our total 13.167 to 13.148 (squared error -0.51, 90% -2.46 to +1.28, not passed). The close misses by 12.911 and ours with the terms is still worse
(+6.18, 90% +2.54 to +9.91). Blended with the close at 0.133: 12.910 against 12.911. Nothing added; the market's total stays.
The temperature is the recorded game temperature, not a forecast, so a live version could only do worse. Wind was not re-judged.

## One week 18 game, DET at GB (`ONE_GAME.md`)
Stand-ins: no line is posted, so the market centre is made up (GB +2.5, total 47.5); the Friday 01-08 file is today's rebuild stamped that day.
- File in git: "no rating for this game at this time". The market's margin stands on all 89 prices and there is no second-price choice.
- Weekly file: our margin +0.72 (Love, Goff). 58 of 89 prices move by half a cent or more: 6 of 9 game lines (home wins 55.7 to 50.8; totals
  unmoved, the market total is kept) and 52 of 80 player lines. 6 game lines gain a side; 3 player choices flip (all Jacobs rushing).
(Player counts: 80 player rows, largest move 3.3 cents.) Second price only: no order or served choice reads it.

## What is not verified
The workflow has never run on GitHub; the Muse fetch with `ARCHIVE_READ_TOKEN` is untested; fresh forecasts inside the week 17 proof; the box.

## Found on the way (not fixed, not mine)
- GG-2219: `nfl_out_187/two_games.py` prices its "closing-anchored" column (and "before" when it has no margin) on unweighted draws, not on the closing
  centre. Its totals and home-win columns are off centre; in this game the same mistake moved total over 47.5 from 50.0 to 60.9.
- On this Mac the parquet reader does not match numpy, and the player draws then come back empty with only `player_rates: none` in the stamp.

## Names
M1 (bias fit on earlier seasons only, judged once), M2 (availability checked for fill and age), M9 (age limit per football day), M10 (fails closed,
proof by rebuild). Failure modes: nflverse corrects stats midweek (Tuesday's numbers can move by Friday); a release layout change (red, old file kept);
a passer change dated only by Muse that nobody asked for.
