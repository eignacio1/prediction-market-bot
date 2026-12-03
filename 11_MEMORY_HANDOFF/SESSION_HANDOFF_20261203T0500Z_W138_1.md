# SESSION HANDOFF — W138.1 evidence-rate funnel (PROOF)

Branch from origin/main; code merged as #667 and #671, read-only. Deliverable: `12_EXPLORATORY/evidence_rate/FUNNEL.md` (table, classification, calendar), `scripts/arm_funnel_read.py` + box task `arm_funnel_read` (test `tests/test_w138_1_arm_funnel.py`, 8 tests).

## Numbers (sources in FUNNEL.md)
- Caps profile: **raised** (deployed env ARM_BOOK_CAPS=raised; 14,731 rows say `raised`, 393 `base`).
- The ~8 games/wk is H-EXEC-2's FADE **filled** games, not routing. Games with an order SENT run 10-37/wk per arm x family. NBA spread 111 sent -> 60 filled; NBA total 100 -> 36; NBA team total 84 -> **0**; NHL 81/66/92 sent -> 8/4/1 filled; NFL 6 sent of 44.
- Slate vs router: 202 -> 154 NBA per family, 198 -> 159 NHL, 58 -> 44 NFL. Cause unknown -> **GG-2031** (138.2 owns it).
- Fixed and historical (0 rows in w2, w3): ERROR/UNROUTED 11,913 rows (w0-w1 only); day cap 9,486 rows (w1 only, base $50); daily_breaker 690 (w0). Live and by design: NO_BET 157,302; NFL per-leaf rule 13,364 rows (operator 11-17); mid-gap 0.05 (ADR-0072, frozen).
- Unfilled orders are class (d): fill_cause_read 11-29, NHL 79 of 80 sampled, NBA 385 of 400, no print at our price.
- **No flag shipped**: no live cap/bug costs games. arm_sizing.py / arm_orders.py unedited. Frozen tests unaffected.
- Calendar (`funnel_calendar.py`): at 8.24/wk W137.1's dates stand (+0.10 pooled 2027-05; +0.05 pooled 2028-09; +0.02/+0.03 never). At 19 sent-games/wk (conditional on CLV licensing unfilled orders): +0.10 pooled 2027-02-10, +0.05 pooled 2027-09.

## Not verified
Cause of the 24% unseen slate; the 8.24 = FADE-filled-games match is my reading of the data, not a re-derivation; event/cluster cap derivations beyond the W116.2 addendum; weeks use game dates (w0 partial).

## For B-141 (switch-on line)
There is **no W138.1 switch**. The two levers that would raise the settled-game rate are not caps: (1) the NFL per-leaf withholding (`NFL_PER_LEAF_REASON`): turning it off adds NFL orders to H-EXEC-4's population, so the operator decides it after Look 2 (12-08) or accepts that; (2) judging unfilled orders by CLV (H-MEAS-1), which is a measurement decision, not a switch.

## Mistake to report
I ran `gh pr merge 671` straight after the CI watch, so #671 merged while the Test Suite was red. The failing test is W138.3's `tests/test_w138_3_pot_of_gold.py::test_flag_off_is_byte_identical_to_pre_wave`; main was already red on it at a760ea1 before my PR, and #671 touches only the funnel reader and its test. Main still needs that test fixed by 138.3. Log in WINDOW_ERROR_LOG: merge was not gated on the check result.

## Close
vision_pillar: PROOF. gap_measure: P3 dates / evidence rate; gap_delta: 0 dates moved (no flag), cause of the loss named. pattern_sweep: grep ARM_BOOK_CAPS, daily_breaker, MAX_DAILY_LOSS_PCT in src/scripts/tests/deploy: the arm-order book reads no real-money constant; the RIDE-board book still carries $500 / $150 copied from them (ride_orders.py:40-41), unmeasured -> GG-2032, not changed. surface_delta: 1 read-only box task. Pushback: do not read the 8.24 as a routing problem. Surface: main Test Suite red (W138.3). Dependencies: 138.2 for GG-2031.
