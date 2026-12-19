# Common rules, Wave 165 (SW-11, 2026-12-19)

- **Delivery, Hard Rule 17:** `python3 scripts/prepush_check.py` CLEAN (failures that also fail on origin/main show as PRE-EXISTING), push ONCE, open the PR,
  write the handoff, END. Never wait on CI; the window merges on green.
- **Admissibility (W113):** games after Nov 6 are usable. Only the frozen tests' own populations (per HYPOTHESIS_DOCTRINE) are computed blind and
  sealed until their looks.
- **Data pulls:** 60 minutes per session; longer goes to a box key that resumes.
- **Unchanged:** challenger only, Kelly 0, no installs (the window installs), one box request per push, heavy reads outside 16Z-04Z, merge main in, never force-push.

| Block | Owns |
|---|---|
| 165.1 | PR branches #815 #820 #821 #822 #823 (conflict and CI fixes only) |
| 165.2 | PR #817's branch, `scripts/running_inventory.py` (PM_POT_OF_GOLD line), box keys `pot_of_gold_rfq_answers_read`, `pot_of_gold_dry` |
| 165.3 | `scripts/board_draws_produce.py` (--next-slate), `board_draws/producers.py` (NFL ladder lookup), `scripts/archive_market_prices.py` (if it is the cause), `12_EXPLORATORY/board_anchor/run_accept.py` + `acceptance.py`, `12_EXPLORATORY/props_parlays/run.py` (chunking), the four keys in box_tasks.py |
| 165.4 | `deploy/cron.conf`, RUNTIME_REGISTRY entries for run_pregame.py / run_nhl_shadow_staked.py and other 00Z-07Z jobs, big_lock call sites |
| 165.6 | new `12_EXPLORATORY/nba_props_shape/`. No src edits |
| 165.7 | `nfl_engine/player_layer.py` (a versioned correction only; default unchanged), new `12_EXPLORATORY/nfl_joint_structure/` |
| 165.5 | new `board_draws/prop_shapes.py`, `board_draws/challenger.py` (prop-row shape / evidence columns only), HYPOTHESIS_DOCTRINE routing lines |

`scripts/box_tasks.py` is shared by 165.1, 165.2 and 165.3: each adds its own keys and keeps the others' keys. `board_draws/challenger.py`: 165.5 waits for
#820 (165.1) to land before pushing, and merges main in first.
