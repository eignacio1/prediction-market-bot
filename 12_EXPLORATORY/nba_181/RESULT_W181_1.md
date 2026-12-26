# W181.1 RESULT: NBA price in the second half of the season

**Last reviewed:** 2026-12-25. Nothing here places an order. Both switches are OFF. Kalshi is reported beside, never the pass rule.

## Short version
1. **A price before the injury report:** built, better than what runs today, ready to switch on (`PM_NBA_NO_REPORT_PRICE`).
2. **Prop quotes:** 403 of 546 priced before, **543 of 546** after (99.5%). The other 3 are Curry, listed Out. 95.8% are within 2c of offline.
3. **Late-season minutes:** adds nothing on top of player worth. Not wired. Hypothesis closed (H-NBALATE-1, parked for R&D).
4. **The second half still gets better** with the pieces refitted and player worth switched in: from February -1.17 squared points [-2.23, -0.06]. All games -0.31 [-0.95, +0.32], not clear.

## 1b. Price before the report
Margin, shipped weights, squared-error change, 95% by date. "Old" is the fallback that runs today with no report; "new" is the season's rotation with nobody ruled out, plus form, stakes, back-to-back.

| Seasons | Games | RMSE old / new / with report | New minus old |
|---|---|---|---|
| 2022-23 to 2024-25 | 3,642 | 13.896 / 13.575 / 13.674 | -8.84 [-11.66, -6.09] |
| same, from 1 Feb | 1,500 | 14.241 / 13.687 / 13.765 | -15.47 [-20.78, -10.40] |
| 2025-26, beside | 1,213 | 14.830 / 14.491 / 14.502 | -9.95 [-16.36, -4.00] |

The season weights were fitted on 2022-25, which leans toward "new". The lineup part alone (no season pieces) is out of season and still clear: -3.03 [-5.19, -0.87].
Corrected 12-25 (W182.2): the 13.715 written here as "with-report price plus pieces" is the NO-report price plus pieces. The with-report price plus pieces is 13.506 (`shipped_179_1`, the same 3,642 games), so the injury report does help and there is nothing to explain.

## 2. What Kalshi knows in March
The 300 games of 2025-26 where we differ most from Kalshi (110 March, 66 February). Mean gap 5.63 points. RMSE: ours 13.97, Kalshi 13.03.
Share of the squared gap each cause accounts for. All together: 30%. The rest is not explained by these.

| Cause | Alone | Only this | Known before the game? Where |
|---|---|---|---|
| Sat without being listed | 24% | n/a | No, not at four hours out. Late scratches |
| Team record (we underrate good teams) | 20% | 6% | Yes, standings |
| Eliminated, days since | 17% | 4% | Yes, standings |
| Shut down or locked in | 12% | 0% | Yes, standings |
| Starters played short tonight | 9% | n/a | No, after the fact |
| Came back after missing a game | 7% | 1% | Partly, the report |
| Listed out | 3% | 2% | Yes, the report |
| Starters down over last five | 1% | 0% | Yes, box |
| Newly traded players | 1% | 0% | Yes, box |

## 3 and 4. Late-season minutes, judged once
Smallest visible gain, printed first: all games 0.93 (new against today), 0.15 (the piece alone); from February 1.60 and 0.37.
Change from the SPEC, made before judging: players averaging 24+ minutes play 1.22 to 1.28 times their expected minutes all season, so each factor is taken relative to the pre-February figure.

| Squared margin error, leave one season out | All (4,855) | From 1 Feb (2,001) |
|---|---|---|
| Declared version minus today | -0.33 [-0.98, +0.33] | -1.21 [-2.29, -0.05] |
| Late-season piece alone | -0.013 [-0.121, +0.094] | -0.032 [-0.290, +0.229] |
| Player worth (refit with it minus without) | -0.71 [-1.30, -0.10] | -1.87 [-2.87, -0.85] |
| Four old pieces refitted, minus today | +0.40 [+0.12, +0.68] (worse) | +0.69 [+0.20, +1.20] (worse) |

Holm over the three declared looks: .64, .12, .83. **None survives it.** "Games from February on" passes at plain 95% only.

**Other versions looked at:**
- Late-season factors from earlier seasons only: +0.004 [-0.084, +0.092] against no piece.
- After the judge (an extra look): the refit with the late piece removed, which is what would ship. All -0.31 [-0.95, +0.32], p .33; from February -1.17 [-2.23, -0.06], p .038.

## Weights for the window to apply (not edited here)
`data/reference/season_shift_weights.json` is live. Fitted on all four seasons, no late piece:

| | form | stakes | home b2b | away b2b | player worth |
|---|---|---|---|---|---|
| Shipped today | 0.842 | 0.831 | -2.293 | 2.473 | 0 |
| Refitted | 0.586 | 0.781 | -2.334 | 1.996 | 0.584 |

Apply them together with player worth or not at all: the old four refitted alone are worse.
Player worth on its own did not pass in W180.1 (Holm .14); this run's split is a second look at the same seasons, not new evidence.

## Gap to Kalshi by month, 2025-26 (points)
| Month | Games | Engine alone | Today | Refitted |
|---|---|---|---|---|
| Dec | 197 | 2.42 | 2.28 | 2.09 |
| Jan | 204 | 2.39 | 2.15 | 2.09 |
| Feb | 161 | 3.93 | 3.36 | 3.14 |
| Mar | 238 | 4.17 | 3.31 | 2.94 |
| Apr | 96 | 5.48 | 4.11 | 3.65 |
| All | 896 | 3.48 | 2.92 | 2.67 |

April is still 1.56 points wider than December. Not fixed.

## 5. Every quote (replay of 50 games, four hours before tip)
| | Before | After |
|---|---|---|
| Priced, of 546 in today's format | 403 | 543 |
| Within 2c of offline | - | 95.8% |
| p95 / worst | 2.1c / 8.4c | 1.6c / 8.4c |

- 120 had no report, lineup or tip: priced from the season's rotation, row carries `report_state = NO_REPORT_YET`. All within 2c.
- 20 were accented names (Jokić, Vučević): folded.
- 3 listed Out: left unpriced, with the reason written.
- 33 old ticker format: out of the count.
- Traded players are now priced from their old team's rows until a box shows them. **This replay had none, so only the unit test covers it.**

**Why live drifts from offline (23 quotes over 2c, none of them no-report):** live has **last season's positions**. Giving the replay this season's takes it from 23 to 7 quotes over 2c (95.6% to 98.7% within).
With the report's later outs as well: 4. Those outs are not known four hours out. Measured on the replay before the name fix (525 quotes). Positions were not changed live: a follow-up.

## Not verified
- How the live box feed spells names beyond the ones in this replay.
- The team side does not get the traded-player fix.
- Nothing was read from the server.
- 2025-26 has been read many times; no line here rests on it alone.

## Also found
GG-2190: the main NBA engine prop arm (frozen) cannot match accented names. Not changed.
