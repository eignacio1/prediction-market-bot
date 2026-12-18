# Common rules, Wave 163 (SW-11, 2026-12-18)

W161's rules (frozen interfaces, admissibility: games before 2026-11-06T01:03Z only, challenger only, Kelly 0, no installs, one box request
per push, outside 16Z-04Z for heavy reads) and **Hard Rule 17** apply: `python3 scripts/prepush_check.py` CLEAN, push ONCE, open the PR,
write the handoff, END. Never wait on, watch or poll CI. The window merges on green and owns CI-only failures.

| Block | Owns |
|---|---|
| 163.1 | new `scripts/run_pot_of_gold.py` + its RUNTIME_REGISTRY entry (paused), `board_draws/challenger.py` (row_source "combo" only), `12_EXPLORATORY/pot_of_gold/` (new files only), a reuse hook in `scripts/combo_rfq_demo.py` (no behaviour change when the new runner is absent) |
| 163.2 | new `12_EXPLORATORY/nfl_props_shape/`. No src edits; #811's files are read-only to it |
| 163.3 | `c5_execution/demo_fill_policy.py` + `c5_execution/arm_orders.py` (new switch, absent = today), `12_EXPLORATORY/demo_pricing/`, one read-only box key |
| 163.4 | `deploy/cron.conf` + `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml` (schedule / flock / caps only), `scripts/mem_sample_read.py`, one read-only box key |
| 163.5 | `board_draws/box_sources.py` (NhlBoxSource), new frozen NHL fit artifact + loader, `nhl_engine/` input helpers, `12_EXPLORATORY/nhl_board_inputs/` |

`scripts/box_tasks.py` is shared by 163.3, 163.4 and 163.5: each adds its own key only and merges main in before the push.
RUNTIME_REGISTRY.toml is 163.4's file; 163.1 and 163.5 add only their own entries.
