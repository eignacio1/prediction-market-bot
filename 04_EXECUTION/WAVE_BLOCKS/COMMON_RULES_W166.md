# Common rules, Wave 166 (SW-11, 2026-12-19)

- **Delivery, Hard Rule 17:** `python3 scripts/prepush_check.py` CLEAN (failures that also fail on origin/main show as PRE-EXISTING), push ONCE, open
  the PR, write the handoff, END. Never wait on CI.
- **Box runs are yours:** commit `04_EXECUTION/BOX_TASKS/requests/<stem>.toml` straight to main (docs-only), one per push, outside 16Z-04Z,
  and read `results/`. If the window closes, hand off as TO RUN.
- **Admissibility (W113):** games after Nov 6 are usable. Only the frozen tests' own populations are sealed until their looks (H-POOLED-1: MODEL_FADE x
  NFL_SPREAD / NBA_SPREAD / NHL_PUCK_LINE from 12-14; H-EXEC-4: demo fills from 11-20; router-v2 / LEAF-MAP-FWD arms from 11-06; verify in HYPOTHESIS_DOCTRINE).
- **Data pulls:** 60 minutes in-session; longer runs as a resumable box key.
- **Unchanged:** challenger only, Kelly 0, the window installs, merge main in, never force-push.

| Block | Owns |
|---|---|
| 166.1 | new `board_draws/prop_shapes.py`, `board_draws/challenger.py` (prop rows only), HYPOTHESIS_DOCTRINE routing lines |
| 166.2 | `scripts/run_pot_of_gold.py` (fixes), `nfl_engine/player_layer.py` (versioned correction only), new `12_EXPLORATORY/nfl_joint_structure/` |
| 166.3 | `12_EXPLORATORY/exec_backfill/`, new arm-cost config + loader, `decision_trees/router.py` (switch-gated read only, golden-tested) |
| 166.4 | `12_EXPLORATORY/nba_props_shape/`, `12_EXPLORATORY/props_collect/` (NBA fixes), a `props_score_nba` key |
| 166.5 | `board_draws/producers.py` + `box_sources.py` (NHL fixes), `board_draws/challenger.py` (NHL game-family rows only), `12_EXPLORATORY/board_anchor/` (NHL key) |

`scripts/box_tasks.py` is shared by every block: each adds its own keys and keeps the others' keys. Merge main in before the push.
