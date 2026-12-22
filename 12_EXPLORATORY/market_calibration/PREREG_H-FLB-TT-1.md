# PREREG H-FLB-TT-1 — buy YES on NFL team totals priced 0.90 or higher, 2-3 h before start

**Status:** DRAFT, NOT FROZEN (W170.1, 2026-12-22). The window or SW-12 rules on it. **Stage:** CONFIRM (HYPOTHESIS_DOCTRINE II.10). Arm RIDE, baseline no bet.
**Drafter's recommendation:** do not freeze it as it stands; see "Size". It cannot reach a verdict within several seasons.

## Mechanism
Favourite-longshot bias: the near-certain rung of a team total is priced below its win rate. It could be false here: every NFL game with a 2 h quote in the exploratory set was a late-window kickoff, those games scored over at every price level, and 33 of 33 games winning has probability 0.19 under fair pricing.

## Cell
| Cell | Exploratory games / n | Net per contract (95% CI) | Judged effect |
|---|---|---|---|
| NFL_TEAMTOTAL, mid >= 0.90, 2 h, YES at the ask | 33 / 148 | +0.0313 [+0.0170, +0.0393] (game-equal mean +0.0308) | +0.0154 |

## Size
Cost about 0.962. Null sd of one game 0.218 (rungs fully correlated), sd at the effect 0.150. 80% power at one-sided 0.05 with three looks: about 1,050 games.
| Look | Games | z bound |
|---|---|---|
| 1 | 350 | 2.96 |
| 2 | 700 | 2.09 |
| 3 | 1050 | 1.71 |
The exploratory capture (17:05-23:45Z) gave a 2 h quote to about one game in three, roughly 95 a season: about 11 seasons. With every game quoted at 2 h (a capture change), about 285 a season: about 4 seasons. The rungs are less than fully correlated, so the size is on the careful side.

## Shared terms
- **Unit:** one per market ticker: the last logged two-sided quote 2 h to 3 h before the milestone start, spread <= 0.10, mid >= 0.90.
- **Measure:** y - (yes_ask + taker fee per contract at 100 contracts). Each game counts once: the mean over its markets.
- **Test:** z = sum of game means / sqrt(sum of game null variances), null = each rung wins with probability equal to its cost. The sample sd is not used (a run with no losing game would give a false pass).
- **Population:** games starting at or after 2026-12-23T00:00Z. No exploratory game is in it. Spread markets (H-POOLED-1) are not read.
- **Overlap to rule on:** unlike the DESK timing tests, this one reads outcomes. NFL team total rows are also in LEAF-MAP-FWD's population. Whether that is disjoint enough is the freezer's call.
- **Looks:** on exactly the first n games ordered by start; between looks the key prints the game count only. Stops at the first crossing.
- **No pass at the last look:** hypothesis closed (this id, parked for R&D). No cell, market or arm closes. A pass arms nothing by itself.
- **Read:** box key `flb_confirm_read` (`scripts/flb_confirm_read.py`, read-only). Constants live in `scorer_flb.py`; a change after the first row is a new pre-registration.

## Limits of the evidence
Exploratory window 2026-11-06 to 2026-12-22; clustering by game only (same-slate games move together); quoted asks, not fills; depth not checked (GG-527).
