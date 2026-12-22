# PREREG H-DESK-LATE-MLB-1 — wait to 0-2 h before start (MLB; accrues nothing until April 2027)

**Status:** FROZEN 2026-12-22 ~19:30Z by the window (delegated 2026-12-08), before the first row (2026-12-23T00:00Z). Window rulings: gate 1 read as paired net; the row overlap with LEAF-MAP-FWD is accepted as disjoint for this test because d uses no outcome. A change after the first row is a new pre-registration. **Stage:** CONFIRM (HYPOTHESIS_DOCTRINE II.10).

## Mechanism
Markets quote wide when first listed and tighten as start approaches: more quoters and more flow arrive in the last two hours. A taker who waits pays less spread for the same side. It could fail if late news moves the price against the held side by more than the spread saved.

## Cells (pooled: one shared mechanism)
| Cell | Exploratory games / n | Paired d (95% CI) | Candidate net / baseline net |
|---|---|---|---|
| MLB_TEAM_TOTAL / RIDE | 19 / 170 | +0.0148 [+0.0074, +0.0251] | +0.0289 / +0.0141 |
| MLB_RUN_LINE / RIDE | 19 / 55 | +0.0045 [+0.0026, +0.0065] | +0.0775 / +0.0731 |

The basis is 19 games: the thinnest of the three tests.

## Size
Design effect +0.0031, game sd 0.016. n for 80% power at one-sided 0.05: 165 games; planned 170, one look.

## Looks
| Look | Games | z bound | Projected |
|---|---|---|---|
| 1 | 170 | 1.645 | Tue 2027-04-27 (only if shadow logging restarts at opening day) |

## Shared terms
- **Gate-1 audit:** `GATE1_AUDIT.md` in this folder.
- **Unit:** one opportunity per market ticker = its first routed pre-start decision (router v1 + the frozen leaf map as read by `scripts/desk_confirm_read.py`; no router change). The side is held.
- **Comparison:** take at the first later logged quote inside the wait bucket, against take at the first decision. Both pay the far touch plus the exact taker fee.
- **Measure:** d = (first price + fee) - (later price + fee), dollars per contract. The outcome cancels, so **no result is ever read by this test**. A first decision already inside the bucket, or no quote in the bucket, gives no pair (dropped, never zero).
- **Cluster:** the game. Each game counts once: the mean d over its pooled opportunities.
- **Population:** first routed decision at or after 2026-12-23T00:00Z. No exploratory row is in it.
- **Frozen tests:** d uses no outcome, so it discloses nothing about LEAF-MAP-FWD or any other frozen test. The rows do overlap LEAF-MAP-FWD's (every v1-routed row since 11-12 is in that population, so a strictly row-disjoint test of routed decisions cannot exist). H-POOLED-1 (MODEL_FADE) shares no arm; H-EXEC-4 uses fills, which are not read. **This reading of "disjoint" is the window's to accept or reject when it freezes this file.**
- **Looks:** taken on exactly the first n games ordered by start time, so a re-run gives the same number. Between looks the key prints counts only. O'Brien-Fleming shape, one-sided alpha 0.05, stops at the first crossing. Weekly Tuesday 10:00 UTC (I.6); across DESK tests read at the same look, BH q=0.10 applies (I.6).
- **Pass:** z = mean / (sd / sqrt(n)) at or above the look's bound. The 90% game-clustered interval is reported with it. A pass supports a time gate on these leaves as a DEPLOY proposal; it arms nothing by itself.
- **No pass at the last look:** hypothesis closed (this id, parked for R&D). No cell, market or arm closes.
- **Effect size:** half the exploratory difference (chosen as a winner's-curse haircut).
- **Read:** box key `desk_confirm_read`. Constants live in `scorer.TESTS`; a change to them after the first row is a new pre-registration.

## Limits of the evidence
- The exploration used games before 2026-11-12, mostly before the 11-06 data floor.
- d is a price saving on quoted asks, not a fill. Depth at the later quote is not checked (GG-527: not execution evidence).
- Pairs need a quote in the bucket, so markets that stop quoting are not in the measure.
- Secondary, no bound: the average spread narrowing between the two quotes (the mechanism's own check).

## Modal outcome (addendum 2026-12-22 ~20:15Z, before the first row)
Added on the operator's approval (2026-12-22, "Yes proceed with your tasks"). No forward row existed or was read. No constant, look, bound or rule above changes.

**Pass at the one look** (about 8 in 10); no pass about 2 in 10. The exploratory basis is 19 games, so this figure is the least reliable of the three.

Basis: simulation of the looks above with the true effect equal to the design effect (half the exploratory difference), normal game means and the stated sd. It is a power calculation, not new evidence: if the exploratory saving came mostly from the pre-floor data or from noise, the result is no pass.
