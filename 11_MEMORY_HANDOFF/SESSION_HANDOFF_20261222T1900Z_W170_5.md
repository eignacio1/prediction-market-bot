<!-- session-meta
task_id: W170.5
tier: MICRO
timestamp: 2026-12-22T19:42:00Z
commit: c7b978b
one_line_summary: W170.5 PDTP: no durable edge demonstrated; aim at selling long combos (paper only), then late-entry timing, then thin-market fair value
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2/P3
gap_delta: none measured; assessment only (12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

# W170.5 handoff (PDTP edge assessment)

## RESULT
No durable edge is demonstrated (`12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md`; no new measurement). Block asked for Opus; this ran on Sonnet 5.6. Top three theses and first three waves:
1. T1: sell long (8+ leg) combos to retail; test: forward ledger of public prints; dies if markup is under fee plus collateral.
2. T2: late entry and placement; looks 01-05, 01-19 (MLB 04-27); a cost saving, not a source.
3. T3: market-anchored fair value on thin markets; test: held-out blend; prior is against (NBA, MLB, NHL blends added nothing).
4. Verdict: the skeptic wins for the taker book; price-setting is untested, so it gets waves and no money.
5. Wave 171: T1 prereg, extend `combo_public_settle.py` into a ledger, run 169.1's reopen read.
6. Wave 172: T3 blend test on uncovered families; route 170.1-170.4.
7. Wave 173: T2 01-05 looks; put a passing rule in the tree; correlation into the combo pricer.

Add-on: section 12 lists the execution risks. The operator approved its two changes ("All good with the operating changes.").

## METHODS
PDTP, all eleven categories, with subproblem log, claim graph and adversarial pass.

## TO RUN
No box keys, no installs.

## OPEN FOR THE WINDOW
- SW-12 takes the assessment.
- Build before the next wave is drafted: an `Inputs:` line enforced by `wave_preflight_check.py`, and a forward-look ledger.
- Operator has not answered section 10's three questions.
- The main folder sits on `w120-2-candidate-arms` with uncommitted work; sessions started there read November's rules.
- No claim closure row for W170.5: `close_session_claim.sh` refuses from an unmerged branch (GG-451), though session-end step 5 says to run it. From a clean main checkout it would likely write CLOSED for unmerged work, so I did not.

## NOT VERIFIED
170.1-170.4 results were not on main when the assessment was written. Two outside papers were read in part. CI result on PR #856.
