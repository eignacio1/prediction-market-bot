# W186.1 — SPEC: one football price that knows who starts, through the Super Bowl

## Expert sheet
- Discipline: NFL power rating as a sportsbook trades it. Terms: starter drop (old man's value minus new man's), news time, hold-out season, close.
- Chosen: the starter as known that day, and ONE fitted size on the drop. Rejected: a richer backup prior (draft, age; failed in 181.2), Elo-style rolling QB ratings (refits every value).
- Evidence: walk forward 2018 to 2026 week 16; squared miss against today's, 90% interval, resampled by season-week; the close beside it.
- Reference class: games where a starter changed; a book's line has moved on these by kickoff and leans -0.39 (se 0.59) against the new man.
- Failure modes: (1) news dated after our price leaks in; (2) the size fitted on the season it prices; (3) the drop counted twice (absences, team ratings).
- Have: 467 dated changes, true starters for 2016 to 2026. Lack: the hour of each report (date only, so "known" means a day before).

## How a change is priced today
- Starter: `data/reference/nfl_game_ratings.json`, built off the server by `nfl_passer_181/weekly.sh` (by hand), a start model on injuries, practice, depth chart.
- Worth: passing EPA per dropback, half-life, shrunk to a first-round or other prior, times 36 dropbacks, times the fitted quarterback coefficient.
- Server: `run_board_engines.py` at 07:05Z and 14:30Z reads that committed file. It has no dated news: a change after the build is not in the price.

## Muse's rows against the true starters (50 rows, seed 186)
47 agree. Two are spellings of the same man (Mitch/Mitchell Trubisky, P. J./Phillip Walker), one is NOT_FOUND with no name. All 591: 536 agree; the other 55 are NOT_FOUND or spellings.

## Declared before any score
- Playoffs: one switch, `PM_NFL_PLAYOFF_INPUTS` (default OFF, OFF byte-identical).
- Change game: a team's true starter differs from its previous game's. Known: a dated row with first_date before gameday. Everything else, the 46 undated included, is unknown and priced on the previous starter.
- Judged version: decided after the diagnosis (step 4), written here before it is scored.
- Bar: on all walk-forward change games, squared miss lower than today's with the 90% interval below zero, and all games no worse. Lower but not clear is "short": off.
- 2024 to 2026 has been read before (180.2, 181.2, 182).

## Sources read (one search; none gave a walk-forward test of a QB adjustment)
FiveThirtyEight's method (rolling per-QB rating), ELWAY (starter's rating as an adjustment to the team), ESPN FPI (the starter-backup EPA gap). Nothing better than the above for one fitted size.

## Step 4 findings (diagnosis, before the judged version was scored)

`diagnose.py`, 524 change games 2018 to 2026 week 16, root-mean-square miss on the margin: what runs today 13.98, the same
rating with the dated man where public 13.72, with the man who really started 13.68, closing line 13.30.
- Wrong man named is about 0.30 of the 0.68 gap. The rest is worth and the team around him: with the right man we still trail the close by 0.38.
- On 354 dated public changes the changed team does worse than priced by 1.09 points, and by more where our drop in worth is
  bigger (slope -0.30, error 0.30). Most of it is new men with under 100 dropbacks.

## The one judged version (declared and committed before scoring)

- **Starter:** where a CONFIRMED row in `nfl_qb_change_dates.csv` has a first public date before game day, the man who
  started. Otherwise today's rule, the W181.2 start model (this replaces "priced on the previous starter" above: the
  comparison is against what runs).
- **Size:** margin = known-starter margin - k x (old man's worth - new man's worth), signed to the home side, over the dated
  changes only. One number k, least squares with no constant, fitted on the dated change games of seasons before the one
  priced (2017 on). Nothing else moves. Games with no dated change are priced exactly as today.
- **Judged:** squared miss minus today's squared miss on all 2018-2026 walk-forward change games, 90% interval from a
  season-week cluster resample, upper end below zero; and all games no worse. Also reported, not judged: through 2026-10-31
  only, 2024-26, and the close.
- **Listed, not judged:** dated starter with no fitted size; a flat number of points against the changed team.
- **Seen before:** the diagnosis above read every season, so the choice of a multiple over a flat number is not blind
  (the multiple also moves the right way when a starter returns). 2024-26 has been read by earlier waves. The base rating's
  settings were chosen on 2022-23 and its weights fitted on 2016-2021, so 2018-2021 is in-sample for the base.
