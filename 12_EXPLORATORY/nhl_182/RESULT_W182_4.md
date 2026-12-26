# W182.4 RESULT: NHL end game (totals, goal spreads, periods) and star assists

2026-12-25. Challenger. Everything is OFF. No real capital. BET TEST: none. Moves DEPTH D4 (NHL).
The direction changed mid-block (window ADD-ON 2): the S2 spread correction stopped being the fix and became the comparator.

## Verdict
- **Goal spreads: clearly better. Totals: clearly better. Winner: unchanged.** Wired behind `PM_NHL_ENDGAME` (new, OFF; off is byte-identical).
- **Star assists, points, 2+ points: not clearly better.** Nothing wired; `PM_NHL_PLAYER_USAGE` unchanged. Hypothesis closed (assist allocation by concentration and by who is on the ice), parked for R&D.

## What the model is
Three pieces: 55 minutes, 55 to 58, 58 to 60. In the last five minutes each side scores at a rate set by the score (`late_game.simulate_endgame`), so empty-net goals and score effects make the margins and the total's tails. Fit on 2022-23 to 2024-25: 87.2% of goals come before 55:00. Plain Poisson pieces; a binomial count added nothing.

Diagnosis of the 3+ margin and total level gaps (`diagnose.py`): not goals by season; the first 55 minutes are slightly under-dispersed (variance / Poisson .92 to .93) and home x away covariance is about 0, so not a whole-team-night or goalie effect. The late scoring rate depends sharply on the score.

## Judge, 2025-26 (1,312 games)
Log loss, lower is better; difference with 90% interval by game.

| Family | Shipped | S2 (comparator) | End game | End game minus shipped | p (Holm) |
|---|---|---|---|---|---|
| Goal spreads | 0.456372 | 0.453744 | 0.451740 | -0.004632 [-.007333, -.002037] | .0029 |
| Totals | 0.547514 | 0.546838 | 0.546649 | -0.000865 [-.001299, -.000419] | .0021 |
| Team totals | 0.578014 | 0.578024 | 0.577953 | -0.000062 [-.000611, +.000464] | .42 raw |
| Periods | 0.585593 | 0.585515 | 0.585578 | -0.000015 [-.000110, +.000078] | n/a |
| Winner | 0.683877 | 0.683877 | 0.683877 | 0 | n/a |

End game minus S2: spreads -0.0020 [-.0039, -.0002], totals -0.0002 [-.0005, +.0002].

## Calibration by line, 2025-26 (% of games)
| Line | Real | Shipped | S2 | End game |
|---|---|---|---|---|
| Home by 2+ | 30.1 | 27.8 | 28.6 | 33.1 |
| Home by 3+ | 21.3 | 16.2 | 17.5 | 23.0 |
| Home by 4+ | 8.5 | 8.4 | 9.7 | 9.1 |
| Away by 2+ | 26.7 | 22.3 | 23.3 | 27.0 |
| Away by 3+ | 18.0 | 12.3 | 13.7 | 17.9 |
| Away by 4+ | 7.6 | 6.0 | 7.2 | 6.5 |
| Over 3.5 | 87.3 | 84.2 | 85.5 | 85.0 |
| Over 4.5 | 80.6 | 76.2 | 77.3 | 77.5 |
| Over 5.5 | 57.3 | 54.4 | 55.0 | 54.8 |
| Over 6.5 | 46.9 | 44.0 | 43.9 | 44.7 |
| Over 7.5 | 25.1 | 24.9 | 24.3 | 24.8 |
| Over 8.5 | 17.9 | 18.0 | 16.9 | 17.9 |

Still wrong: home by 2+ overshoots 2025-26 by 3 points; over 4.5 is still about 3 points short. Fit seasons (real / shipped / new): home by 2+ 33.6 / 28.1 / 33.4; over 4.5 78.6 / 76.7 / 78.0.

**Which version of over 4.5 was right (181.3's shape):** it moved the line 2.0c and was better there on results (loss -0.0035 at 4.5), slightly worse at 7.5 and 8.5 (+0.0007, +0.0010). Totals pooled: S1 -0.00093 [-.0018, -.00003].

## Period links, 2025-26
| Link | Real [90%] | Shipped | End game + 181.3 period tilt (wired) |
|---|---|---|---|
| home x away | -.051 [-.094, -.009] | +.034 OUT | -.053 in |
| P1 x P2 | -.029 [-.060, +.003] | -.008 in | -.002 in |
| P1 x P3 | +.021 [-.008, +.053] | -.007 in | +.020 in |
| P2 x P3 | +.036 [+.005, +.069] | -.008 OUT | +.032 in |

All four inside. The choice of tilt over a plain split was made after seeing 2025-26 (the tilt itself was fit in 181.3). GG-2155 stays OPEN: its close condition says team-goal marginals unchanged, this changes margins on purpose (team-total loss unchanged), and the switch is off.

## Goalie and rest
- Fit 2022-25: starter's shrunk worth +.045 (se .010); started yesterday -.074 (se .062, wrong sign); backup +.028 (se .014); 3+ days rest -.009 (se .014, nothing). Rest was tested as goalie rest only.
- 2025-26, starter + terms + S2 against shipped -0.0013 [-.0023, -.0003], but the goalie part alone is not clear (-0.0006 [-.0015, +.0002]) and the fitted terms add nothing over the named starter (+0.0008 [-.0007, +.0023]).
- **Not wired.** The live price already uses the Muse-named starter. Judged on the goalie who really played (box scores); "announced in time" can only be asked from 2026-27. The archive's 2025-26 goalie history was not used.

## Star assists, 2025-26, per game (fit on 2022-25)
| Group (real) | Shipped | Exponent 1.3 | Exponent 1.5 | On the ice (L) | Linemate goal weights (LG) |
|---|---|---|---|---|---|
| Top 30 (.729) | .620 | .701 | .757 | .513 | .589 |
| 31-300 (.386) | .375 | .387 | .394 | .351 | .364 |
| Rest (.189) | .197 | .182 | .172 | .223 | .208 |

Full table with log loss and P(1+ assist / point / 2+): `STARS.md`.

The declared choice was a flat level shift; assist, point and 2+ point intervals all cross zero. Exponent 1.15 is worse on assists (+0.00026 [+.00005, +.00048]).
**Cause:** concentration gives stars their assists and takes them from the rest, so pooled loss does not improve. Weights built from who is on the ice go the wrong way: they shrink the player's own assist rate and take assists from stars. Untested next: concentration for top-ranked players only.

## Distance to Kalshi (116 games before 11-01 and 335 after; report only)
| Family | Quotes | Mean distance to mid, cents: switch off to on | Lean (ours minus mid), cents |
|---|---|---|---|
| Points | 18,674 | 3.39 to 3.33 | -1.37 to -1.26 |
| Goals | 19,366 | 1.73 to 1.73 | +0.02 to +0.08 |

Both arms have the usage layer and the 181.3 shape on; the only change is `PM_NHL_ENDGAME`. The points gap barely moved, as the assist work did not land.

## Memory, 8-game slate 26DEC17 (Mac)
| Code | Peak |
|---|---|
| This branch, switch off | 290 MB |
| This branch, switch on | 281 MB |
| Current main, same script | 307 MB |
| 181.3's commit, same script | 285 MB (it reported 221) |

The switch adds no memory. **The bar "no higher than 221 MB" is not shown as met:** the same script no longer reads 221 even on 181.3's own code, and I did not find why. These readings sit close to the server's 300 MB; measure on the server before switching on.

Slate sheet: `SLATE_26DEC17.md` (switch on).

## Method, failure modes, disclosures
- M6: pooled log loss over every line, 90% by game, Holm across families; means and winner held. M2 / M1 for assists. Failure modes checked: right mean with wrong tails (table above); assists by ice time alone and a star gain paid by the middle (groups scored apart); goalie worth read after the fact (said above).
- **2025-26 was not opened once.** This block opened it for the S2 and goalie judges, and the window's pilot used all four seasons. The linemate-weight arm (LG) was added after L failed, chosen on fit seasons.

## Not verified
- Server memory, and any box run.
- Player-leg links on end-game draws: not measured, so NHL player-leg pairs are refused when the switch is on. This is the gate to switching on.
- Kalshi quotes on goal spreads and totals against the new price.
- Announced goalies before 2026-27.

LIBRARY: M6 - build the late-game state into the simulation (rates by score); a re-weight of the final table fixes totals only and leaves margins short.
