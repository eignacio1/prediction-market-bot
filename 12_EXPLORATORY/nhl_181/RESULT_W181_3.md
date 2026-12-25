# W181.3 result: NHL players and the shape of the game (2026-12-25)

PURPOSE: DEPTH D4 (NHL). BET TEST: none. Kelly 0, no order, no install. Both changes ship **OFF**: players behind `PM_NHL_PLAYER_USAGE`, shape behind the
new `PM_NHL_SHAPE_V2` (value `on`). SPEC: `SPEC.md`, committed before any score.

## Plain answer

- **Stars are still too low.** Nothing that shrinks them differently beat what ships. The gap is in **assists**, not goals or ice time.
- **New players were priced too HIGH, not "as nobody".** A draft-round prior for young players fixes it and passes, narrowly.
- **Hockey points did not come level with Kalshi.** Distance on points 3.37c before this block, 3.39c after; lean -1.48c to -1.37c. Goals 1.70c to 1.73c.
- **Legs can now be priced together** for the pairs listed below, when both switches are on. All nine measured player links are inside their real range.
- **The shape bar as a whole was not met.** One of three period links stays outside, and game total and margin prices move. GG-2155 is partly closed.

## Stars (step 1 and 2)

The shortfall reproduces on what ships (`role_alone`, 2025-26 and October 2026). By last season's points-per-game rank:

| tier | skater-games | points model / real | 1+ point model / real | 2+ model / real | goals model / real |
|---|---|---|---|---|---|
| top 30 | 2445 | 1.015 / 1.157 | .633 / .674 | .271 / .333 | .323 / .337 |
| 31-100 | 5680 | .794 / .853 | .545 / .579 | .190 / .206 | .274 / .289 |
| 101-300 | 15909 | .542 / .551 | .413 / .417 | .105 / .110 | .183 / .185 |
| 301-600 | 17489 | .302 / .300 | .258 / .253 | .039 / .041 | .095 / .097 |
| 601+ | 3845 | .205 / .195 | .184 / .174 | .019 / .019 | .064 / .059 |

After the change (what is wired): top 30 1.023 / 1.157. Top 30 assists on 2025-26: model .617, real .729; their ice time and power-play share match.
Untested idea for next time: a concentration exponent on assists only.

Fit arms (2022-24, summed loss x1000, base 1796.123; lower is better): season weight .7 1796.604, .5 1797.022; prior size .5 1797.183, 2 1798.042;
concentration 1.15 1797.969, 1.3 1802.321; age 1797.979; young prior 1795.847; three seasons with weight .7 1795.520. Every star arm but the third season
failed. The third-season arm was **added after the SPEC**. Power-play half-life (step 4) was **cut for time**.

## New players (step 3)

Young = 25 or under with under 40 games in two seasons. Points per game, expected before / expected after / real:

| group | skater-games | before | after | real |
|---|---|---|---|---|
| top-10 pick | 594 | .433 | .442 | .419 |
| rest of round 1 | 1086 | .381 | .318 | .321 |
| rounds 2-3 | 1005 | .339 | .289 | .264 |
| later / undrafted | 901 | .329 | .245 | .259 |

3,586 of 51,697 judged skater-games are these players. The priors are 548 players in `nhl_engine/young_skaters.json` (birth date and draft band, public
NHL API, born 1999-07-01 or later). A call-up's minutes still come from the shift rule 180.5 shipped; no separate minutes prior was built.

## Judge (step 6): against `role_alone`, 51,697 skater-games, 1,535 games, x1000, below zero is better, 90% by game, Holm over four

| event | declared (third season, weight .7, young prior) | **wired** (young prior only) | flat level shift |
|---|---|---|---|
| 1+ goal | -0.436 [-0.666, -0.210] | -0.169 [-0.311, -0.035] | -0.014 ns |
| 1+ assist | -0.813 [-1.090, -0.528] | -0.286 [-0.454, -0.109] | -0.046 ns |
| 1+ point | -0.751 [-1.050, -0.467] | -0.369 [-0.574, -0.152] | -0.054 ns |
| 2+ points | -0.396 [-0.617, -0.187] | -0.176 [-0.329, -0.002] | -0.239, Holm p .058 |

- **Declared passes but cannot run on the server**, which holds two seasons of events. So the young prior alone is wired. It was a listed variant, not the
  declared one.
- Both are flat or weaker on October 2026 alone (wired: points -0.071, ns).
- Against the level shift, the declared version is clearly better on goals, assists and points, not on 2+. The wired version is not clearly better than it.
- 2025-26 and October 2026 have now been read three times.

## Distance to Kalshi (quotes 10-15 to 12-18; Kalshi is never an input)

| | before 180.5 | 180.5 | this block |
|---|---|---|---|
| points distance | 5.05c | 3.37c | 3.39c |
| points lean | -2.21c | -1.48c | -1.37c |
| goals distance | 3.59c | 1.70c | 1.73c |

Before 11-01: points 4.80c to 3.17c, lean -0.47c. After 11-01: 5.15c to 3.48c, lean -1.74c. The store on this Mac has about five games after 11-01, so
November roles are stale here. **What the server's live inputs hold for November was not counted.**

Five biggest points misses (our price minus Kalshi, 4 or more quotes):

| player | quotes | ours | Kalshi | gap | happened |
|---|---|---|---|---|---|
| Simashev (UTA) | 13 | .097 | .254 | -15.7c | not settled in the file |
| Rinzel (CHI) | 33 | .134 | .280 | -14.6c | not settled in the file |
| Salomonsson (WPG) | 4 | .101 | .198 | -9.7c | .000 |
| McDavid (EDM) | 122 | .340 | .426 | -8.6c | .552 |
| Toews (COL) | 56 | .198 | .280 | -8.2c | .357 |

## Shape (step 5, GG-2155)

Fit on 2022-23 to 2024-25 (every second game, 4,000 draws), judged on 2025-26, 1,312 games. Correlations:

| link | real [90%] | before | after |
|---|---|---|---|
| home x away goals | -.073 [-.117, -.030] | +.033 outside | -.100 inside |
| P1 x P2 | -.052 [-.086, -.019] | -.008 outside | -.023 inside |
| P1 x P3 | -.016 [-.047, +.019] | -.007 inside | -.001 inside |
| P2 x P3 | +.048 [+.016, +.081] | -.008 outside | +.008 **outside** |

- **Why the periods cannot close this way:** each draw holds the team's total and each period's price, so the *sum* of the three period links is fixed by
  the spread of team goals. We can move them against each other, not together. Closing it means changing the team-total distribution.
- **Held exactly:** team goals, period goals, player stat distributions, team totals, and the moneyline (under .01c).
- **Moved:** total over 4.5 +1.99c on average, over 6.5 -0.03c, margin over 1.5 +0.90c. Whether those are better calibrated was **not checked**. So the
  block's "every single price unchanged" is **not** met for totals and spreads.

Player links, 2025-26, wired layer:

| link | real [90%] | before | after |
|---|---|---|---|
| skater points x own goals | .310 [.299, .321] | .318 | .318 |
| skater goals x own goals | .137 [.127, .148] | .141 | .141 |
| skater points x opponent goals | -.024 [-.042, -.007] | +.008 outside | -.037 |
| skater goals x opponent goals | -.007 [-.019, .005] | .004 | -.016 |
| skater points x total | .219 [.208, .231] | .228 | .210 |
| skater goals x total | .091 [.081, .101] | .101 | .094 |
| skater points x regulation win | .187 [.174, .200] | .173 outside | .184 |
| teammates' points | .078 [.071, .085] | .079 | .079 |
| opponents' points | -.008 [-.018, .001] | .000 | -.014 |

### Pairs that can now be priced (`refused_together`)

Only with `PM_NHL_SHAPE_V2=on` **and** `PM_NHL_PLAYER_USAGE=1` draws: two teammates' points; two opponents' points; a skater's points with the moneyline,
spread, total or team total; a skater's goals with the total or team total.
**Still refused:** assists, goalie saves, period legs, one player twice, goals with another player, goals with moneyline or spread. None of those was
measured (saves cannot be: they are drawn apart from the goals). Moneyline includes overtime and was measured on regulation wins; spread was not measured
on its own (it rests on the two team-goal links).

## Memory (8-game slate, 26DEC17, Mac)

| switches | peak |
|---|---|
| off | 199 MB |
| both on | 221 MB (was 286 MB until the shift file was read in batches) |

Under the server's 300 MB. **Over the facts step's 200 MB by 21 MB with both on**, and the Mac reads 199 MB with everything off. Not measured on the server.

## What was not verified

Server memory and server November inputs; calibration of the moved total and spread prices; assists and goals pair links; anything with lines from
tonight (none are held: roles come from each team's last games in the store, which stops about 11-01 on this Mac).

## Slate sheet

`SLATE_26DEC17.md` (switches on).

LIBRARY: M6 - re-weighting a joint table with margins held fixes a two-variable link without moving single prices, but cannot move the common level of
period-to-period links, which the total's spread fixes; M2 - stronger or weaker shrinkage did not lift stars, so test allocation (assists) before strength.
