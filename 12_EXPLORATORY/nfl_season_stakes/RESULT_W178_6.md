# W178.6 result: NFL Weeks 17 and 18, what each team plays for and how much its starters play

**The snap-share rule passed.** Knowing the state beats both the usual share (today's price) and a late-season discount that ignores
the state. The gain sits in Week 18 and mostly in locked teams. In Week 17 the state adds nothing over the plain discount.
Built, OFF. No order, Kelly 0. Measure: D5(b), NFL late-season usage (tested scaffold; it is not yet a tree split or applied).

## The pass rule (SPEC.md, fixed before any score)
Starters, last two weeks, 2016-2025, each season fitted on the other nine. Mean squared error of the snap share; intervals over games.

| Rows | n / games | usual | position only | ours | ours - usual | ours - position only |
|---|---|---|---|---|---|---|
| both weeks (judged) | 3,008 / 319 | .0992 | .0843 | .0805 | -.0188 [-.0246, -.0132] | -.0039 [-.0068, -.0010] |
| Week 18 type (last) | 1,493 / 160 | .1289 | .1041 | .0969 | -.0321 [-.043, -.021] | -.0072 [-.0132, -.0017] |
| Week 17 type | 1,515 / 159 | .0699 | .0648 | .0643 | -.0057 [-.0080, -.0032] | -.0005 [-.0012, +.0002] |
| last week, LOCKED | 72 / 16 | .377 | .250 | .161 | | -.089 [-.183, +.015] |
| last week, LOCKED_BYE | 33 / 9 | .379 | .233 | .088 | | -.145 [-.200, -.101] |

- Better than position-only in 8 of 10 seasons. BYE, ALIVE and OUT are about level with position-only.
- **On mean absolute error the usual share is best** (.196, against .210 ours and .217 position only). Most starters play about
  their usual game and a few sit. Squared error rewards the expected share; absolute error rewards the typical game.
- **The number the hook applies ("if he plays") was not what the rule judged.** Checked after the score, so descriptive: on starters
  who played, last week, squared error .0443 usual -> .0404 (-.0039 [-.0072, -.001], 1,276 rows); LOCKED .161 -> .128
  [-.099, +.023], n 41; LOCKED_BYE .190 -> .085 [-.180, +.010], n 22; Week 17 type .0237 -> .0239 (no gain).

## Chance a starter sits / share when he plays (last week, QB / RB / WR / TE)
| State | sits | share if he plays | n |
|---|---|---|---|
| all | .17 / .16 / .13 / .15 | .95 / .91 / .95 / .95 | 280 / 289 / 678 / 246 |
| LOCKED | .43 / .46 / .42 / .42 | .70 / .69 / .83 / .74 | 14 / 14 / 29 / 15 |
| LOCKED_BYE | .45 / .40 / .20 / .32 | .58 / .61 / .61 / .61 | 8 / 4 / 14 / 7 |

## States
No contradiction with the actual 2016-2025 playoff fields. The locked check only confirms the team made the playoffs, not the seed.
2024 Week 18: BUF, HOU, PHI locked; KC bye locked (their skill starters played .56, .27, .25, .12 of usual). 2025: GB locked (0.0).

## The line (descriptive, 50 cases; LINE.txt)
| Last week | n | line moved (points) | result minus close |
|---|---|---|---|
| LOCKED | 16 | -7.2 [-9.0, -5.3] | +1.8 [-2.0, +5.7] |
| LOCKED_BYE | 9 | -8.1 [-11.4, -5.1] | -8.4 [-16.8, +0.4] |
The sportsbook already moves 7 to 8 points for a locked team (totals down 4 to 6). These cases cannot say what is left.

## Which props would be mispriced (tables as of December 21, TABLES_2026.md)
- **Week 17: none.** Every starter's "if he plays" share is 0.93 or higher.
- **Week 18, priced as a full game today and below 0.93 if he plays** (if plays / counting sit risk):
  SF McCaffrey .79/.59, Kittle .80/.64, Purdy .81/.60. BUF D.J. Moore .80/.67, Cook .80/.61, Shakir .80/.67, K. Coleman .80/.67,
  Knox .82/.66, Allen .83/.62. CAR Hubbard .85/.65, B. Young .88/.68, Tremble .89, Coker .92, McMillan .92. DEN Jonah Coleman .86,
  Sutton .89, P. Bryant .89, Nix .91/.75. NYG Skattebo .86, Likely .91. DET Gibbs .88/.72, LaPorta .91, Goff .92/.76,
  St. Brown .93, J. Williams .93. JAX Tuten .89. CHI Swift .89. MIN A. Jones .90. KC Walker .90. SEA Charbonnet .91.
  NE Stevenson .91. PIT J. Warren .91. CLE Judkins, Sampson .91. LA K. Williams .92. GB Jacobs .92. WAS Croskey-Merritt .93.
- These are today's chances, not decisions. The list will change with the December 28 and January 4 reruns.
- The price uses "if he plays", because a player who does not play settles at fair value (nfl_props_live SPEC). The sit chance is
  printed beside it and is not in the price.

## Hook for the window (NOT applied; the files are not this block's)
`board_draws/box_sources.py`, directly after `roster, avail = nfl_availability(roster, as_of, key[2], key[1])`:
```python
        from prediction_market_bot.nfl_engine.season_stakes_nfl import apply_weekly
        roster, season = apply_weekly(roster, as_of, key[2], key[1]); avail = {**avail, **season}
```
`board_draws/producers.py`, `produce_nfl`, after `g = A.nfl_game_draws(...)` and before `_key_by_code`:
```python
        from prediction_market_bot.nfl_engine.season_stakes_nfl import scale_passing
        g = scale_passing(g)
```
The second part is needed for QB passing props: in the draws a QB's passing stats are the team's totals, so scaling his rates does
nothing to them. Both calls do nothing unless `PM_NFL_SEASON_STAKES` is on.

## Every Monday (required)
1. Refresh the event store (snaps, schedules, injuries). 2. `tables.py --results-before <Tuesday>`. 3. Commit `stakes_2026.json`
and `TABLES_2026.md`. A table older than 8 days is not applied and the stamp says so: **the committed table is already too old for
December 31, so without the December 28 rerun the hook does nothing.**

## Not verified
- Nothing ran on the box. The hook lines were not applied or run inside the two files. No price was compared with a market.
- A team in the playoffs with its seed open is labelled ALIVE, and some rest anyway (2025 LAC and PHI quarterbacks sat; 2024 LA).
- Injured-reserve players can count as "sat" (2025 KC shows Mahomes at 0), which inflates the sit chance. Parked, not retuned.
- No history for a lock entering Week 17: those chances use the all-team rate.
- Future games are coin flips (team strength ignored); rare tiebreak paths can be missed by sampling; no new ties assumed.
- Snap share stands in for the stat share. The QB passing thinning is proportional and not fitted.
- Backups are not handed the resting starter's share by name (the draws put it in "other"); the 0.97 share cap can offset part of
  the scaling. Game spread and total are unchanged by the hook.
- How Kalshi settles a player who is active and takes zero snaps.
- Player names were matched against a roster cache that ends at week 13 (149 of 149 matched in each week).
- "Do not price" board flag for locked teams: not built (the block asked for it only if the rule failed).
