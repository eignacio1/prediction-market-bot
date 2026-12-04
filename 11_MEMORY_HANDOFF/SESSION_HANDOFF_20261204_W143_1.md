# Session Handoff — 2026-12-04 (W143.1)

<!-- session-meta
task_id: W143.1
tier: STANDARD
timestamp: 2026-12-04T19:40:00Z
one_line_summary: W143.1: W142.5's layer-5 net rule finally on GitHub (rebased on main); props arm-order log credits D6 layers 2 and 7 where its rows exist; three counts per sport.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: D6 (honest layer 5; props layers 2 / 7)
gap_delta: frozen map layer 5 by games 23 -> by net 17 cells (NBA 5, NFL 5, NHL 7); props credit is 0 until the box read (fixture: NBA L2 12 -> 18, L7 0 -> 6, wired 0)
pattern_sweep: grep d6_layers/d6_summary/join_fills_for/order_evidence in src scripts tests -> w141_2 challenger test pinned games-based layer 5 (fixed); other consumers unchanged
surface_delta: 0
-->

**PR:** #705 (draft first, branch `session/20261204T190629Z-w143-1-d6-props`). Why W142.5 left nothing on GitHub: it was committed on `w120-2-candidate-arms`, whose PR (#540) merged 11-20; the branch was never PR'd again. Fixed by cherry-picking `7f98144` onto `origin/main` (one conflict in `distance_to_optimum.d6`, resolved onto main's newer box-first function).

## The rule (coverage.layer5_net, unchanged from W142.5)
Layer 5 passes a cell only when a non-NO_BET leaf has test_n_games >= MIN_HELD_GAMES (10) AND held-out net per contract after the exact fee > 0 (frozen map `test_mean`; lower bound `test_lo` shown as `best_lo`). Basis labelled THEORETICAL. Games logged is reported, never passes. A 2-game leaf with a positive mean never passes (n gate first).

## Before / after, per sport, frozen map, 129 registered cells (static, no box rows)
| sport | games-logged | scored | profitable (= layer 5) |
|---|---|---|---|
| NBA | 7 | 7 | 5 |
| NFL | 9 | 9 | 5 |
| NHL | 7 | 7 | 7 |
| MLB | 0 | 0 | 0 |
Total 23 / 23 / 17. Old rule passed 23 (games). Challenger map (leaf_challenger_w141): games 12/10/9 (NBA/NFL/NHL), scored 0, layer 5 passes 0 (it carries counts, not net). `test_w141_2` pinned the old games numbers; updated.

## Props credit (new)
`props_arm_orders` log (`logs/props_arm_orders/orders.jsonl`, installed 12-04 18:48Z) is read by `d6_read` with the existing `load_rows_slim` / `fill_join.load_placed` (no new reader; `join_fills_for(..., extra_logs=)` pulls fills once for both logs; `--props-log`).
- Layer 2: a placed or would-be props order row with a logged `price_yes` for the cell (skips and unpriced rows never count).
- Layer 7: the same rows' post-epoch placed orders with a measured fill / no-fill, via the existing `order_evidence`.
- Layer 6 NOT credited (props rows carry no `size_for`). Props cells stay far from wired (1, 3, 4, 5, 6 still missing).
- Output gains `props_order_rows` and `props_credit` (cells credited). Fixture: 3 props types x T2/T3 -> NBA layers 2: 12 -> 18, 7: 0 -> 6, wired 0.

## CLAUDE.md dated note (for the window)
"D6 layer 5 (2026-12-04, W143.1): a cell passes only when a non-NO_BET leaf has held-out net after costs > 0 on >= 10 held-out games (lower bound shown); basis THEORETICAL until fills (H-EXEC-4 Look 2). Games logged never passes. Reported per sport as games-logged / scored / profitable. NBA props cells credit layers 2 and 7 from logs/props_arm_orders where rows exist."

## Not verified
- Box d6_read after deploy (window reads it); real props rows / fills count unknown, the 12-04 fixture is synthetic. Older box results (pre-W142.5) have no layer5 fields: the D6 row says so.
- LEAF-MAP-FWD forward rows are NOT used (PREREG: no read before 15 forward games per leaf; no per-leaf fill net before Look 2, 12-08). "PREREG judged n" per leaf not wired: MIN_HELD_GAMES 10 is used for all.
- DOCTRINE §7 / W140.3 handoff not re-read in full; `test_mean` cost completeness (exact taker fee, resting-order fees) unchecked.
- OPEN (operator, from W142.5): bar is point estimate > 0 (built, as this brief words it) vs lower bound > 0 (would give 0 cells today).
- Uncommitted work on `w120-2-candidate-arms` in the shared tree left alone.
