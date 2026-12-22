# W169.2 — DESK candidates to CONFIRM

vision_pillar: PROOF
gap_measure: P1 (cells at a scored look / logging); DESK theses at CONFIRM
gap_delta: 3 timing tests pre-registered (0 -> 3 at CONFIRM in II.10); no score read; P1 unchanged until a first look
surface_delta: 2 read-only box keys, 1 script; no cron, no service, no router change
pattern_sweep: none (no defect fixed)

## Gate 1, per candidate (12_EXPLORATORY/desk_confirm/GATE1_AUDIT.md)
- PASS, 0-2 h wait: NFL team total RIDE, NBA team total FADE, NBA team total RIDE (H-DESK-LATE-1); MLB team total RIDE, MLB run line RIDE (H-DESK-LATE-MLB-1).
- PASS, 6-24 h wait: NFL team total RIDE, NFL game total RIDE (H-DESK-MID-1).
- NBA FADE and both 6-24 h cells still lose after waiting; a pass there saves cost, it does not make money.
- FAIL: NHL puck line RIDE (+5.75c as taker, p 0.023; needs p 0.0028 as the best of 36 cells). Parked for R&D.
- FAIL: every other cell of the 12-22 backfill net read that could be checked (4 arm, 36 family x arm, 79 leaf). No new pre-registration from the backfill.

## Look dates (projected; the game count rules)
- H-DESK-MID-1: 32 games Tue 2027-01-05; 48 games Tue 2027-01-19 (likely needs NFL playoffs).
- H-DESK-LATE-1: 77 / 153 / 229 games: 2027-01-05 / 01-19 / 01-26.
- H-DESK-LATE-MLB-1: 170 games, 2027-04-27. Accrues nothing until April 2027.

## TO RUN (after merge)
- `desk_confirm_gate1_read`: the add-on's leaf cells past the box log's 55,000-character cut.
- `desk_confirm_read`: counts from 12-23; weekly on Tuesdays.

## For the window
- Freeze the three PREREGs before the first row (forward start 2026-12-23T00:00Z), and rule on the two calls in DECISION_LOG (paired-net reading; overlap with LEAF-MAP-FWD).
- Wave 168 (#847) landed the DESK-WHEN round mid-session and set its II.10 row to EXPLORED; this branch moves it to CONFIRM. research_desk/theses.toml still says EXPLORED (not this block's file).

## Not verified
- Leaf cells past the cut (above).
- The forward scorer on real box rows: run only on synthetic rows.
- Fills or depth at the later quote: none; quoted price only.
- Arm orders are not read: one order per decision cannot compare two times.
- The DESK-WHEN round's numbers were taken from its report, not recomputed.
