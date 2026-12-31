# W189.4: a team's expected minutes add to 240 (2026-12-30)

Built, judged once on 2025-26, **OFF**. Switch `PM_NBA_TEAM_MINUTES`; it ships with `PM_NBA_TRIM_CENTRE`. No Kalshi price or
settlement was read. No order, install or box action.

## Cause (`cause.py`, `CAUSE.txt`)
Fit seasons 2021-22 to 2024-25, 10,086 team-games. Minutes, against 240:

| Team-games | Share | Gap | Men listed who did not play | Wrong minutes | Men who played, not listed | Overtime |
|---|---|---|---|---|---|---|
| over 240 | 79% | +19.8 | +57.5 | -1.3 | -37.9 | +1.4 |
| under 240 | 21% | -17.8 | +41.7 | -4.1 | -56.8 | +1.4 |

2026-27 to 12-27 (1,062) reads the same way: over (70%) +13.4 = +44.9, -2.1, -30.2, +0.7; under (30%) -14.5 = +29.4, -6.6,
-38.5, +1.1. **It is who is on the list, not how many minutes each man is guessed.** After today's removals the list averages
201.5 of 240, because about 42 minutes a game go to men who are not on it.

## The rule (`fit.py`, `RULE.json`)
- The counted men are held to 240 less what men outside the list really play, learned by list size (5 men: 147.9, 7: 196.8,
  9: 222.0, 10: 224.9). Counted plus everyone else is 240.
- The gap is shared by minutes x a weight: starters .010 giving or taking, rotation .072 / .037, bench .162 / .068. A star
  barely moves.
- A listed man who sat all of the team's last five keeps his own numbers and is not counted.
- Each man's means are his rate a minute times his new minutes. **This replaces the stat bump `apply_absences` gives men when a
  star is out**; keeping the bump made every stat worse on the fit seasons.
- `blind` is false: a list that names nobody out is left alone (judged: points -0.055 [-0.229, +0.121], rebounds worse).

## Score, 2025-26, opened once (`judge.py`, `JUDGE.txt`)
Squared error per man who played (men who did not play removed, so it is a check of the sharing, not of knowing who is out).
Change is against today, with a 90% interval by game. Through the draw, rule + trim:

| | n | Minutes | Points | Rebounds | Assists | Threes |
|---|---|---|---|---|---|---|
| all | 18,765 | -1.40 [-2.10, -0.71] | **-0.91 [-1.19, -0.65]** | -0.04 [-0.08, +0.01] | -0.05 [-0.07, -0.02] | -0.01 [-0.01, +0.00] |
| stars | 3,932 | -3.30 [-4.41, -2.16] | **-0.95 [-1.59, -0.34]** | -0.05 [-0.13, +0.02] | -0.02 [-0.07, +0.04] | +0.01 [-0.01, +0.02] |

Today's squared error: points 41.80, stars 61.44. The bar on points and "no stat worse" is met.

Stars' big nights, percent (happened 57.9 / 35.6 / 18.4 for 20+ / 25+ / 30+): today 51.8 / 30.2 / 15.5; rule + trim 55.6 / 33.8 /
18.0. **The trim does most of that**: rule alone says 50.9 / 29.3 / 14.8.

**What the rule adds over the trim alone:** 2025-26 points -0.665 [-0.985, -0.373]. **On the 2026-27 check it adds -0.060
[-0.232, +0.119], which is nothing measurable.** Rule + trim against today on 2026-27 is -0.70 [-0.93, -0.45] all, -1.65
[-2.45, -0.77] stars, and most of that is the trim.

By men out, read after the judge with nothing changed (`SHORTLIST.txt`), rule + trim against today on points: 0-2 out -0.44, 3-4
out -1.03, 5+ out -10.18 [-17.09, -4.37] (2025-26). On 2026-27 the 3-4 and 5+ groups are too small to tell.

## Which switches ship
`PM_NBA_TEAM_MINUTES` + `PM_NBA_TRIM_CENTRE`. **Not** `PM_NBA_SOLVE_POINTS` with them (rule + solve + trim: -0.82 all, stars
-0.64 [-1.37, +0.04]). The lowest points miss of the four with the rule passed all three declared conditions.

## Departures from the SPEC and the block
- **A versus B.** The SPEC said A ships if B does not beat A on points. B does not (-0.01 apart). B ships anyway: A makes
  minutes worse (+1.48, stars +4.86), which fails the block's own bar, and B is better on rebounds and assists.
- **240.** Met as counted men plus everyone else (the row stamps both, e.g. 212.9 + 27.1). The counted men alone do not add to
  240, and idle listed men sit outside the sum. A list naming nobody out, such as the morning build, is not touched.
- **Stars' minutes before the draw** are worse under the rule (+1.67 [+0.99, +2.44]); through the draw with the trim they are
  better. Points are better both ways.
- The rule is not applied twice: `apply_absences` still removes men and hands out minutes, then this holds the total.
- The judge used the research walk's lists through the same `hold_240` the live path calls. Live lists are fuller than research
  ones (GG-2221). **The block asked for one night judged on production's own list; that was not done**: 12-28 is shown below as
  what moves, not scored.

## One slate, 12-28 (`night189.sh`, `late189.sh`, `slate189.py`, `SLATE.txt`)
- **Morning build:** 1,556 rows, 0 move. No list names who is out.
- **Late pass** (lineup feed as of 01:28Z, the two games it names, GSW at PHX and MIN at DEN): 764 rows; engine price moves 1c or
  more on 268; **model side changes on 99**; arm changes 0; routed prop price moves 0.
- Two-man points pairs from the game's joint: 16; 15 move 1c or more, mean -8.5c, largest 18.7c.
- **One changed decision:** `KXNBAPTS-26DEC28GSWPHX-GSWCBASSEY28-15` 44.6c YES to 22.1c NO.
- Stars with teammates out drop about 2 points at nearly the same minutes (Podziemski 20.7 to 18.6, Ball 22.6 to 19.4), because
  the usage bump is gone. That is the judged behaviour. Full lists (Jokic, Murray, Booker) move 1.2 points or less.
- Peak memory, 12 games: 222.8 to 210.2 MB and 216.6 to 216.3 MB; late pass 90.0 to 90.2 MB.

## Football carries (`football.py`, `FOOTBALL.txt`)
2021-2025, 2,718 team-games, tracked men's share of team carries, no injury list: tracked add to 94.7 = 100 +22.3 (did not play)
-5.0 (share too low) -22.6 (carries by men not tracked). Over 97, where all are cut (41%): 105.7 = +27.8, -0.2, -21.9.
**Same cause, so the same kind of rule fits**: take out the men who will not play and hold the rest to what tracked men really
take. Scaling everyone to 97 is basketball's one scale factor. Not built.

## Rule breach
The first slate run had no network block, and the live NBA path (`box_sources.py` `_who_plays` to `InjurySnapshots`) fetched the
league's injury report PDF from the NBA's site: at least 16 requests returned a file, plus possible lookups for the next day's
games. The block forbids new pulls from a league's site. Parsing failed (`pypdf` not installed) and nothing was saved. Fixed with
`nonet/sitecustomize.py` and rerun. For the window: production code tries this fetch whenever no copy is cached, while CLAUDE.md
says there is no permitted source for the injury report.

## Not verified
No game after 12-27. Box memory. No past season on production's own lists or a real who-is-out list. No price against Kalshi.
The late slate covers 2 of the night's games.

## TO RUN (the window's call, after its own read)
`PM_NBA_TEAM_MINUTES=on` and `PM_NBA_TRIM_CENTRE=on` in `deploy/board_switches_184.env`. No box key.
