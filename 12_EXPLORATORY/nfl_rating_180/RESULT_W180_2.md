# W180.2 — NFL game price (2026-12-25)

**Verdict.** The margin rating beats the plain lead on results. The total does not: **not proven**. Both ship logged only, behind
`PM_NFL_GAME_RATING` (OFF). Nothing moves a price, a centre or an order. Kelly 0.

Fit 2016-2021, chosen on 2022-2023 (362 settings tried, `tried_settings.csv`), judged on 678 games: 2024, 2025 and 2026 before
November. Intervals are 95%, resampled by week. Smallest difference this sample can see (80% power): margin 0.32 points of RMSE,
total 0.44.

| typical miss (RMSE, points) | ours | plain lead | EXP-037 (runs today) | closing line |
|---|---|---|---|---|
| margin, against results | 12.73 | 13.13 | 13.07 | 12.41 |
| total, against results | 13.17 | 13.11 | 13.24 | 12.91 |
| margin, distance to the close | 3.07 | 3.45 | 4.01 | — |
| total, distance to the close | 2.62 | 3.29 | 3.27 | — |

- **Margin vs plain lead** (squared error): -10.6, 95% [-18.6, -3.1]. **Passes the bar.** By season: 2024 -16.8, 2025 -9.7,
  2026 Sept-Oct **+3.5** (worse).
- **Margin vs EXP-037 frozen:** -9.0 [-16.9, -0.8], clear. **Vs EXP-037's quarterback challenger:** -5.3 [-12.8, +2.3], not clear.
- **Total vs plain lead:** +1.5 [-4.1, +7.2]. **Not proven.** By season +1.1, 0.0, +6.3. It is much nearer the close but no better
  on results.
- The close is still ahead of us on both.

## Which terms earned their place
Judge games, squared error with the term minus without it (negative helps). This was run after the judging and changed nothing.

| term | margin | total | verdict |
|---|---|---|---|
| quarterback | -7.6 [-11.6, -3.9] | -1.7 [-5.0, +1.8] | **earns it on margin** |
| starters out | -2.0 [-4.1, +0.0] | -0.2 [-2.2, +1.7] | borderline on margin, not proven |
| stakes (weeks 17-18) | -0.7 [-3.1, +1.1] | — | not proven; fitted on 37 games, moved 31 |
| wind | — | -0.0 [-1.8, +2.0] | not proven; moved 92 games |
| short week, bye | — | — | **out**: fitted with the wrong sign (short road -1.2, bye -0.4), set to 0 |
| BK (backs in coverage) out | — | — | out: wrong sign, set to 0 |

## Quarterback
- Expected starter wrong in 12.2% of 1,356 team games (week 1: 39.6%; later 10.1%). The plain last-start rule: 12.8%. The injury
  report buys little. Resting starters in week 18 and returning starters are what it misses.
- Ten real changes: `qb_table.md`. Twelve were seen before kickoff. Our change in margin tracks the close's (correlation 0.96 raw,
  0.91 net of the plain lead), but we move less: 5.0 against 6.5 points on average. Both move together partly because they share the
  opponent's change, so read the passer-difference correlation (0.40) as the stricter one.
- A passer's value: EPA a dropback, weighted to recent games (half-life 150 days), shrunk by 400 dropbacks to a first-round or
  other prior.

## What the closing line still knows (`close_knows.md`) — next wave's list
1. **Passer changes.** 147 games with one: we miss 14.84, the close 13.90. Same passers: 12.07 vs 11.96, nearly level. This is
   the gap.
2. **Late season and playoffs.** Weeks 15-18: 12.64 vs 12.12. Playoffs (26 games): 14.32 vs 13.40. Week 18 rest decisions.
3. **Weeks 4-9** 12.71 vs 12.13, unexplained.
4. **OL and BK starters out** carry a gap (12.83 vs 12.33; 14.75 vs 14.09). Small groups.
5. Teams: the close rates BAL, KC, PHI, SEA higher than we do (1.2 to 1.6 points) and MIA, NYG, TB, NO, ARI lower.
6. Totals: we run 0.73 points above the close on average.
`differences.md`: the twenty biggest margin gaps. We were nearer the result in 9 of 20; most of the big ones are a passer we
expected who did not start.

## This week
`slate_week16.md`. Five biggest margin differences, games not yet played (ours / market): CIN @ IND -2.7 / -7.5; LAC @ MIA
-2.1 / -4.5; NE @ NYJ +1.0 / +3.0 (NE passer doubtful, see the sheet); WAS @ MIN +5.2 / +7.0; SF @ KC -1.3 / -3.0. These are
differences, not bets.

## What runs, and how
- `nfl_engine/game_rating.py` turns a dated state into margin, total and terms; the judged run and the live call use the same
  function. `data/reference/nfl_game_ratings.json` holds weeks 4-8 (test) and 16. Test: live equals offline on 2026 weeks 4-8.
- Weekly rebuild off the box: download the nflverse files, `build.py <dir> prep`, then `build.py <dir> ratings` (change
  `RATING_WEEKS`), then copy `12_EXPLORATORY/nfl_rating_180/nfl_game_ratings.json` over
  `data/reference/nfl_game_ratings.json`. Nothing schedules this. A file older than 9 days stamps "no rating".
- Stamp: `board_draws/box_sources.py`, NFL draw stamps, key `game_rating`, only when the switch is `1`.

## Not verified / limits
- Backtest wind is nflverse's recorded game-time wind, not a forecast; live uses a forecast. The wind term is unproven either way.
- 2025 and 2026 injury reports carry no time stamp; "final report" is assumed to have been known before kickoff.
- Some chosen settings sit on the edge of the widened grid (carry-over 1.0, ridge 12, points weight .85): the best value may lie
  outside. Carry-over 1.0 means last season is faded only by the 120-day half-life.
- The judge was run twice. The first run let EXP-037's model see same-day games in night kickoffs (my comparison harness), which
  flattered it (margin 12.59). Fixed and rerun; our numbers did not change. Other study scripts that call that builder were not checked.
- "Market" on the slate is nflverse's games file, not a Kalshi quote. The switch has not been run on the box.

## Draft forward test (not filed, not frozen)
Log ours and the market's margin for every 2026 playoff and 2027 regular-season game once the switch is on. First look after 150
games: paired squared error against the plain lead and against the close, by week. No bet rule.
