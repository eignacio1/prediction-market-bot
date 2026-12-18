# Common rules, Wave 164 (SW-11, 2026-12-18)

W161's rules (admissibility, CORRECTED 12-18 15:01 PT: games after Nov 6 are usable for everything except outcome measures on a frozen test's own
population (arm x family / leaf, from its start date), which are computed blind and sealed until the look; challenger only; Kelly 0; no installs; one box request per push, heavy reads outside
16Z-04Z) and **Hard Rule 17** apply: `python3 scripts/prepush_check.py` CLEAN (a test that also fails on origin/main shows as PRE-EXISTING and does
not block), push ONCE, open the PR, write the handoff, END. Never wait on CI.

**Data pulls: 60 minutes of collection per session, then score what exists.** Anything longer becomes a box key that runs overnight in resumable
chunks (164.3 builds the collector). Collect newest first, so a capped sample is the most relevant one.

## Interfaces
- `board_draws.anchor.anchor(g, quotes, *, decision_ts, ess_floor, max_age_s, player_rungs: bool = False) -> AnchoredDraws` (164.2).
  False = today's output, byte for byte.

## Ownership
| Block | Owns |
|---|---|
| 164.1 | PR #817's branch (run_pot_of_gold.py, its test), `running_inventory.py` (PM_POT_OF_GOLD line), box keys `pot_of_gold_rfq_answers_read`, `pot_of_gold_dry` |
| 164.2 | `board_draws/anchor.py`, `board_draws/price.py`, `board_draws/challenger.py` (prop rows' anchor_fn only), `12_EXPLORATORY/props_anchor/` |
| 164.3 | `quant/props_candles.py`, new `12_EXPLORATORY/props_collect/`, box keys `props_collect_nfl_2025`, `props_score_nfl` |
| 164.4 | new `12_EXPLORATORY/nhl_props_shape/`. No src edits |
| 164.5 | new `12_EXPLORATORY/exec_backfill/`, box keys `exec_backfill_calibrate_read`, `exec_backfill_net_read`. No src edits |

`scripts/box_tasks.py` is shared by 164.1, 164.3 and 164.5: each adds its own keys only, and merges main in before pushing.
