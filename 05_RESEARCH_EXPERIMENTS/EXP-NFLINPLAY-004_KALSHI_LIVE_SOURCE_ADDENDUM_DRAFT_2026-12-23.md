# EXP-NFLINPLAY-004 — NFL in-play price from Kalshi's own live data, dated addendum to EXP-NFLINPLAY-001 (DRAFT)

**Last reviewed:** 2026-12-23 (W176.1). **DRAFT: not registered.** The window registers it (rename, sha-pin) before the first row, or not at all.
No row exists and no box env is set. Shadow only: no order, stake, fill; kelly 0; no kelly import.

## Relation to EXP-NFLINPLAY-001, -002 and -003
Same four cells (NFL ML, spread, game total, team total), a different state source. **004 is judged only on its own rows** (`source = kalshi`,
`experiment = EXP-NFLINPLAY-004`) and is never pooled with 001, 002 or 003. It borrows nothing from their verdicts. They stay registered and unchanged;
no hypothesis is closed by this file.

## What is tested
- **Price (ARITH):** `quant/inplay_nfl.py` as frozen in 001, variances inherited unchanged (`S2_MARGIN_PM` 3.2717, `S2_TOTAL_PM` 3.2161), Q1-Q4,
  **drive term ON** when the live state carries possession, down and yard line (`drive_term = on`), otherwise 0 (`drive_term = no_live_down`;
  reported as a separate stratum). Seconds left comes from the live game clock to 1 s, so no timer declaration is needed.
- **Pre-game line:** margin and total implied by the last Kalshi mids of the spread and total ladders seen **before kickoff**
  (`line_source = kalshi_mid`). This differs from 001 (ESPN line). A game with no pre-kickoff line is not priced (counted). The team-total
  extension is 001's, still unvalidated.
- **FLOW rows:** in words, the flow input is *the points each side scored, and the number of rush, pass and sack plays each side ran, in the last
  5 minutes of game clock, read from Kalshi's play list*. It is **logged, not used**: the FLOW row's `p_yes` equals the ARITH `p_yes`
  (`mode = flow_input_logged`). Nothing is claimed for it. A flow term is a separate pre-registration, written before it is fitted on these rows' outcomes.
- **T5 rows:** the Q4 rows, tagged `T5`. They carry the same state and price as the Q4 ARITH rows: **one population, not two.**
- **Not priced, counted:** overtime, breaks, a fetch older than 90 s, a live game whose newest timed play is older than 300 s, one-sided books,
  unreadable feed (BLIND, a different state from IDLE).

## Measures, judging rule, modal outcome, closing rule
Exactly 002's and 003's: rows and games; Brier vs outcome; Brier of the Kalshi mid on the same rows; gross / half-spread cost / net side by side;
game-clustered bootstrap 95% CI (2000 draws, seed 20261223); outcomes from Kalshi `result`. Judged at >= 40 games and >= 300 priceable rows per
cell; no score is read below that n. Reported Q1-Q3 and Q4 separately.
Modal outcome stated before looking: the model does **not** beat the Kalshi mid net of cost; the expected reading is a routing result
(ride the market / no bet in most leaves). A losing look closes only this hypothesis: "hypothesis closed (EXP-NFLINPLAY-004, parked for R&D)".

## Speed: nothing is claimed
ADR-0068's in-play bar is not shown by these rows. No in-play arm is claimed until the delay test (state first seen by us vs the first quote move,
on NFL games) is read. Sample size for the season left (to 01-10) will not reach the judged n by much or at all; say so at every look.
