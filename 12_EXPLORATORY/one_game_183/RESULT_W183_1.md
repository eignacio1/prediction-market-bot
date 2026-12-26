# W183.1: how a gain in the game reaches players and lines (2026-12-26)

Both switches are OFF. Nothing here has run on the server. No order, no tree, no frozen file changes. Rules: `SPEC.md`.

## What changes when a switch is on
- `PM_NBA_PACE_FOLLOW`: NBA points and rebounds follow possessions and points per possession separately, not the team's points ratio.
  It reads the new total's possessions, so it does nothing unless `PM_NBA_TOTAL_V2` and `PM_NBA_WHO_PLAYS` are on. Assists and threes keep today's rule.
- `PM_NFL_TEAM_FOLLOW`: rushing yards, passing yards and passing touchdowns follow the team's expected points at their measured size.
  Receivers, touchdown scorers, carries, team lines and totals are unchanged.

## How much a player follows his team: real games beside our game
A size of 1.0 means 10% more expected team points gives 10% more of the stat.

| Sport | Stat | Real games | Our game (before) | Decision |
|---|---|---|---|---|
| NBA | points | .80 (GG-2192, in sample) | .45 | split: possessions 1.10, points per possession .20 |
| NBA | rebounds | .47 (in sample) | .20 | split: possessions 1.10, points per possession -.10 |
| NBA | assists | .92 (in sample) | .50 | keep: the split was worse |
| NBA | threes | not measured alone | .65 | keep: the split was worse |
| NFL | rushing yards | .35 | .53 (carries .37) | ship .35 |
| NFL | passing yards | .35 | .25 | ship .35 |
| NFL | passing touchdowns | .65 | 1.08 | ship .65 |
| NFL | any touchdown | .65 | 1.13 | leave: gain not clear |
| NFL | rushing touchdowns | .80 | follows | leave: no gain |
| NFL | carries | .15 | .37 | leave: ours follows more than real (GG-2202) |
| NFL | receptions | nothing | .09 | leave |
| NFL | receiving yards | .30 | .24 | leave |
| NHL | goals, assists, points | .70 | 1.07 | not ours to edit (GG-2201) |
| NHL | shots on goal | .25 | 0.00 | not ours to edit (GG-2201); the board player layer prices no shots |
| MLB | hits / total bases | .30 / .30 | .58 / .56 | not ours to edit (GG-2201) |
| MLB | runs batted in / home runs | .45 / .25 | .89 / .54 | not ours to edit (GG-2201) |

NHL and MLB sizes are against the pre-game expected score, which is noisy, so the real number reads low.

## Error on the reading seasons (squared error, lower is better; 80% intervals by game)
NBA, fitted 2022-24, read 2024-26, against today's rule (25,379 player games for points):
- points 46.059 today, change -0.056 [-0.087, -0.025]. The new total alone: -0.004 [-0.012, +0.005].
  Fastest fifth of games +2.6% off to +0.9%; slowest -2.3% to +0.2%.
- rebounds 6.991, change -0.011 [-0.018, -0.005]. Fast +2.7% to +0.4%; slow -4.0% to -0.9%.
- assists 4.307, +0.002 [+0.001, +0.003] worse: not shipped. threes 2.210, +0.001: not shipped.

NFL, fitted 2018-22, read 2023-25 with playoffs, shipped against ours:
- rushing yards RMSE 31.219, squared error -13.27 [-20.54, -6.00]
- passing yards 81.494 to 81.163, -53.8 [-92.6, -15.0]
- passing touchdowns 1.192 to 1.185, -0.016 [-0.032, -0.000]

The bar: no shipped stat is worse. The gains are real and small.

## The test that stays
`tests/test_the_game_reaches_every_price.py`: pushes one team's scoring (and NBA pace) in all four sports and fails if a family stands
still, moves the wrong way, or moves outside its band. Families that should not move are named with the reason. 8 pass.

## One real game each
`one_game_nba.py` / `.txt` (DAL at HOU, 2026-01-31; off the box, default joint parameters, players' season means):
home rebounds 45.61 to 46.73, away points 104.72 to 102.73, away top scorer 18.06 to 17.72, parlay 28.34% to 28.53%.
The pace version does not move the total, team totals or win chance. The new total alone moves the total 226.27 to 226.64.

`one_game_nfl.py` / `.txt` (KC at LA, last completed game in the local games file): home passing yards 230.6 to 220.7,
home passing touchdowns 1.474 to 1.383, home rushing yards 43.95 to 42.41, the over-and-lead-rusher parlay 25.77% to 24.92%.
Totals and win chance unchanged.

NHL and MLB: no change in this block, so before and after are the same; the test shows their players already move with the game.

The NBA rest-of-game price reads the game's total mean, so it hears the corrected total. It does not read possessions itself.

## Same minutes (`minutes_ten.py` / `.txt`)
Last ten games (12-21, 12-22), no injury feed: 188 players in both; mean gap 1.41 minutes; 14 differ by 3 or more, 2 by 6 or more.
The game roster holds 12 players the prop price does not; the prop price expects 10+ minutes from 36 the game roster does not hold.
From 2026-11-01 (350 games, 5,763 player games) the prop price's minutes are nearer what was played: 4.504 against 4.638,
-0.134 [-0.160, -0.107]. **Not rewired.** The game's player means come from their own season averages, so copying minutes across
would not move them; taking the prop price's whole player line into the game is a model change with its own test (GG-2203).

## Found on the way
- GG-2200: in the served `base` joint version a shooting-efficiency push barely reaches home players (99.53 to 99.67 points): the
  bench bucket takes the starters' share in blowout draws. `joint.py` is not this block's.
- GG-2201: NHL and MLB players follow the game more than real players do.
- GG-2202: NFL carries follow more than real carries do.
- GG-2203: two sets of NBA minutes; the prop price's are better, and the game roster misses players.

## Not verified
Nothing ran on the server. Peak memory on a Mac for the NFL one-game script: 254 MB (the script, not the nightly job).
The NBA one-game numbers are not a box build. A web search found only rules of thumb on pace, no measured follow sizes.
