# Session Handoff — 2026-12-16 (W160.1)

<!-- session-meta
task_id: W160.1
tier: STANDARD
timestamp: 2026-12-16T04:00:00Z
commit: 4568827
one_line_summary: W160.1: one shared board (GameDraws contract, ticker->Leg, one pricer, NBA + MLB adapters, dual-p routing record, challenger runner default OFF); golden to 1e-9 against the three pricers it will replace; nothing switched on
gg_touched: GG-2084 (opened)
adr_touched: none
vision_pillar: DEPTH
gap_measure: D4 (whole board from one engine: the shared draw type and pricer exist) / D6 (the router can now be called on an engine price, recorded beside the serving price)
gap_delta: GG +1 (GG-2084); D6 cells wired: 0 -> 0 (nothing wired, by design); sports with an adapter to the board: 0 -> 2 (NBA, MLB); NFL from 160.5, NHL from 160.4
pattern_sweep: strike-convention statements grepped in src/ scripts/ (nba_engine/combo_price.py, nfl_engine/combo_price.py, nfl_engine/forward_test.py, mlb_engine/joint_board.py): one conflict found (GG-2084). Every consumer of `sgp_price.GameDraws` grepped (src/ scripts/ tests/): nba combo_price, nba_combo_shadow.py and their tests; the subclass changes none of them (their tests re-run, 62 passed).
surface_delta: +1 script (run_board_challenger.py, default OFF), +1 registry entry (status paused, no schedule), +0 cron / service / switch on the box. One new env switch name, PM_BOARD_CHALLENGER, unset everywhere.
-->

## What changed
- **`src/prediction_market_bot/board_draws/`** (new). `contract.py`: `GameDraws` subclasses `nba_engine.sgp_price.GameDraws` (existing consumers accept it unchanged) and adds `periods`, `seed`, `model_id`, `sport`, `game_id`, `as_of`, `inputs_stamp`, with alignment checks. `legs.py`: Kalshi ticker -> `Leg`; `parse_combo` for combo (MVE) markets. `price.py`: `price_leg`, `price_joint`, `price_combo` (cross-game = product of per-game joints, flagged `games_independent`). `adapters.py`: `from_nba`, `from_mlb`. `challenger.py`, `store.py`: the one runner's core, ledger schema, draws store.
- **`decision_trees/router.py`**: appended `route_record`, `DualRoute`, `route_dual`. `route()` untouched.
- **`scripts/run_board_challenger.py`**, **registry entry** (`paused`), **`scripts/board_draws_series_survey.py`**, **`12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.{json,md}`**, tests `test_w160_1_board_draws.py` (43) and `test_w160_1_board_challenger.py` (8), fixture `tests/fixtures/w160_1_route_golden.json`.

## The contract (what 160.2-160.5 import)
`from prediction_market_bot.board_draws.contract import GameDraws`. Required: `home`, `away` (n,) final scores. Optional: `periods` {label: (home, away)} where the label is the market's scope (`1H`, `2H`, `1Q`..`4Q`, `1P`..`3P`, `F3`, `F5`, `F7`) and the arrays are scores IN that scope, not cumulative; `players` {(side, player_id, stat): (n,)} with `side` home|away, `player_id` = Kalshi `<INITIAL><SURNAME>` (or `slotN` when only a lineup slot is known), `stat` from `legs.STATS`; `game_id` = the Kalshi event suffix (`26DEC16DALBKN`, MLB with its time `26AUG201835NYYBAL`) so legs of another game are refused; `as_of` / `inputs_stamp` point-in-time. **`n` is a field as the spec says** (last, optional): omitted it is set to `len(home)`; a value that disagrees with the arrays raises. (First merge had it as a derived property and broke W160.4's tests, which pass `n=`; fixed in the follow-up PR.) Sports hand games to the runner with `store.save(root, g)`.

## Families parsed (`legs.parse_ticker`)
Moneyline, spread, total, team total, win margin (buckets and `TIE`), period winner / tie / spread / total / team total (1H 2H 1Q-4Q 1P-3P F3 F5 F7), player props (NBA points rebounds assists threes steals blocks stocks pr pa ra pra free-throws; NFL the 11 player-layer stats; NHL points goals assists saves; MLB hits home runs rbis strikeouts total bases hits-runs-rbis stolen bases walks outs). Named, unpriced: PROT variants, precise totals, double / triple double, first scorer, specials (OT, RFI, innings), both-teams-to-score (tail not verified), every non-game series. Combo (MVE): `parse_combo` splits legs by game, flags same-game vs cross-game vs unparsed (futures, other categories). **Check:** every one of the 380+ per-game sample tickers in the committed survey parses or says why (`test_every_survey_sample_parses_or_says_why`).

## Golden results
- `price_joint` == `sgp_price.price_combo` p_joint, p_naive, lift, and == `nba combo_price.price_kalshi_combo` p_all and flags, on a fixed-seed 20,000-draw game, three combos plus a NO leg: **|diff| < 1e-9** (exact: same arrays, same `quant.sgp` arithmetic).
- `price_joint` == `mlb joint_leg` on `sim.simulate` draws (6,000, seed 11), three combos including a batter-hits leg: **< 1e-9**.
- `route_dual().serving` == `route()`; `route()` == a golden captured from `router.py` at origin/main cc74c5a BEFORE this change, 3 evidence kinds x 300 situations (leaf map: 120 non-NO_BET routes: RIDE 16, FADE 44, MOMENTUM 44; legacy skill: FADE 90).
- Challenger OFF writes nothing; rows are plain JSON, `orders: false`, `kelly_fraction: 0`; schema pinned to `challenger.FIELDS`.

## Deprecation list (replace nothing this slice)
Replaceable by `board_draws.price` once each sport's adapter is the source of its draws:
`nba_engine/sgp_price.py` `build_leg`, `price_combo` (and `LegSpec`); `nba_engine/combo_price.py` `parse_leg`, `price_kalshi_combo`; `mlb_engine/joint_board.py` `joint_leg`; `nfl_engine/combo_price.py` `parse_leg`, `price_combo` (NFL's is an exact joint over the board's support, not draws: moving it to draws makes it sampled, with a Monte Carlo se; 160.5 decides). NOT replaceable by this module (different job, they produce the engine's draws or marginals): `nba_engine/{board,cross_reference,decision_tree,factors_applied,ml_team_total,live*}.py price*`, `nba_engine/{joint,props}.py price_game`, `nfl_engine/{board_v2,board_v3}.py price_board / price_game`, `nhl_engine/{goals,model}.py price_board / price_games`, `mlb_engine/{board,model_lineup,joint_board.price_draws,joint_board.price_games}`. `quant/sgp.py` stays: the new pricer is built on it.

## Series survey (item 2; registry not edited)
`12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.md` (counts, shape, registered Y/N) and `.json` (3 sample tickers + titles per series, the open combo collections). Open now (2026-12-16T03:28Z): NBA 13,285 markets in 140 series (50 game-scoped), NFL 16,452 / 180 (77), NHL 2,829 / 46 (19), MLB 296 / 14 (0 game-scoped: offseason). Open game-scoped series the registry does not name, largest: NBA `KXNBATOTALPRECISE` (3,000+, not modelled), the `...PROT` family, `KXNBAWINMARGIN` 104, the NBA `1H/1Q/2Q/3Q/4Q` and `2H` winner / spread / total / team-total series; NFL `KXNFLRECYDS` 914, `RSHYDS` 417, `TD` 409, `1HTEAMTOTAL` 346, the `1H/2H/1Q-4Q` spread and total series (150-235 each), `FIRSTTD` 181; NHL `KXNHLGOAL` 306, `AST` 165, `TEAMTOTAL` 178, the `1P/2P/3P` winner / spread / total series. Combo collections open: `KXMVESPORTSMULTIGAMEEXTENDED-R`, `KXMVECROSSCATEGORY-R`, `-SHARD1-R`, `-1MISS-R` (size 3-20 for 1MISS, 2+ others); **the single-game NBA and NFL collections had no open collection**, so the registry's `NBA_SAME_GAME_COMBO` / `NFL_SAME_GAME_COMBO` series have nothing listed today. The survey is a snapshot of the sample ticker per series, not a sweep of every market.

## Memory (the one line, on fixtures)
`run()` over 200 rows on one 20,000-draw NBA game raised peak RSS by about **92 KB** (94,208 bytes, macOS `ru_maxrss`, over the process high-water mark); the draws themselves cost 8 B x draws x (2 + players) (about 0.5 MB for the game plus one player at 20,000 draws). One GameDraws is held at a time (rows sorted by event). The box has not run it.

## Found, not fixed
- **GG-2084**: `nfl_engine/forward_test.py` documents strike N as "> N"; live titles (and `combo_price.py`) say ">= N". Frozen test, scoring script not read.
- **NBA ties**: `engine_v2.simulate` can leave ties in the drawn scores (W160.2-A has the gap); the board's ML leg pays neither side on a tie, same as `sgp_price`. The adapter does not patch it.
- **No `COMMON_RULES_W160.md` in the checkout I started in**: `w120-2-candidate-arms` was 3 weeks behind main; the block's files were on `origin/main`. I worked in a fresh worktree off main.

## TO RUN (window; none filed by this block)
- None. Nothing here runs on the box. To switch on later: a sport engine calls `store.save(...)`, then `PM_BOARD_CHALLENGER=on python3 scripts/run_board_challenger.py --rows <shadow ledger> --draws-root <store>`; install and an alarm go in the same PR then.

## Not verified
- Settlement rules (ties, overtime, void) per series: only titles were read. MLB's `>= N` convention: no open MLB game market to read (offseason).
- Both-teams-to-score tail form (`KXNHL1PBTTS`, `KXNFLxQBTTS`); parsed as unpriced.
- `TEAM_CODES` (NFL, MLB, NHL) is hand-listed from the survey's `WINS-xx` series and events; a renamed or added club degrades to "ambiguous" (unpriced), never a wrong split.
- The adapters on the box's real inputs: `from_nba` is tested on a real `joint.simulate_team` output (synthetic two-man roster, same draw index, equals `combo_price`), not on the C2 means or a real roster; `from_mlb` on `sim.simulate` with synthetic probabilities, not a real lineup or `pa_model` output.
- The full test suite; I ran the new tests, `test_decision_router`, `test_leaf_map_router`, `test_router_pot_of_gold`, the NBA / NFL combo and sgp tests, and the runtime and asset registry checks. CI is the rest.
- The challenger on a real shadow ledger (fixture rows only).

## Resume
160.2-160.5 import the contract and register nothing in the runner; the window switches the runner on one sport at a time after its adapter lands. Next: the NHL / NFL adapters (160.4 / 160.5), then a read of this runner on a real shadow ledger.
