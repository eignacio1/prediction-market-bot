<!-- session-meta
task_id: W160.5
tier: STANDARD
timestamp: 2026-12-16T03:45:00Z
commit: a2ad580
one_line_summary: W160.5 NFL player layer on board_v3 draws + GameDraws adapter + 2 PREREG drafts; PR 797 merged, default OFF.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, BREADTH
gap_measure: D4, D6, B4
gap_delta: none (code and drafts only; nothing logs, no switch on)
pattern_sweep: tap hook additive in _simulate_chunk/simulate; consumers price_board_v3 + board_v3/player_layer/combo_price suites re-run green; share-denominator defect (sum of shrunk rates) found by the v2 comparison, only place it was used was team_slots
surface_delta: 0
-->

# Session handoff: W160.5 NFL player layer on board_v3 draws (2026-12-15 PT)
**Last reviewed:** 2026-12-15. Branch `session/20261216T032019Z-w160-5-nfl-player-v3` (from origin/main cc74c5a). **Merged (PR 797, CI green).**

vision_pillar: DEPTH D4 / D6, BREADTH B4 (NFL props now have one engine price path; nothing logs yet, default OFF)
gap_measure: none moved on a live measure; code + drafts only. gap_delta: 0 (no GG opened or closed; see "not verified" for what should become gaps)
surface_delta: 0 live. New default-inert code: `nfl_engine/v3_players.py`, `nfl_engine/draws_adapter.py`, additive `tap` hook in `board_v3.py` (default None, scores byte-identical, tested), `scripts/w160_5_compare_v2.py` (offline). No cron, no runner, no switch, no box task.
pattern_sweep: the tap hook is additive in `_simulate_chunk` / `simulate` only; consumers of `simulate` (`price_board_v3`, tests) re-run green (board_v3, player_layer, combo_price suites + 15 new tests = 38 pass).

## What was built
1. **Player layer on v3 draws.** A `PlayerTap` watches every scrimmage play inside v3's simulation (own rng stream seed+7919: v3's scores are unchanged with it on). Starting QB gets PASSATT/COMP/YDS/TDS/INT; the target of each pass and the rusher of each run are drawn from point-in-time shares (player's shrunk nflverse rate / league team-game mean 21.967 receptions, 26.809 carries, 2019-2024), receivers get REC/RECYDS, rushers RSHATT/RSHYDS, TD = rush+rec TD, RRYDS = rush+rec. Conservation is exact and tested: receiver yards = QB yards, receptions = completions, carries = team carries, per draw.
2. **Adapter** `nfl_game_draws(...)` -> equal-weight `GameDraws` (v3's anchor tilt solved on the neutral draws, applied to the conditioned draws of the same index, systematic resampling; ESS and distinct source draws stamped). Fields exactly as COMMON_RULES_W160. **160.1's `board_draws/contract.py` is NOT on main**, so the class is imported at call time and the adapter raises `ContractMissing` rather than defining a parallel type; tests use a stand-in with the spec's fields, and the draws price through `sgp_price.price_combo` unchanged (a TD leg x total leg has lift > 1).
3. **Known-answer comparison vs board_v2's layer** (`12_EXPLORATORY/nfl_player_v3/COMPARE_V2.md`, 2025 wk 15, 16 games, model-vs-model, NOT scored vs outcomes): REC v3/v2 0.95, corr 0.99; RSHATT 0.89 / 0.99; TD 1.09 / 0.71; RECYDS 0.94; RRYDS 0.86; PASSYDS 1.01. **The first cut was 25-35% low** (shares divided by a sum of shrunk rates); the comparison caught it and the denominator was changed. Do not re-derive.
4. **PREREG drafts** (for Earl; not frozen): `PREREG_DRAFT_NFL_BOARD_1.md` (router(engine) vs router(serving); **this season can decide only +0.05 to +0.11, modal outcome UNDECIDED**, decision 2027-01-12 / 02-16, sd_d unmeasured), `PREREG_DRAFT_NFL_PROPS_FASTLANE_1.md` (all prop series except KXNFLPASSYDS, which has EXP-037; no power table because n of priced markets is not counted, W32).
5. **Memory per slate (measured, laptop):** n=5,000: 97 MB peak RSS, 5.0 s/game; n=20,000: 112 MB peak (about 90 MB is the pandas/scipy import floor, so ~15-20 MB of draws), 14.5 s/game. Games run one after another (a 14-game slate ~3.4 min CPU, same peak). Box (961 MB, 252 MB low 12-09) not measured: a runner should use n=5,000 first.

## Fast-lane list (families the engine would be first price for)
PASSTDS, PASSATT, PASSCOMP, PASSINT, RECYDS, REC, RSHYDS, RSHATT, RRYDS, TD (anytime). Out: first-TD (not drawn), `...PROT`, `...PRECISE`. KXNFLPASSYDS = challenge lane.

## State
Merged to main via PR 797 after CI green (first run failed the ledger-read guard on the compare script; fixed with a `ledger-read-ok` reason; rebase conflict in DECISION_LOG resolved keeping both sides). Session claim at start was SKIPPED (window error: claim row written only at close). Resume: take 160.5-A (below) or the window's switch-on order; draft PREREGs await Earl.

## TO RUN (window)
- `TO RUN: nothing heavy.` For the fast-lane power table: count priced NFL prop markets per game from the price archive (a box read, window schedules it, outside 16Z-04Z).

## Not verified
- Not scored against any outcome: no frozen gate for the v3 layer. Four stats failed v1's 2025 gate (PASSYDS, PASSTDS, RECYDS, RSHYDS); v3 is not better-validated for them.
- Receiver depth is not modelled (all receivers share one yards-per-catch bank): RECYDS for deep threats is biased toward the middle. QB is the only passer; availability unchecked; overtime has no player stats; QB carries land in "other" unless a QB is a top-3 rusher.
- Integration with 160.1's real `GameDraws` (not on main), the Kalshi series list (survey not on main), the box memory/time, the 45-games-left count, rho and sd_d.
- The shipped roster path (`roster_asof` over the real cache) ran only in the comparison script, offline, on 2025 data; no CI test reads the parquet cache.
- Did not read any forward row (2026 weeks, rule 3); the comparison uses 2025 only, guarded in the script.

## Queued, not started: 160.5-A (QB availability + TD props)
Arrived mid-session. Rule 11 (one session, one deliverable): not folded in. Scope as given: starting QB from the injury snapshot / `nfl_qb_challenger_v1`, point-in-time, shifting v3's pass efficiency / sack / INT params, unknown flagged in `inputs_stamp`; anytime-TD and passing-TD prices; known-answer tests that a backup-QB game moves scoring the way 2016-2025 says (fit early seasons, check later). Notes for whoever takes it: `qb_only_passer` and `availability_unchecked` flags are the hooks; the anytime-TD/PASSTDS arrays already exist in `player_arrays` (what is missing is pricing and a gate); the shift must go in `board_v3._Side` params, which `_simulate_chunk` consumes (the tap does not touch them); v1's PASSTDS gate failed.

## Stray branches seen at close (sweep 2026-12-17T00:54Z; none mine, none merged by me)
In flight, expected: w160-1-board-draws (4 commits; 160.1 contract this adapter needs), w160-3-mlb, w160-6-muse-live-feed, w160-2a-nba. Older unlanded: data/nba-injury-reports (175 commits, 0d), w120-2-candidate-arms (5 commits, 12d, W137.2/139.2/142.5 awaiting merge; also holds a dirty uncommitted tree in the main checkout), w141-6-kv-cache-parked (12d), w1475-gap-burn (11d), rescue/mac-w120-2 (11d), w150-1-stepback (9d), w152-3-nhl-xg (7d), w153-5-pin-bump (7d). Routing is the operator's.
