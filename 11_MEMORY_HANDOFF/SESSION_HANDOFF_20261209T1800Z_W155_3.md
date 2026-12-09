<!-- session-meta
task_id: W155.3
tier: STANDARD
timestamp: 2026-12-09T18:00:00Z
commit: PR #778
one_line_summary: W155.3: audited then froze H-POOLED-1 (F 2026-12-14; looks on the first Tuesday 10:00Z on or after n_k; decision about 2027-01-26), built the once-only look scorer and a counts-only box task, all OFF.
gg_touched: GG-2076 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF (P3)
gap_measure: P3 (next look and its pre-registered modal outcome): H-POOLED-1 now frozen with look 1 expected 2026-12-22 at n=118; open GG +1
gap_delta: +1 GG (GG-2076)
pattern_sweep: grep scripts/ src/ for the Monday/Tuesday date rule and hard look dates (01-06 / 01-13 / 01-22): power_table.py, POWER_TABLE.md, power_table.json, the PREREG and the HYPOTHESIS_DOCTRINE row all carry the Tuesday rule now; the W154.4 draft file is left unchanged on purpose.
surface_delta: 0 live components (one allowlisted read-only counts box task, NOT filed; look mode not allowlisted; no cron, service or switch)
-->
# Handoff W155.3 (PROOF, P3), 2026-12-09

**State:** PR #778. PREREG_POOLED_1.md is FROZEN (approval line: window, under operator delegation 12-08 22:14 PT, DECISION_LOG "Wave 155 window decisions"). **F = 2026-12-14**, valid only if it is on origin/main before 12-14T00:00Z; if the merge slips, F becomes the first Monday after it and the PREREG block and scorer `F` change together as the first amendment.

## Audit (one read-only auditor, no ledger or forward row read)
PASS: boundaries (exact recursion 4.229 / 2.888 / 2.298 / 1.960 / 1.739; at realised fractions within 0.011 z), power (80.2% at +0.03), crossing probabilities, arm_nets exact fee + taker touch, dedupe description, no read of 11-12..F.
**Two text errors found and fixed before freezing** (it called both blocking; neither makes the test invalid):
1. The overlap disclosure missed that LEAF-MAP-FWD scored the NHL puck-line MODEL_FADE lead on 12-05: 169 games, -0.0353 [-0.0778, +0.0057], closed. I checked these against the committed `LEAF_MAP_FORWARD_LOOKS.json`. The rows are disjoint from this test's (>= F). PREREG §1, §4 (prior moved toward zero) and §6 now say it.
2. Look dates 01-06 / 01-13 / 01-22 were not Tuesdays. Now a rule: 12-22, 12-29, 01-12, 01-19, 01-26; decision = look 5, expected about 2027-01-26 (realistic to 02-02), latest 2027-04-13. Power table regenerated.
Applied non-blocking: exactly the first n_k games in start order (no recompute at overshoot); boundaries frozen to 2 dp (2.29 -> 2.30); pre-game rows only (ts before start); a game enters when settled or 48 h after start; first-seen dedupe in sorted-file order; fee wording; sd labelled row-pooled (GG-2076).

## Look-1 expectation
n = 118 games with a position, expected open **2026-12-22 10:00Z** (tight: about 127 games start by 12-21, minus no-position games and settlement lag; may slip a week). Boundary z 4.23. Modal outcome: no crossing (about 6 in 10); P(cross) about 0.33 over the season.

## Built (all OFF)
`scripts/pooled_1_look.py`: `--counts` and `--look`. It drops pre-F rows unread, refuses before the look's moment or below n (exit 2), refuses a second read of a look before opening any ledger (exit 3), writes `looks/LOOK_<k>.json` by exclusive create, prints the pooled statistic and counts only. Counts mode never computes an outcome-dependent number (a test asserts it). 16 fixture tests (refusal, boundaries pinned to the PREREG block, per-game statistic, dedupe vs `retro_route.dedupe`, F cut, once-guard, pre-game and 48 h rules). Ledger-read guard tests and box-task tests pass.

## TO RUN (window)
- `TO RUN: pooled_1_counts_read` - counts only, safe any time; the box task line is in `scripts/box_tasks.py`, not filed by me; streams the settled ledgers once.
- `TO RUN: equal-weight per-game sd and mean for the three families on pre-11-12 held-out games` (GG-2076) **before 2026-12-14** if n_max is to be re-planned; needs a small reader that does not exist yet.
- On each look date after the Tuesday 10:00Z moment: `python3 scripts/pooled_1_look.py --look` as a window task (not allowlisted). Commit its `looks/LOOK_<k>.json`.

## Not verified
- The scorer has run on fixtures only. Whether every shadow row of the three families carries `p_yes` and a `ts_utc` strictly before start is unknown; if many rows fail the pre-game test, n arrives later.
- Real games per week (12-05 constants), the NHL Christmas pause, NFL playoffs, all-star breaks.
- The equal-weight sd (GG-2076); peak RSS on the box (a `MemoryMax=120M` backstop is on the box task; the seen-key set grows with kept rows).
- Merge: see PR #778 status; CI result is recorded there, not here.
