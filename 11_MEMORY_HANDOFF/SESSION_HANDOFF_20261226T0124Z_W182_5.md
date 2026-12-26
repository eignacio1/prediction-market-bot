# Session Handoff — 2026-12-26T01:24:25Z (W182.5)

<!-- session-meta
task_id: W182.5
tier: STANDARD
timestamp: 2026-12-26T01:24:25Z
commit: f064224
one_line_summary: W182.5: 4 hockey pairs accepted; three legs beat multiplying in NFL and NHL; nightly parlay log ready, not installed
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4
gap_delta: none (runner not installed, so no parlay cell logs yet)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one cron registered paused, not installed)
-->

## RESULT
- Pairs accepted: NFL 8, NBA 4, NHL 4 (all four hockey pairs, 2025-26).
- Three legs with a 1c link: beat multiplying in NFL and NHL, and now priced. NBA has no qualifying set: untested. Three of seven kinds do not pass alone.
- Replay rows / gzip bytes: NFL 223 / 17,543; NBA 67 / 6,281; NHL 33 / 2,521. Peak 60 MB.
- Covers 8 of 11 cells once installed; cross-category only for all-sport tickets.
- Most replayed tickets span games, where our price is the product. Nothing yet says what buyers overpay.
- File: 12_EXPLORATORY/parlay_182/RESULT_W182_5.md

## METHODS
Pair links to joint prices (M6), judged by log loss against the product and against strong pair x third; 90% by game.
LIBRARY: M6 - a per-sport pass can hide kinds that do not pass alone; report every kind beside it.

## TO RUN
`parlay_log_install` (then `_readback`; undo `parlay_log_uninstall`). Needs approval by name. The disk gate refuses it today (GG-2049).

## OPEN FOR THE WINDOW
- Keep the per-sport three-leg rule, or price only the kinds that pass alone?
- Should 3-4 leg tickets across games count as priced? They read "unproven" today.
- The old NFL combo writers are still in place.

## NOT VERIFIED
- Never run live or on the server; no open asks in the replay.
- No same-game three-leg ticket was priced in the replay (tests only).
- Combo fee .07 assumed. Hockey shootout treatment in Kalshi's total not read.
- Small selection leak in the 1c cut.
