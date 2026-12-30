**Last reviewed:** 2026-12-30. Written before any code, score or 2026-27 row of this block. Exploratory challenger; Kelly 0; every switch default OFF.

## Expert sheet
1. Discipline: NBA player-prop trading (minutes first, then per-minute production), and fitting a simulation into a small server.
2. Terms: expected minutes; blowout trim; centred (mean-preserving) trim; per-minute rate; tail (20+, 25+, 30+).
3. Chosen: the trim keeps its shape and each player's draws are divided by their own mean trim (`blow_center`, W167.5), on its own switch. Rejected: dividing by a league-average trim (lets a heavy favourite's stars lose minutes and an even game's gain them) because the block requires the average to stay the priced one; parked, untested.
4. Evidence: paired squared miss on the same player-games, same random draws, 90% interval clustered by game. One run of the judge.
5. Reference class: trailing minutes already contain the average blowout, so a second cut double counts (186.3: about 1.5 points off a star).
6. Failure modes here: (a) one of the three call sites keeps the old trim (day path, who-plays day path, late pass); (b) a threes correction fitted as a flat cut that hides a wrong term; (c) a memory cut that changes a price.
7. Have: player boxes 2021-22 to 2025-26, this season's box file to 12-27. Lack: the engine's own team draws for past games, this season's injury reports. Proxy: below.
8. Web search 12-30: practitioner guides only, nothing rigorous or better; all say build minutes first and do not count blowouts twice ([example](https://blog.statsbench.com/?p=357)).

## Trace (step 1, one star)
Price: expected minutes x per-minute rate x shot-volume terms (`base_means`, scaled onto the roster by `_tries`). Draw (`joint.simulate_team`): minutes = priced x noise x `1 - 0.195 * blow * starter`, where blow = (|margin| - 4)/15 clipped to 0..1 and starter = (mpg - 20)/12 clipped. A 32+ minute player loses the full 19.5% at a 19-point margin and nothing is given back in close games, so his drawn mean sits below his priced mean.

## Trim
`PM_NBA_TRIM_CENTRE` (default OFF, byte-identical): sets `blow_center` in the day path, the who-plays path and the late pass. It does not need `PM_NBA_SETTLED_FORM`. Rows carry the minutes priced and the mean minutes drawn.

## Threes (step 2)
Diagnose on the fit seasons only, 2021-22 to 2024-25: the price's threes mean minus what happened, split into (i) minutes, (ii) attempts per minute, (iii) makes per attempt, (iv) each term (opponent, form, second opponent), and the same for the draw's mean. The correction goes into the failing piece, is chosen on fit-season squared miss, and is added to this file (dated) before the judge. No flat cut. If no piece is high on the fit seasons, no correction is made and that is the finding.

## Judge (run once)
Rows: 2026-27, opening night to 12-27, every player who played with 4 or more earlier games this season; price inputs walked from earlier dates only, no injury report (same as 186.3).
Draw: `joint.simulate_team` itself, 4,000 draws a team-game, one seed per team-game shared by both arms. The engine's team draws are not stored for past games, so: margin ~ N(spread, 13.5), total ~ N(league mean total to date, 17), spread = difference of the two teams' point margin per game to date shrunk by 10 games, plus 2.5 at home.
Arms: today (TRIES means, trim as is) v new (trim centred, plus the threes correction for threes). Stars = the settled rule of 186.3 (8+ games, usage 24+, 24+ minutes).
Bar: points (all players) better with the interval wholly below zero; no stat worse (no interval wholly above zero), all players and stars; stars' 25+ chance within 3 points of how often it happened; stars' 20+ gap smaller than today's. A stat that fails keeps today's trim.
Also reported: the same table on the fit seasons 2023-24 and 2024-25.

## Memory
Measure the peak and what is loaded before game one; load less. Every written row identical on 6 and 12 games. Target under 270 MB at 12 games, 230 the hope. Mac figures are not the server's.

## Rounding (GG-2212)
`prop_decision` treats two prices within 1e-9 as equal, behind `PM_PROP_TIE_TOL` (default OFF, byte-identical).

## Truth check
100 matched quotes re-checked by hand: box stat against the listing's `floor_strike` and settlement.

## Threes: the correction (added 2026-12-30, fit seasons only, before the judge)

- `threes_diag.py`: the price's own threes are not high on 2021-22 to 2024-25 (said - happened -0.025). The "0.03 to 0.06 high" in the
  184 rows comes from the star-out increment in that judge, which the live price does not carry. No correction to the price.
- `draw_diag.py`: the shared game's threes run LOW (-0.137 centred, -0.154 trimmed; price -0.025), because threes are drawn from
  whole threes of points (points // 3).
- Correction: the existing `three_floor` (keeps each player's three-point rate through the round-down), on its own switch
  `PM_NBA_THREE_FLOOR`. `floor_diag.py`, 102,403 player-games: threes squared miss 1.5440 to 1.5239, change -0.0201 [-0.0220, -0.0183];
  stars -0.0104 [-0.0158, -0.0050]; every fit season better; said - happened -0.137 to -0.023. Chosen.
- The judge's "new" arm is therefore centred trim + three_floor. Turning it on shifts the draw's random stream, so rebounds and assists
  differ by draw noise only.
