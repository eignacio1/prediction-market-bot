# W188.4: basketball stars in the drawn game (2026-12-30)

**Answer.** The pilot's cause is confirmed on real games, and the averages are fixed where the team has room. **The tail bar
failed:** stars score 25+ in 36.5% of games and the drawn game says 29.4% (29.0% before). The fix sits behind
`PM_NBA_SOLVE_POINTS`, default off, and nothing is switched on.

**The bet test:** none. A single prop's side follows the market's ladder (187.1), so no side or arm changes.

## The cause (2024-25, `CAUSE.txt`, `INPUT.txt`)
Load = the players' priced points over the drawn team total.

| load | team-games | stars, drawn minus priced | everyone else |
|---|---|---|---|
| up to 0.90 | 777 | -0.22 | 0.00 |
| 0.90-0.97 | 471 | -0.20 | 0.02 |
| 0.97-1.05 | 622 | -1.06 | -0.32 |
| over 1.05 | 652 | -3.12 | -1.10 |

The input at fault in full games is **expected minutes**, not the team total: over 1.05, a team's men add to 260 expected
minutes against 239 played (240 possible), and their prices to 9.6% over the score. Under 0.90 the same input runs short
(201 against 231). Full games are not solved, as the block said. Rebounds, assists and threes show no loss (0.02 or less),
so they have no correction.

## What was built
- A: in a game with room, one weight per man is solved so his drawn mean points is his price; points still add to the
  team's score. Rebounds, assists and the random stream are exactly as with the switch off.
- B (extra spread for stars): built, failed, removed. More spread does not move 25+ (27.8 to 28.4 against 37.0 on 2024-25),
  lowers 20+, and costs points accuracy (`WIDTH.txt`). The form term stays 0.2832. **25+ is set by the average.**
- Each row's minutes stamp carries priced and drawn mean points and "solved" (needs `PM_NBA_TRIM_CENTRE` on too).

## Judge, 2026-27 to 12-27 (`JUDGE_2027.txt`; second look at this season; no game after 12-27 in the store)
10,821 player-games, 533 games, 1,376 star games. Squared miss, 90% interval by game.

| | off | on | change |
|---|---|---|---|
| points, all | 34.107 | 34.056 | -0.051 [-0.072, -0.029] |
| points, stars | 60.044 | 59.636 | -0.408 [-0.548, -0.268] |
| rebounds, assists | | | 0 |
| threes, all | 1.524 | 1.524 | 0.000 [-0.001, +0.001] |

| stars | happened | off | on |
|---|---|---|---|
| 20+ | 59.4 | 51.1 | 51.4 |
| 25+ | 36.5 | 29.0 | 29.4 |
| 30+ | 18.5 | 14.3 | 14.7 |

| stars, by game | star games | drawn minus priced off / on | price minus happened | 25+ happened / off / on |
|---|---|---|---|---|
| room | 576 | -0.22 / -0.01 | -1.38 | 40.6 / 30.4 / 31.4 |
| full | 800 | -1.91 / -1.91 | +1.01 | 33.5 / 27.9 / 27.9 |

The bar: average within 0.3 with room **pass** (largest any man 0.44) · 25+ within 3 points **fail** · no stat worse **pass** ·
memory **pass**.

## One slate, 12-28, bundle on, off against on (`SLATE.txt`, `LOAD.txt`)
- 1,556 rows: 111 engine prices move 0.1c or more (33 by 1c or more), all in points, PRA and threes. Arm changes 0, side
  changes 0, routed prop price changes 0.
- Two-man points pairs from the game's own joint: 36 tried, 14 move 0.1c+, 3 move 1c+, largest 1.72c. `parlay_pairs` reads
  no draw: 0 move. Team-total player rows are the points rows above.
- **On production rosters 6 of 8 teams are full**, so the fix reaches 2. Expected minutes per team run from 193 to 275.
  Priced 22+: Tatum 29.42 drawn 26.63, Booker 29.31 drawn 27.68, D. Mitchell 22.13 drawn 21.14 (all full, unchanged);
  Jamal Murray 26.25, drawn 25.80 to 26.31.
- Jokic by hand: priced 19.58, drawn 19.37 to 19.55; 25+ 21.6% to 22.8%; routed price unchanged.
- The research walk and the live forecaster differ on Jokic (19.86 v 19.40) by the opponent term (-0.036 v -0.056).
- Memory on 12 games: 216.8 MB off, 217.2 on.

## Hockey and football (`across.py`, `ACROSS.txt`)
Hockey splits the drawn goals by weights and a skater has no separate price, so his team always adds up and there is no
price to be cut from (made-up team, by construction; no real skaters measured). Football's game draw **does** share a fixed
team total: shares over 0.97 are all scaled down together, on 16 of 32 teams for carries (worst 1.395) and 1 of 32 for
catches (2026 week 17). That count does not remove players listed out, so it is an upper bound. Not fixed here.

## Not verified
No game after 12-27. Box memory. The 12-28 slate ran on the 12-21 team table. The judge uses stand-in team draws and the men
who played, so production rosters are fuller than the judge's (6 of 8 full on 12-28 against half in research).

## Next
Make a team's expected minutes add to 240 before the split. It is the input behind both halves: full games cut the star,
and games with "room" are teams whose minutes run short, where the price itself is 1.38 under.

GG-2200 stays open: this fix only touches teams with room, and the efficiency push was not re-measured.

**TO RUN:** none. No box key. Turning it on is one line, `PM_NBA_SOLVE_POINTS=on` in `deploy/board_switches_184.env`, the
window's call. Every solved row changes only with that line.

`travelled:` NBA player points, PRA and threes rows and two-man pairs in games with room. CLE-BOS, 12-28: Tatum's team is
full, so nothing moved for him; MIN-DEN home solved, Jokic 19.37 to 19.55, no choice changed (0 of 1,556).

LIBRARY: M2 - (188.4) widening a skewed count draw at a fixed mean does not move the 25+ rate; fix the mean. Before judging a
split of a team total, check the production roster's expected minutes add to 240.
