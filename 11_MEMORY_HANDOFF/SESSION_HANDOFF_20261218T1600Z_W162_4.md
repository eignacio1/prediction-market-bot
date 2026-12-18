# SESSION HANDOFF — W162.4 — 2026-12-18

<!-- session-meta
task_id: W162.4
tier: STANDARD
timestamp: 2026-12-18T16:00:00Z
commit: see PR
one_line_summary: W162.4: engine delta as a router split (OFF, golden-tested), one final anchored PREREG with pre-floor arms, demo-book execution PREREG draft, box key demo_book_funnel_read
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, EXECUTION, PROOF
gap_measure: D5(b) applied (delta split is now a tested-split candidate in the tree, not yet logging), E1-E3 (a reader exists for the demo-book population), P3 (two modal outcomes written before a row)
gap_delta: D5(b) 0 -> built-off, not applied until a runner passes engine_delta; E1-E3 none measured (no demo-book night read yet); P3 +2 pre-registered modal outcomes
pattern_sweep: Situation / Evidence / Route / DualRoute consumers: `grep -rn "route_dual\|DualRoute\|Situation(" src` -> only board_draws/challenger.py builds a DualRoute and it passes no engine_delta, so its record keys are unchanged (golden covers both frozen maps)
surface_delta: +1 read-only box key (demo_book_funnel_read), no cron, no service, no RUNTIME_REGISTRY entry (box keys are an allowlist, not a runtime)
-->

**Base:** the checkout was 91 commits behind main with none of 161.5; this block ran in `PM-worktrees/20261218T153859Z-w162-4-delta-split-preregs` off origin/main, with `12_EXPLORATORY/anchored_delta/` taken from
`origin/session/20261217T013320Z-w161-5-family-registry` (161.5 is not on main yet; those files arrive in this PR as added, and the two old drafts carry a SUPERSEDED banner). Merge order: 161.5 first if it lands, else this PR carries them.

**1. Engine delta as a split (built, OFF).** `Situation.engine_delta`, `leaf_map.DeltaSplits` + `leaf_maps/delta_split_config.json` (bins -0.05 / -0.02 / 0.02 / 0.05, `splits` EMPTY = no arm), `Evidence.delta_splits` (None = does
not apply), `Route.delta_split`, `DualRoute.engine_delta / delta_leaf`. `record()` gains `engine_delta` and `delta_leaf` only when `engine_delta` is not None. Golden: `tests/golden_w162_4/route_golden.json` (3,795
Situations over the v1 and challenger_w141 maps x 3 model prices; sha of the full route_record + record() per row) was generated from main BEFORE the change; `tests/test_w162_4_delta_split.py` regenerates and compares, and
also proves an engine_delta + the shipped empty config changes nothing in route() and only adds the two keys to record(). 76 existing router / leaf-map tests and `test_golden_replay` pass. **Not done:** wiring
`engine_delta` into `board_draws/challenger.py` (162.3 owns it; the PREREG lists it as a precondition).

**2. Anchored PREREG, FINAL DRAFT for Earl:** `12_EXPLORATORY/anchored_delta/PREREG_FINAL_H-ANCHOR-CMP-1.md` merges the two 161.5 drafts. Arms fixed from 397 pre-floor NBA moneyline games (`fix_arms.py` -> `fix_arms_out.json`,
rule = leaf-map fit 2/3, KEPT gate held-out >= 10 games and > 0): outer bins -> RIDE (held-out +0.016 and +0.034, both intervals include zero), agree bin's FADE NOT kept (held-out -0.214, interval wholly below zero), two bins thin.
Everything else is declared arm-free. **The draft's sd 0.391 was wrong for this contrast: 0.579** (route A rides, route B fades). Consequences: n 830 for +0.05; NBA alone cannot judge +0.05 this season (MDE 0.055);
pooled NBA + NHL reaches 830 on 2027-03-04; NFL 29 games, MDE 0.27. Volumes and the 2027-01-04 start are ASSUMED. Modal outcome: the interval spans zero. The +0.07 pre-floor contrast is mostly route B's fee loss.
The proposed config is `PROPOSED_delta_split_config_nba_ml.json` (not active).

**3. Demo-book PREREG DRAFT:** `12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md`. E2 is the one test per arm family (pooled, O'Brien-Fleming, n 310 / 1,238); E1 and E3 are estimates. Orders per week are DERIVED from the
12-09 `order_attribution_read` (2,888 arm orders a week before the flip, by arm), plus a retention x fill-rate scenario table. **H-EXEC-4 is untouched and still admits post-flip fills (overlap, never pooled). Whether to cut it at the
flip is Earl's call (frozen test); flagged, not done.**

**4. Box key `demo_book_funnel_read`** (`scripts/demo_book_funnel_read.py`, `systemd-run MemoryMax=90M`): per night (04Z to 04Z) since the flip, which it DERIVES from the logs: orders, refused, demo_book_empty, demo_book_read_failed,
filled orders, fill rows, taker share. Counts only; venue fills joined on order_id; no price / outcome column survives to output (tested). `tests/test_w162_4_demo_book_funnel.py` (fixtures only). **The window runs it after 04Z on
2026-12-18.** Not verified on the box: that `logs/props_arm_orders/orders.jsonl` is where props rows land (taken from `props_arm_orders.order_log_path`), and that skip rows carry `meta.book_source` (a demo_book_* reason alone also counts).

**5. HYPOTHESIS_DOCTRINE:** two registry rows (H-ANCHOR-CMP-1, H-DEMO-BOOK-EXEC-1), Last reviewed bumped.

**Decisions for Earl (plain English):** (a) approve or change `PREREG_FINAL_H-ANCHOR-CMP-1.md`, including the two RIDE arms and that NBA alone cannot judge +0.05 this season; (b) should H-EXEC-4 be cut at the flip, or keep the overlap?
(c) the demo-book draft's first real read is tomorrow's funnel run, then freeze.

**Stretch done:** the delta split's power calendar per sport is in section 5 of the FINAL PREREG and `power_final_out.json`.

**not verified:** full suite (this Mac has Python 3.9 without tomllib, and 3.11 with a numpy / pyarrow clash, so `tests/` cannot be run whole here; the files this block touches and the router / leaf-map / box-task tests pass; CI is
the check); the volumes and season dates; that route A's "no net edge after the fee on a liquid leg" holds under a real `anchor()`; the session claim row did not land (push to main was rejected by a concurrent push and I did not push
to main by hand; the claim commit is on this branch).
