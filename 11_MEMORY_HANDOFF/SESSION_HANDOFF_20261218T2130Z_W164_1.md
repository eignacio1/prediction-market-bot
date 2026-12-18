# SESSION HANDOFF — W164.1 — 2026-12-18

<!-- session-meta
task_id: W164.1
tier: STANDARD
timestamp: 2026-12-18T21:30:00Z
commit: see PR #817
one_line_summary: W164.1: #817's 1,209 MB was the test importing the NFL engine (pandas + scipy + pyarrow), not the runner; the runner's own NBA path no longer loads it. PM_POT_OF_GOLD classified. Two box keys filed (pot_of_gold_rfq_answers_read, pot_of_gold_dry).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH (B4) unblocked; EXECUTION read-only
-->

## Memory: the cause and the fix
- **Which number is real for the box.** Neither alone. The fixture's 105 MB (local, Python 3.9, macOS) and CI's 1,209 MB (Linux, 3.11) both came from the TEST subprocess, which did `import test_w163_1_pot_of_gold`: that imports pytest, `nfl_combo_shadow` -> `nfl_engine.combo_price` -> **pandas + scipy + pyarrow**, plus the NFL board. CI printed the same 1,210 MB for the old runner and the new one, which is the tell: the cost is shared import work, not pricing.
  Local ladder: bare 7 MB; numpy +18; pytest +9; `nfl_combo_shadow` +45 (the NFL engine); the 200-combo x 20,000-draw pricing itself +3 MB.
- **A real defect behind it.** `run_pot_of_gold.entry_rule` imports `nfl_combo_shadow` for `pick_arm`, so an NBA-only box run loaded the NFL engine too (`nfl_combo_shadow` imported `combo_price` at module top). Fix: `nfl_combo_shadow` loads `nfl_engine.combo_price` lazily (`_cp()`), only where it prices an NFL combo. `pick_arm` / `POT_OF_GOLD_ASK` need none of it. Behaviour unchanged (25 NFL combo tests pass).
- **The test now measures the box path.** One clean process per runner, no test-module import, with the heavy modules it loaded printed; asserts pandas / pyarrow are NOT loaded on the NBA path and peak < 700 MB (cap unchanged).
- **Before / after (local, 3.9 macOS):** runner import 102 MB -> 30 MB; peak 105 MB -> 41 MB (old nba_combo_shadow 44 MB, loads scipy). CI (Linux 3.11) number: read it off the PR's `test` job; I could not reproduce 1,209 MB locally (no Linux here), so the Linux figure is confirmed by CI, not by me. With the anchor ON the runner adds scipy (`board_draws/anchor.py`); `pot_of_gold_dry` measures that on the box.
- **Swap line.** Unchanged from RESULT_W163_1.md "Swap plan" (producer first, one evening of overlap, then retire the three old runners after `pick_arm` / `EDGE_MARGIN` / `POT_OF_GOLD_ASK` move into `src/`). New: step 2's first run is `pot_of_gold_dry` under MemoryMax=300M; a kill there means the swap does not proceed. The box has no swap in these keys (`MemorySwapMax=0`).

## Other changes
- `running_inventory.py`: `PM_POT_OF_GOLD` = switch (engine_model, gate approval: OFF, paused, no cron line until the window approves its install by name), evidence = `exp_output/POT_OF_GOLD/POT_OF_GOLD.jsonl`.
- `run_pot_of_gold.py --dry-run`: prices the slate, writes no ledger row, asks no RFQ; the run line carries `dry_run` and `peak_rss_mb`.
- Box key `pot_of_gold_rfq_answers_read` (`scripts/pot_of_gold_rfq_answers_read.py`, MemoryMax=90M): per night since the first COMBO_RFQ_DEMO record: sent / answered / answer rate / no_quote / not_listed / rfq_failed, latency median / p90 / max, answered YES price vs our engine_p and vs the legs' product, overround. Counts and prices only; no settlement column (a test pins it).
- Box key `pot_of_gold_dry`: `run_pot_of_gold.py --sport nba --draws-root exp_output/BOARD_DRAWS --dry-run` under `systemd-run MemoryMax=300M MemorySwapMax=0`.
- Tests: `tests/test_w164_1_pog_rfq_answers.py` (reader on a fixture ledger, dry-run writes nothing, keys filed). prepush_check CLEAN (1099 passed).

## TO RUN (the window, after the merge, outside 16Z-04Z; one request per push)
1. `pot_of_gold_rfq_answers_read` -> paste the table here (answer rate is the number that decides whether the pot of gold needs another price source).
2. `pot_of_gold_dry` -> the `POT_OF_GOLD_RUN` line's `peak_rss_mb` (a kill under 300M is the finding).

**RFQ answer-rate table: NOT RUN** (box keys are the window's; nothing was run from this session).

## Stretch (not done)
Other price sources per combo (last trade, our own RFQ at a better price, the legs' product): counting them needs the answer rate first; left until the table exists.

surface_delta: +2 read-only/measure box keys, +1 flag (--dry-run), 0 crons.
pattern_sweep: `nfl_engine.combo_price` at module top in scripts/: `nfl_combo_shadow` (fixed) and `nfl_multigame_combo_shadow` (left: it is NFL-only, and nothing on the pot-of-gold runner's path imports it).
