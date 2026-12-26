# W182.5: hockey pairs, three legs that matter, a nightly parlay log (EXPLORATORY; logging only; nothing installed; Kelly 0)

`SPEC.md` was committed before any score. Code: `judge182.py`, `board_draws/pairs.py`, `scripts/run_parlay_log.py`. Numbers: `repro_181.json`,
`hockey.json`, `three.json`, `replay_inputs_*.json.gz`. The lead numbers reproduced: the 181.6 judgment rebuilt, 210 values, 0 differ.

## Verdict
- **Hockey pairs: all 4 accepted.** With the 12 from 181.6 that is 16 accepted pairs: NFL 8, NBA 4, NHL 4.
- **Three legs with one real link beat multiplying in NFL and NHL.** They also beat "price the strong pair, multiply the third". Price them.
- **NBA three legs: not tested.** No set of three NBA legs has all pairs accepted and a link of 1c or more (the only 1c NBA link is one
  player's assists x rebounds, and no third leg is accepted with both). They stay "unproven".
- **The nightly log runs on a replayed night for NFL, NBA and NHL**, a status on every row. It is not installed and has never run live.

## Hockey pairs (fit 2022-23 to 2024-25, judged once on 2025-26, 1,312 games)
Loss = ours minus multiplying, mean log loss, 90% by game. Below zero is better than multiplying.

| pair | link | cents over multiplying | loss [90%] | status |
|---|---|---|---|---|
| points x own team winning | .341 | +4.90 | -.01813 [-.01975, -.01652] | accepted |
| points x game total | .291 | +4.15 | -.01480 [-.01610, -.01354] | accepted |
| goals x game total | .235 | +2.35 | -.00743 [-.00811, -.00679] | accepted |
| teammates' points | .144 | +1.84 | -.00279 [-.00320, -.00239] | accepted |

The 12 earlier pairs and their numbers: `../parlay_181/RESULT_W181_6.md`.

## Three legs of one game, all pairs accepted, one link 1c or more
| sport | sets | games | ours - multiplying [90%] | ours - (strong pair x third) [90%] |
|---|---|---|---|---|
| NFL (leave one season out) | 13,308 | 1,359 | -.0023 [-.0036, -.0010] | -.0007 [-.0013, -.0001] |
| NHL (2025-26) | 14,494 | 1,312 | -.0042 [-.0060, -.0024] | -.0015 [-.0027, -.0002] |
| NBA | 0 | 0 | not tested | not tested |

**The verdict is per sport, as declared. Not every kind passes on its own**, and these are priced all the same:

| kind | sets | ours - multiplying [90%] | alone |
|---|---|---|---|
| NFL two teammate TDs + two TD x own win | 4,351 | -.0003 [-.0015, +.0009] | not shown |
| NFL two pass yds x TD + teammate TDs | 3,538 | -.0010 [-.0021, +.0001] | not shown |
| NFL two pass x receiving yds + receivers | 3,118 | -.0044 [-.0082, -.0009] | passes |
| NFL pass yds x TD, pass yds x win, TD x win | 2,301 | -.0052 [-.0087, -.0021] | passes |
| NHL three teammates' points | 10,237 | -.0014 [-.0030, +.0002] | not shown |
| NHL two teammates' points + the total | 2,189 | -.0115 [-.0170, -.0058] | passes |
| NHL two teammates' points + own team wins | 2,068 | -.0105 [-.0171, -.0042] | passes |

## The log, one replayed night each
| sport, night | rows | priced | unproven | refused | no quote | unnamed leg | bytes (gzip) | seconds | peak MB |
|---|---|---|---|---|---|---|---|---|---|
| NFL 12-06 | 223 | 55 | 81 | 64 | 9 | 14 | 17,543 | 7.6 | 55.7 |
| NBA 12-16 | 67 | 8 | 35 | 17 | 0 | 7 | 6,281 | 2.6 | 60.1 |
| NHL 12-03 | 33 | 12 | 19 | 2 | 0 | 0 | 2,521 | 1.5 | 59.8 |

The bar was 150 MB and under 1 MB a night: met on replay.

**Read "priced" and "unproven" with the number of games.** Most tickets on these nights take each leg from a different game, where our price
is just the product:
- Of the priced rows, only 6 of 55 NFL, 2 of 8 NBA and 0 of 12 NHL are same-game pairs, so only those use a link.
- Three- and four-leg rows from different games say "unproven" (NFL 45 + 36, NBA 22 + 13, NHL 13 + 5). Our number on them is the product.
- No three-leg set in these nights met the new same-game rule. It is covered by tests, not by the replay.

So nothing here says what buyers overpay. That needs a month of rows.

## The 11 unbuilt parlay cells
The runner covers 8 once installed: `nba_same_game_combo` T1, T2; `nfl_same_game_combo` T1-T3; `multigame_combo` T1-T3. It logs a
`cross_category_combo` ticket (T1-T3) only as far as its legs are sports; a ticket with a non-sport leg is `status_only`, no price. It does
not tag a row with a band: the row has the time, and banding is left to the reader. Covering a cell is logging it, not a verdict on it.

## Install
`parlay_log_install` (with `parlay_log_install_readback`, `parlay_log_uninstall`), 09:50Z daily, registry row paused. **The disk gate
would refuse it today:** at the last read (12-22) the server was at 77% disk, growing 0.5 points a day: about 92% in 30 days against the 80%
gate (GG-2049).
The runner itself adds under 30 MB a month.

## Not verified
- Never run live or on the server. The replay uses the 169.1 sample of traded tickets, with candle quotes pulled today and no open asks.
- A live pass samples the 5 minutes of trades before each hour (one page each), so it sees some tickets bought, not all. The open listing
  stops at 100 pages and the row count says if it was cut.
- Combo fee: .07 x p(1-p) is assumed; every row says `fee_verified: false`.
- Leg prices are bid/ask at the trade minute, our price uses the mid. No fill at any leg price is shown.
- The 1c cut used the cents from the full-data link table, a small leak into which sets were judged. Pairs were also chosen on the same
  history, so the three-leg figures are optimistic.
- Sets were judged with every leg YES. NO legs flip the sign of the link and were not judged apart.
- PROT legs use the plain pair's link (`approx: true`). Whether Kalshi's hockey total counts the shootout goal is not verified.
- NBA injury history is thin (GG-2174). The old NFL combo writers were not changed or removed.
