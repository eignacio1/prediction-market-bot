# Session Handoff — 2026-12-05 (W145.1)

<!-- session-meta
task_id: W145.1
tier: STANDARD
timestamp: 2026-12-05T09:00:00Z
one_line_summary: W145.1: profit is a banded, regression-backed claim on router v2's pooled model (loose / middle / strict, anchored on constants already registered); D6 layer 5 reports a range with the old count beside it.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: D6 layer 5 (honest profit): a range, not one count
gap_delta: PENDING the box read (see "Today's range"); Mac evidence copy (ends 11-19): 0 / 0 / 0 cells strict / middle / loose
pattern_sweep: grep d6_layers / d6_summary / layer5_net / MIN_HELD_GAMES in src scripts tests -> additive kwarg only; consumers (web_dashboard, distance_to_optimum, d6_trace_read, state_of_the_bot, d6_read) call d6_layers() unchanged and a test pins the output byte-identical without a doc
surface_delta: 0 (one read-only allowlisted box task; no cron, service or switch)
-->

**PR:** #717 (draft opened at +5 min). PREREG `12_EXPLORATORY/profit_bands/PREREG.md` committed before the module ran (addendum 8 written before the first run). Code: `decision_trees/evidence/profit_bands.py`, `scripts/profit_bands_read.py`, `coverage.d6_layers(profit_bands_doc=)` (lazy import, additive), `d6_read` prints band counts, box task `profit_bands_read`. Tests `tests/test_profit_bands.py` (17).

## What it does
1. Corpus: settled shadow rows with `start_time_utc` < 2026-11-12T00:25Z, read one sport at a time, forward rows dropped as read. Split by game 70 / 30 with retro_route's rule.
2. Arm per leaf on the FIT window only: highest pooled-posterior mean (router v2 `fit_tree`, root N(0, .10^2)), if > 0. A leaf with no fit row is NO_BET.
3. Held-out evidence for that arm: game-clustered mean, 90% bootstrap interval (retro_route.boot_ci), one-sided p, pooled posterior fit on the held-out window alone, `mde80` (smallest effect the held-out n could have seen at 80% power).
4. Bands: loose (mean > 0, >= 10 games) / middle (loose + P(net > 0) >= 0.90) / strict (>= 15 games, lower bound > 0, BH q 0.10 over every leaf tested, or a LEAF-MAP-FWD judged leaf: none exists, W145.4 builds that scorer). Each flag is reported on its own; a leaf and cell carry the highest.
5. Mechanics: per arm, net ~ spread + log(1+hours) + price with leaf fixed effects, game-clustered; held-out skill vs the leaf mean alone. Moves no band. Size and placement (contracts, maker share, spread joined from `logs/arm_orders` by order_id) on PRE-CUT fills only, DESCRIPTIVE. Realised basis = the H-EXEC-4 look output only; loose only (a look carries no per-cell posterior or BH list).

## Result on the Mac evidence copy (ends 11-19; the box read supersedes it)
Corpus 547 games (fit 382 / held 165; the frozen map had 375 / 161, so the corpus has grown by late-settling games: `same_split` false, reported).
- **Range 0 / 0 / 0 cells (strict / middle / loose).** 82 leaves have an arm; 81 of them have NO held-out game (they are MLB leaves, and the MLB season sits wholly in the fit window); 1 has 17 held-out games and loses (-0.013).
- **Why the interim 14 was inflated.** For the 115 leaves v1's rule picks (best raw fit mean > 0): the raw fit mean predicted +0.019, the pooled posterior predicted -0.015, the held-out window paid -0.013 (90% interval -0.027 to +0.000). The raw rule is selecting noise; the pooled model is the calibrated one. That is the regression-backed answer to D8.
- Spread coefficient: -0.0065 net per cent of spread (RIDE -0.0038), SE 0.0004: a wide spread costs, mechanically. Held-out skill of the mechanics adjustment: +1% to +2% (RIDE, FADE), ~0 (MODEL_FADE, MOMENTUM).
- PREREG expectation (loose 12-16, middle 3-8, strict 0-2) was WRONG for loose and middle. The expectation reasoned from the interim count, which was selection; the pooled rule does not carry it. Reported, not edited.

## Today's range (box, deployed): PENDING
Filled in below after the merge, the deploy check and the box read.

## NOT verified
- Fill mechanics (size / placement) never ran: it needs the demo client and the box. Unit-tested on synthetic fills only.
- Box memory: 179 MB peak on the Mac for the shadow part (bar 200 MB); the box's own peak with the fills pull is unmeasured.
- Real `look_N_result.json` was only read through its published fields; Look 2 (after 12-08) will carry more cells.
- `guard` CI (Docs Guard) is red on `main` itself ("Gaps-by-arm index is current", the gap burner's closes at cddeb13 / 03181c1 did not regenerate it). Not touched here (Rule 11); regenerating belongs to the burner.
- `tomllib` is missing on this Mac's Python 3.9, so 2 test files cannot be collected locally (CI runs 3.11); 542 relevant tests passed.
- The 11-12 corpus is rebuilt from rows settled by 11-19 (Mac) or now (box), so it holds a few more games than the frozen map. The cut on start time is the same.
