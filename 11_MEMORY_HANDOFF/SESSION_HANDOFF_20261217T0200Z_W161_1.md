# Handoff W161.1 — one pricer, correct settlement (2026-12-17)

<!-- session-meta
task_id: W161.1
tier: STANDARD
timestamp: 2026-12-17T02:00:00Z
commit: ee1268b
one_line_summary: W161.1: NBA legacy pricers are shims over board_draws/price.py (golden 1e-9), NBA overtime settlement, MLB emitter on the real contract (#800 merged with main), GG-2083 duplicate renumbered to GG-2085.
gg_touched: GG-2083, GG-2085
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(a), D4
gap_delta: pricers with their own leg/joint arithmetic 5 -> 3 (see below); GG-2083 gained a measured finding; no gap closed
pattern_sweep: see below
surface_delta: 0 (no cron, no runner, no registry entry)
-->

**Last reviewed:** 2026-12-17. Kelly 0, demo only, nothing new runs. Branch `session/20261217T013257Z-w161-1-one-pricer` (main-based) and `w161-1-mlb-merge` -> pushed to #800's branch.

## Pricers: before -> after
| | before | after |
|---|---|---|
| `board_draws/price.py` | own | **the one** |
| `nba sgp_price.price_combo` / `build_leg` | own arithmetic | shim over `price.price_joint` / `leg_array` |
| `nba combo_price.price_kalshi_combo` | own arithmetic | shim over `price.price_joint` (its NBA `parse_leg` grammar kept) |
| `nfl combo_price.price_combo` | exact over support | **unchanged on purpose** (below) |
| `mlb joint_board.joint_leg` | own | **unchanged** (below) |
Independent leg/joint implementations: **5 -> 3**. Shims proven equal to the PRE-shim code on golden fixtures captured before editing
(`tests/fixtures/w161_1_nba_pricer_golden.json`, 33 cases, both draw types, 1e-9, error behaviour kept) and a test that breaks `price_joint` and
checks the shims break with it.

## Consumers enumerated (GG-072)
`price_kalshi_combo`: `scripts/nba_combo_shadow.py` (l.184, l.256, live via RUNTIME_REGISTRY), tests `test_nba_combo_price`, `test_w144_4_multigame_combo`,
`test_w160_1_board_draws`. `sgp_price.price_combo` / `build_leg` / `LegSpec`: tests only (`test_nba_sgp_price`, `test_nfl_v3_players`, `test_w160_1_board_draws`);
`GameDraws` importers: `nba_combo_shadow`, `contract.py`, tests. All pass unchanged. `nfl_multigame_combo_shadow`, `nfl_combo_shadow`, `nfl_v3_challenger`
import the NFL module, untouched.

## Settlement per sport (home ML + away ML on that sport's GameDraws)
- **NBA board** (`board_draws_nba._break_ties`, ONE hunk, named for 161.4): coin flip replaced by five-minute overtimes (negative binomial, mean score x 5/48, dispersion 1.5 ASSUMED not measured, symmetric). Sum = 1 to 1e-12; overtime adds ~24 points to a tied game's total (the coin flip added 1). Changes board output vs RESULT_W160_2A (calibration read the coin flip): re-run for the window.
- **NBA legacy** (`engine_v2` -> `from_nba`): unchanged, leak pinned by a test (sum 0.984), logged under GG-2083.
- **NHL**: sum = 1 (one credited goal). **NFL**: ties allowed, ML_H + ML_A + tie = 1. **MLB**: sum = 1 (extras; tests on #800).
- **FOUND, not fixed:** after overtime a symmetric NBA game prices home 0.5073 / away 0.4927 (+0.73 pt home): v2 gives home the +1 on half of ties before the board sees them. Details and fix path in GG-2083. Anchoring on the ML pair will feel this.

## #800 (MLB)
Main merged INTO the branch (no force push). Stand-in `GameDraws` removed: `emit_game_draws` returns `board_draws.contract.GameDraws` built by `adapters.from_mlb` (extended: tb / hr / rbi / k, starter strikeouts, F5 period). Stat names are now canonical (`total_bases`, `home_runs`, `rbis`, `strikeouts`; batter K = `batter_strikeouts`, no Kalshi series), ids are MLBAM strings, `as_of` an ISO string, `inputs_stamp` "source @ timestamp" strings. 2,429-game backtest re-run at the original 1,000 draws / seeds: all 870 numbers identical (max abs diff 0.0) — NOTE the backtest never touches the emitter, so that proves the sim is unchanged; the emitter path is proven by a new test (price.py on emitted draws == `joint_board.price_draws`, 1e-12). A first rerun at 2,000 draws was a mistake (baseline is 1,000) and discarded.
Duplicate GG-2083: main's (NBA tie leak) keeps it; the MLB engine-bias entry is **GG-2085** (checked: no GG-2085+ on any remote branch); handoff, DECISION_LOG row and arm index fixed; uniqueness check green.

## Not shimmed (what it would take)
- **`nfl_engine/combo_price.price_combo`**: prices EXACTLY over the board's (margin, total) support points (no Monte Carlo), player legs are fractional vectors P(leg | point) from `PlayerPricer`, and `nfl_v3_challenger` imports its `_holds` / `parse_leg`. Gap to price.py: (1) price.py has booleans over equal-weight draws and `mc_se`; needs 161.2's weights `w` (a board IS a weighted draw set: home=(t+m)/2, away=(t-m)/2, w=board.p) PLUS an exact mode that reports mc_se 0 / n = support size, (2) float leg vectors (leg_array returns bool), (3) output keys `ess`, `series`, `ml_tie_rule_unverified` and PLAYER_FLAGS, (4) NflLeg grammar (`lo`/`hi`, team codes) vs legs.py `Leg`. Do after 161.2 lands weights; golden against the NFL tests first. Not done: wrong to match at 1e-9 with sampling.
- **`mlb_engine/joint_board.joint_leg`**: tuple legs `('hits','home:3',k)`, returns a float. Gap: ~20 lines: tuple -> `Leg` (slot id `slot3`), `from_mlb(draws)` then `price_joint(...)["p_all"]`; `ml` strict `>` equals margin >= 1 on integer runs. Not done: MLB side owned by #800 and `price_draws` (the ladder) is separate; the new #800 parity test already pins equality.

## pattern_sweep
Docs naming a retired pricer: `board_draws/price.py`, `contract.py`, `nba combo_price` / `sgp_price` docstrings updated; `adapters.from_nba` docstring (said "ties already broken there") corrected; GG-2083, COMMON_RULES_W161 (ownership row still says "shims only" for `nfl combo_price`, the block text overrides — window to fix), `board_draws_nba` module docstring (161.4: still says v2 ties are broken "here" by the flip). Not swept: `12_EXPLORATORY/pot_of_gold/COMBO_PREREG.md` names `nba combo_price` as the pricer (still true via the shim).

## Things the window should know
- NHL emitter (`nhl_engine/board_draws_v1`) emits `periods` keyed `1,2,3,"OT"`, and `as_of` as a datetime; legs.py reads `1P..3P` and the contract says ISO strings: a period leg on NHL draws returns `period_not_in_draws`. Not mine; 161.4/161.5 or a new GG.
- STRETCH done: ladder monotonicity property (total, spread, team total, player lines) for NBA, NHL, NFL here and MLB on #800. Placed in `tests/test_w161_1_settlement.py`, not `test_w160_1_board_draws.py`, to avoid a merge fight with 161.2.
- Local Python is 3.9 with no `tomllib`: `test_silent_arms_coverage` and `test_w143_5_disk_rate` fail to collect here (same on main); excluded from my full-suite runs.

## TO RUN
- After this merges and deploys: box task `nba_combo_shadow_readback` (existing allowlist key; the live cron now prices through the shim). Expect: error lines 0 in `logs/nba_combo_shadow.log`, `COMBO_SHADOW_RUN` rows > 0 on a game evening, rows' `p_all` unchanged in kind. Heavy read: outside 16Z-04Z.
- Window: merge #800 (ready), then this branch; 161.4 takes the `_break_ties` hunk and the +0.73-pt home tilt.

## Not verified
The shims on the box's real draws (only fixtures); OT dispersion 1.5 and OT mean scale vs real NBA overtimes; Kalshi's NBA / NHL / MLB settlement rules for overtime and ties read from contract terms (nobody has); NFL tie payout; `pytest -n` unavailable so full suites ran serially.

## Strategic Decisions This Session
| Decision | By |
|---|---|
| None from the operator. Window-owned, taken per the block: main's NBA entry keeps GG-2083, MLB's becomes GG-2085; NFL combo_price NOT shimmed (block text overrides the ownership table); NBA overtime model with assumed dispersion 1.5. | block / this session |

**One thing pending:** window merges #800 then #805 (not merged this session: block says the window merges), then runs `nba_combo_shadow_readback`.
**Resume:** `git checkout session/20261217T013257Z-w161-1-one-pricer`; PR #805. Paper bet count not re-checked this close-out.
