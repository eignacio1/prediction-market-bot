# Common rules, Wave 162 (SW-11, 2026-12-17)

**W161's common rules apply unchanged:** frozen interfaces §1, admissibility §3 (games before 2026-11-06T01:03Z only), and standing rules §4
(challenger only; Kelly 0; no installs; one box request per push; merge main in, never force-push).
**From 2026-12-18, Hard Rule 17 replaces "full suite before push" and "the window merges each PR when it is green; post when ready":**
`python3 scripts/prepush_check.py` CLEAN, push ONCE, open the PR, handoff, END. Never wait on CI.
See `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W161.md`.

## Ownership (touch only yours; anything else gets a GG / T)
| Block | Owns |
|---|---|
| 162.1 | the five Wave 161 branches / PRs (#803 #805 #806 #807 + 161.2's), new box_tasks keys `board_anchor_accept_*` (and 161.3's keys if missing), `12_EXPLORATORY/board_anchor/RESULT_W162_1.md` |
| 162.2 | new `12_EXPLORATORY/props_parlays/`, two read-only box keys (`props_parlays_coverage_read`, `props_parlays_score_read`, MemoryMax), no src edits |
| 162.3 | new `scripts/run_pot_of_gold.py`, its RUNTIME_REGISTRY entry (paused), `board_draws/challenger.py` row_source "combo" only, `12_EXPLORATORY/pot_of_gold/` |
| 162.4 | `decision_trees/router.py` (Situation.engine_delta, route_dual record) and `decision_trees/leaf_map.py` (delta split, empty config = today), new frozen split config, `12_EXPLORATORY/anchored_delta/` PREREG finals, new `12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md`, box key `demo_book_funnel_read` |

## New lines
- **box_tasks.py is shared** by 162.1, 162.2 and 162.4, each adding its own keys only. Merge main in before pushing; a conflict there is resolved by keeping both keys.
- **router.py / leaf_map.py carry frozen tests** (H-POOLED-1, LEAF-MAP-FWD). 162.4's change must be byte-identical in output with the split config empty.
  Prove it with a golden test over the frozen leaf map before the PR.
- **Report findings in routing words.** "The engine shape does not beat the generic shape on X" routes X to the generic shape; it closes nothing.
