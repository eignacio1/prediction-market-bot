## ▶ NOW — WAVE 185 · SW-12 · five blocks, 185.1-185.5: the first arm that pays goes to work

**What this wave is.** Wave 184 found the first arm that pays after costs on data we could test it on: on NBA points and threes, resting a bid on the under one cent inside the spread, four hours out, instead of paying the ask. +2.00c and +2.54c an order; the window rebuilt the replay from nothing and got the same two numbers, regular season alone +2.01c and +2.26c. Every tree has said "no bet" since 183 because taking costs more than anything we know. This wave gives waiting to the trees, lets our own price say where, tries it in every sport and market we already have, prices it with our best NBA player number, and sends each night's fills and results back to it. It joins what we own (DOCTRINE 1c, 7); nothing here is a new model.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 185.1 | **Across:** waiting becomes an arm the NBA prop cells can pick, and is tested on new games | passed on one season already read; reaches no row on the server | 12 NBA prop cells answer "rest here at this price" in shadow, each night scored on real trades |
| 185.2 | **Down:** our price decides which waits | rebounds: +2.16c where our price is under the middle, -1.00c where it is over; 0 of 91 cells decide on the shared game | the first cells whose tree turns on our own price |
| 185.3 | **Across:** football, hockey, and NBA game lines | never tested there; only props in the NBA | each kind of bet has its own answer from a past season, or says it is short of games |
| 185.4 | **Down:** the better NBA player and the better NBA game, run as one | two passed gains never run together; the player gain is not in the switch file; the board can lose a whole series when Kalshi says slow down | one NBA price with both, end to end, read by the choices |
| 185.5 | **Back up:** every night's fills and results move the numbers the trees read | 0 of 5 order streams change a tree; 1,011 cost and 17 resting lessons read by nothing live | last night's fills change tonight's answer, with a floor that stops a bad week from flipping it |

**What it moves:** EXECUTION (185.1, 185.3, 185.5), DEPTH (185.2, 185.4). **What it leaves out, on purpose:** parlays (184.5: market legs price them best and no kind returned anything clear after fees; the log that would teach us more needs an install, put to Earl on its own); the second copy (built in 184.1, its first pull is the window's); baseball.
**Pushback:** (1) One season, read twice. The replay can be right and next month still be zero, so nothing here is called proven until new games say so; 185.1 states how many nights that takes. (2) The fills are the worse bets: unfilled orders would have made more. A real bid also moves the price, and nobody can replay that. (3) The demo market has almost no real NBA prop buyers (655 skips for an empty book), so demo fills would teach us nothing: 185.1 scores against real trades and sends no order. (4) Resting on 33 props a night is one opinion, that people overpay for overs. The window's replay says the nights behave (worst of 183: -$6.00 at $1 a contract, average +$0.72, 39% lose), and 185.1 must check it again on new nights.
**Connector:** all five. At landing the window switches the shadow arm on in the NBA, shows Earl one real night with every answer that changed, and turns on the second price where the server has room.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-40.
**Earl's list:** EL-09 (we sell to the people buying overs off their phones: 185.1 to 185.3), EL-10 (pipes feeding each other, all five), EL-12 (profit by kind of bet, 185.3, 185.5), EL-13 (185.1 step 5).
**Audit:** AUDIT-LINE
**Run by the window:** an independent replay of 184.3 (`12_EXPLORATORY/connection_185/PILOTS.md`): exact on all four stats; bad nights; our price against the under; 184's five results read in full.
**Already ours:** used: 184.3's replay and lessons, `with_rest`, `prop_decision`, `props_v2`, 184.2's second price and switch file, 184.4's `PM_NBA_TRIES`, 183.6's cost lessons, 183.4's results job, `slate_exposure`, 182.1's `pull.py`. Not used, on purpose: `leaf_map.json` as proof (173.7), refitted parlay links (184.5: not accepted), tries terms on rebounds, assists and threes (184.4: nothing).
**If it works / if it fails:** one line in each block.

**Pillars:** EXECUTION (185.1, 185.3, 185.5) · DEPTH (185.2, 185.4).

**Dependencies:** none. Every block starts now. Where a block would read another's output it reads the shared file if it is there and says "none yet" if not; tests use a made-up file in the shared format.

**Rules for all five.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow only: no order of any kind, demo included, no install, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**The shared format is fixed.** The window added the REST arm to `one_machine.py` before this wave: `net` is dollars per ORDER SENT (an unfilled order is 0), with `se`, `games`, `offer`, `start`, `cancel`, `fill`. It is optional in a choices file. Nobody edits `one_machine.py`; if it cannot hold what you need, write one line under OPEN FOR THE WINDOW. Every other arm's `net` is still bought at the ask after the taker fee.
**Nothing live moves when you merge.** A file a running job reads changes only behind a new switch, default OFF, with a test that OFF is byte-identical. No test touches the network.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after. "Better but nothing changed" is reported as not finished.
**A fill.** Filled means a real trade printed strictly THROUGH our price after we would have been in line. A touch is reported beside it, never judged. Worth is per order sent.
**Kalshi.** Reads go to the read host or `api.elections.kalshi.com` (GG-2206). From Earl's Mac at most 4 requests a second in all; an answer of 429 means wait and ask again, never drop the series (GG-2208).
**Last season's lines.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `strike` column or `legs.parse_ticker`, never the digits in the ticker. Hockey's old numbering has not been read: check it first.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. Nothing is fitted on, or looked at from, games from 2026-11-01 on: 185.1 needs them untouched. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line, never built in a loop), `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`: your own rows only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`. `*.jsonl` is ignored by git: `git add -f` your own lessons file. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate them in your PR, never hand-merge. Older waves' worktrees may still be on this Mac with their caches: read, never write.

| Block | Owns |
|---|---|
| 185.1 | `src/prediction_market_bot/board_draws/challenger.py`, `src/prediction_market_bot/decision_trees/arm_costs/resting.py`, new `scripts/resting_forward.py`, new `05_RESEARCH_EXPERIMENTS/EXP_NBAREST_001.md`, new `12_EXPLORATORY/resting_forward_185/` |
| 185.2 | new `src/prediction_market_bot/decision_trees/choices/nba_rest.json`, new `src/prediction_market_bot/decision_trees/rest_answers.py`, new `12_EXPLORATORY/rest_choices_185/` |
| 185.3 | new `src/prediction_market_bot/decision_trees/lessons/resting_other.jsonl`, new `12_EXPLORATORY/resting_everywhere_185/` |
| 185.4 | `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `deploy/board_switches_184.env`, `src/prediction_market_bot/board_draws/box_sources.py`, new `12_EXPLORATORY/nba_as_one_185/` |
| 185.5 | new `src/prediction_market_bot/decision_trees/arm_costs/fresh.py`, `scripts/run_fills_back_nightly.py`, `scripts/results_back.py`, `src/prediction_market_bot/decision_trees/arm_costs/choice_cost.py`, new `12_EXPLORATORY/learn_nightly_185/` |

---

### W185.1 — ACROSS: WAITING BECOMES AN ARM, TESTED ON NEW GAMES

```
W185.1 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-1-rest-live", cd into it, then: python3 scripts/session_start.py W185.1
SUBJECT: NBA prop cells that can answer "rest here", scored each night on real trades
BACKLOG: S-22, S-25
BET TEST: routing
PURPOSE: EXECUTION E2 (NBA). 184.3 found that a NO bid one cent inside, placed 240 minutes out and pulled 30 minutes before tip, was worth +2.00c an order on points and +2.54c on threes. It is wired to nothing. Put it on the cells and find out on games nobody has read whether it is real.
EXPERT: the head of market making at an electronic trading firm; would reject a test whose rules were written after the first night, a fill counted on a touch, and an order "placed" at a price saved after the fact.
IF IT WORKS: 12 NBA prop cells have an arm with a forward record, the first in the project, and it is the candidate for the first demo and later real orders. If it fails, waiting on NBA props is closed as tested (parked for R&D), and we know it in weeks, not a season.
DECIDES DIFFERENTLY: NBA points and threes cells at T2 and T3 (rebounds and assists logged, not judged): from no bet to a resting NO; shown on one real night, every market before and after.
TRAVELS: down to every NBA prop row the board writes · across: the same row fields and scorer take any sport the moment 185.3 hands it a kind · back up: each night's fills and results land in the resting lesson 185.5 reads
ASSETS: cost_in_choice, player_parlay_choices_183, order_permit
TRUTH: none - new games; settlement is Kalshi's own result, checked each night against box scores
Power: the window's replay gives an error of 0.55c on 183 nights and an effect of 2.19c on points and threes together. At one-sided 10% and 80% power that is about 50 nights if the effect is the same size, about 200 if it is half. Recompute it, by night, before the first row, and write the judged number into the pre-registration.
METHODS: M3 (execution), M4 (sequential evidence), M8 (risk), M10. Work as the leading expert in market making.
Inputs:
- `12_EXPLORATORY/resting_184/` (`RESULT_W184_3.md`, `SPEC.md`, `resting.py`), `src/prediction_market_bot/decision_trees/lessons/resting.jsonl`, `src/prediction_market_bot/decision_trees/arm_costs/resting.py` (`rest_answer`, `with_rest`). In git.
- `src/prediction_market_bot/board_draws/challenger.py` (`prop_decision`), `scripts/run_nba_engine_props_shadow.py` (hourly, T2 and T3), `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`. Repo read.
- `12_EXPLORATORY/nba_props_tree_182/pull.py`: how to read one-minute prices and trades for a finished game (about 60 calls a night at 4 a second, under a minute).

Known limits: the season was read by 182.1, 184.3, the window and this wave: only new games confirm. Demo has almost no NBA prop buyers, so no demo order is sent. The board prices at 07:05Z and 14:30Z, not four hours before tip: the hourly props run is the one that sees that minute; say how close it gets. `prop_decision` already logs a "rest" candidate that joins the best price; that is a different offer. No queue or depth data. A row's result fields stay empty until Kalshi settles it: never infer one. GG-2204 (open): the server's memory gate, so the scorer runs under 100 MB.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4; RESULT_W184_3.md; `12_EXPLORATORY/connection_185/PILOTS.md`; HYPOTHESIS_DOCTRINE scaffold; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). What must be saved at the minute of the order for the test to be honest: both sides of the book, the time, the rule version, our price.
2. The pre-registration (~30 min), new `EXP_NBAREST_001.md`, committed before any row. Points and threes unders, one rule, no choice left open: offer, start, cancel, smallest spread, which market when a player has several, what happens on a late scratch. The judged number of nights, one early stop for harm, and the most likely outcome in plain words.
3. The row (~35 min). `with_rest` around `prop_decision`'s answer and in the hourly props run, behind `PM_RESTING_ARM`, OFF: each row says rest or not, side, price, when it would be placed and pulled. Off is byte-identical.
4. The nightly scorer (~45 min), new `scripts/resting_forward.py`: the morning after, for yesterday's declared orders only, read the real one-minute trades, mark filled (through) and touched, settle, write one line an order and one a night. An order not declared before the game cannot be scored. New box keys `resting_forward_run` and `resting_forward_read`; an install prepared, NOT run.
5. The night as one position (~20 min). The declared orders of a night together: what the worst 1% looks like through `slate_exposure`, and the most contracts a night the rule should ever hold. A number, with its derivation, for the day this becomes an order.
6. Dress rehearsal (~20 min). One night from last season, end to end, as if live: declared rows, then scored; the total must match `resting.py` for that night.

The bar: the rehearsal matches `resting.py` order by order; the pre-registration is committed before any row exists; off is byte-identical; the scorer stays under 100 MB on a night of 60 orders. If time runs short: cut step 5 to the worst night only.

Output: RESULT_W185_1.md, SPEC, `EXP_NBAREST_001.md`, the wiring with tests, `resting_forward.py` with tests, the box keys, one night before and after.

Handoff (/session-end): judged nights and the date that lands on, cells that would answer differently, rehearsal match, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.2 — DOWN: OUR PRICE DECIDES WHICH WAITS

```
W185.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-2-our-price", cd into it, then: python3 scripts/session_start.py W185.2
SUBJECT: A tree for the resting arm that asks our own price where to wait
BACKLOG: S-21, S-25
BET TEST: routing
PURPOSE: DEPTH D6 (NBA). Not one of 91 cells decides on our price: 0 of 200 answers change when it moves 3 points, because taking always loses. At the resting price that is no longer true. The window's look: rebounds unders made +2.16c (error 0.82) where our price put the over below the market's middle and lost 1.00c (0.96) where it did not; points and threes held up everywhere except where we were 8 points or more above the market. Build the tree that reads it.
EXPERT: the head of a systematic options desk; would reject a tree cut fine enough to find its own noise, and a signal credited to our price that is really the spread or the hour.
IF IT WORKS: the first cells in the project whose choice turns on our own model, and every better NBA price from now on moves real decisions. If our price adds nothing once spread and stat are known, the simple rule of 184.3 stands and the tree says so.
DECIDES DIFFERENTLY: 12 NBA prop cells (points, rebounds, assists, threes at T1 to T3): which markets rest and which stay at no bet; shown on one real night beside the simple rule.
TRAVELS: down to all four stats' cells · across: the same questions, in the same order, are what 185.3's kinds will be asked · back up: 185.5 updates each leaf's worth
ASSETS: nba_player_price, player_parlay_choices_183, cost_in_choice
PILOT: asking our price first, +2.35c an order on 6,836 orders against +2.19c on 5,984 for the simple rule, same season, not held out `12_EXPLORATORY/connection_185/PILOTS.md`
CHAIN: load M3 > diagnose M4 > build M4 > calibrate M1 > judge M10
TRUTH: NBA prop settlements checked against box scores: 3 of 16,178 differ (window, Wave 184)
METHODS: M3 (execution), M4 (pooling, many cuts), M1, M10. Work as the leading expert in conditional execution.
Inputs:
- One-minute NBA prop prices and trades: `exp_output/NBA_PROPS_W182_1/raw/` in the Mac's main folder; `12_EXPLORATORY/nba_props_tree_182/quotes.json.gz` (our price as `v2`, made without that season, minutes, stars out, back-to-back). If the raw folder is missing, use the one-hour columns in the quotes file and say so.
- `12_EXPLORATORY/resting_184/resting.py` (replay, held-out blocks), `src/prediction_market_bot/quant/` (`partial_pool` and friends in the Toolbox). In git.

Known limits: this is the season that found the arm, so the tree is a candidate and 185.1's simple rule stays the judged one; the tree logs beside it. The window's cut of our price was a look at the same rows. `v2` in the quotes file is the price at four hours, without 184.4's tries term. Few leaves: with 11,500 orders, a leaf under 400 orders cannot show 2c. A better price at the middle can still be a worse bid if we are only filled when we are wrong: judge per order sent.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4; RESULT_W184_3.md; RESULT_W183_2.md (how sharing was judged); `one_machine.py` top to bottom; PILOTS.md.

1. Expert sheet and SPEC (~25 min). The questions, in order, and at most how many leaves: stat, spread, our gap to the middle, how sure we are, star out, hours. Declared before any score.
2. Does our price add anything (~40 min). Per order, held out by date: the simple rule; plus spread; plus our gap; plus the rest. Each step only counts if it beats the step before it. Shuffle our price within a night and stat and run it again: the gain must go away.
3. The tree (~45 min). Leaves with REST's worth, error and games, each starting from its neighbour and moving with its own games. All four stats, so rebounds and assists can earn it where 184.3's blunt rule could not.
4. Both sides (~20 min). Overs never paid blunt (3 to 7% filled). Do they where our price is well above the market? Say it either way.
5. Write and read (~35 min). New `choices/nba_rest.json`, `check_choices` clean; new `rest_answers.py` answers a row from it behind a new switch `PM_REST_TREE`, OFF; beside the simple rule, never instead of it.
6. How much it listens (~15 min). Move our price 3 points on 200 markets and count the answers that change; one real night, simple rule and tree side by side.

The bar: held out, the tree's worth per order beats the simple rule's with the 80% interval of the difference above zero, the shuffled version does not, and at least 10% of answers change when our price moves 3 points. If only the last fails or the first is not clear, ship the simple rule in the choices format and say our price is not yet needed. If time runs short: cut step 4.

Output: RESULT_W185_2.md, SPEC, `nba_rest.json`, `rest_answers.py` with tests, the step table, the shuffle, one night.

Handoff (/session-end): what our price adds in cents, the shuffle, leaves, answers that move, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.3 — ACROSS: DOES WAITING PAY IN FOOTBALL, HOCKEY AND ON GAME LINES

```
W185.3 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-3-everywhere", cd into it, then: python3 scripts/session_start.py W185.3
SUBJECT: The resting arm in football props, hockey props, and NBA totals and team totals
BACKLOG: S-22, S-19
BET TEST: routing
PURPOSE: EXECUTION E2 (NFL, NHL, NBA). 184.3's arm works where people like to buy one side. They like overs and touchdowns in every sport, and the only place we have looked is NBA props. Carry the same test, unchanged, to the kinds of bet we already price.
EXPERT: the head of cross-market execution at a trading firm; would reject a new rule tuned for each sport until one passes, and a sport called dead on a sample that could not have shown it alive.
IF IT WORKS: each kind that passes joins the same shadow arm the day it lands, and the arm is no longer one sport's luck. If it fails everywhere else, waiting is an NBA prop habit and we stop looking for it elsewhere.
DECIDES DIFFERENTLY: 9 NFL player cells, 3 NHL player cells and the NBA total and team-total cells: each gets a REST answer from its own games, or "short of games" with the number it needs.
TRAVELS: down to every kind that passes · across: this is that link · back up: the shared lessons file 185.5 keeps current
ASSETS: nfl_player_price, nhl_player_price, cost_in_choice, near_start_look
TRUTH: football results checked against final scores: 0 of 2,754 differ (Wave 183); prop settlements are checked against player box scores in step 2, before anything is scored
Power: state it by kind before scoring. The NBA's 977 games gave an error of 0.68c on points. A football season is 285 games: expect an error near 1.3c, so only an effect of 3c or more would show there.
METHODS: M3 (execution), M4 (many kinds), M9 (polite pulls), M10. Work as the leading expert in cross-market microstructure.
Inputs:
- `12_EXPLORATORY/nba_props_tree_182/pull.py`, `12_EXPLORATORY/resting_184/resting.py`: the pull and the replay to reuse (expect 15,000 to 25,000 calls at 4 a second, 60 to 100 minutes, in the background). In git.
- Kalshi's public past markets and one-minute prices for 2025-26 (public reads, no key): football `KXNFLRECYDS`, `KXNFLRSHYDS`, `KXNFLPASSYDS`, `KXNFLREC`, `KXNFLANYTD`; hockey `KXNHLPTS`, `KXNHLGOAL`, `KXNHLAST`; NBA `KXNBATOTAL`, `KXNBATEAMTOTAL`. Step 1 checks which existed and how far back prices go.
- `src/prediction_market_bot/quant/money.py` (`fee_rate`): `KXNFLANYTD` charges resting orders a fee; the others listed do not. `kalshi_fees_w92.json` is dated and is not a source.

Known limits: "football has no past season of prop quotes" (183.3) means nobody pulled one, not that none exists: check first. Another block may be pulling from this Mac: 4 requests a second in all, 429 means wait. GG-2199: last season's numbering; hockey's unread. Which strike a player gets must be chosen by a rule that uses only earlier games, as in `pull.py`. Games from 2026-11-01 on are not touched. H-POOLED-1 covers game lines of this season only.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4, M9; RESULT_W184_3.md; `resting_184/SPEC.md`; GG-2199, GG-2208.

1. What exists (~25 min). For each series: listed last season or not, first and last game, whether one-minute prices still come back, median spread, trades a market. One table. Kinds with nothing are named and dropped here.
2. Pull (~60 min, runs while step 3 is written). Raw saved per game so it resumes. Check settlements against box scores on 200 markets a sport.
3. The declared test (~20 min), before any score: 184.3's rule exactly (one cent inside, 240 to 30 minutes, spread 2c or more, worst place in line), both sides, one row a kind. No re-tuning. Any second setting is listed, not judged.
4. Judge once (~35 min). Per order sent, by kind and side, held out by date, corrected for every kind tried across all sports together; both halves; at the ask beside it.
5. Why there (~20 min). Is it the overs? Hit rate against the middle, by kind, on the side people like to buy. One paragraph a sport.
6. Hand it over (~20 min). New `lessons/resting_other.jsonl` in 184.3's row format, `check_lesson` clean; a kind that failed or is short is a row too, marked.

The bar: every listed kind has a row with its worth, error, games and verdict; the correction covers all kinds together; the rule judged is 184.3's, unchanged. If time runs short: cut NBA team totals, then hockey assists.

Output: RESULT_W185_3.md, SPEC, the table of what exists, `resting_other.jsonl`, the pull script with a resume, one football and one hockey game before and after.

Handoff (/session-end): kinds that passed, kinds short and by how many games, where people overpay, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.4 — DOWN: THE BETTER NBA PLAYER AND THE BETTER NBA GAME, RUN AS ONE

```
W185.4 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-4-nba-one", cd into it, then: python3 scripts/session_start.py W185.4
SUBJECT: One NBA price with 184.2's game and 184.4's players together, end to end
BACKLOG: S-18, S-20, S-01
BET TEST: none
PURPOSE: DEPTH D4 (NBA). 184.2 put the better game in the second price (total miss 18.895 to 18.321). 184.4 put the better player means in the shared game (points error 47.20 to 40.81, the biggest player gain we have had). Neither knows about the other: the player switch is not in the switch file, the two were never run together, and the full NBA board path was not run at all in 184.4. 185.2's trees will lean on this price. Make it one.
EXPERT: the release lead at a pricing desk; would reject two gains assumed to add up, and a missing market reported as "no bet".
IF IT WORKS: every NBA total, team total, player and parlay prices off one best game, old price beside it, and one switch turns it on. If the two clash, the pair is named and the weaker stays off.
DECIDES DIFFERENTLY: the 26 NBA cells that read the shared game at T1 to T3; shown on one real game, every price and choice before and after, and which switch moved it.
TRAVELS: down to every NBA cell and parlay leg · across: the lost-series fix serves football and hockey on the same run · back up: each saved price names its switches, so a result finds its cause
ASSETS: nba_total, nba_players_follow_pace, nba_morning_price, nba_player_price, board_second_price, board_low_mem
PILOT: better player means in the shared game, points squared error 40.81 against 47.20 today, never run beside 184.2's bundle `12_EXPLORATORY/per_minute_184/RESULT_W184_4.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA margin and total checked against team box scores, 0 of 4,855 differ; player points against team scores, 0 of 15,552 differ (window, Wave 184)
METHODS: M1 (calibration), M2 (engines, player layers), M9, M10. Work as the leading expert in simulation release.
Inputs:
- `12_EXPLORATORY/switch_on_184/` (`together_nba.py`, `attribute.py`, `RESULT_W184_2.md`), `12_EXPLORATORY/per_minute_184/` (`joint_check.py`, `follow_check.py`, `RESULT_W184_4.md`). In git.
- `src/prediction_market_bot/board_draws/box_sources.py` (`_tries`, `nba()`), `src/prediction_market_bot/nba_engine/` (`shot_volume.py`, `follow_game.py`, `total_v2.py`), `scripts/run_board_engines.py`. Repo read.
- NBA box files: `exp_output/NBA_EVENTS/raw/` in the main folder or an older worktree on this Mac.

Known limits: the server prices the NBA with no injury report, which is why `PM_NBA_NO_REPORT_PRICE` must be on for the rest to act. Points were cut to fit the team on 21% of rows. GG-2192 (players follow the game), GG-2200 to GG-2203, GG-2176 (Muse's lineup file) and GG-2188 (hockey's goalie input) are open: name any you touch. `box_sources.py` says of itself that it was not verified on the server when written. GG-2208: when Kalshi answers an error the first pass drops the whole series and says nothing; the second pass reads the first's market list, so both lose it. Memory is measured on a Mac only. `PM_NFL_OWN_CENTRE` stays a second number, never the price.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9; RESULT_W184_2.md; RESULT_W184_4.md; GG-2208; DOCTRINE 1c.

1. Expert sheet and SPEC (~15 min). What each of the five NBA switches changes, in the order the code applies them, and the two places they could count the same thing twice (pace, minutes).
2. Together (~50 min). Held-out seasons, none on, 184.2's three, the player switch alone, all on: margin and total, each stat, and players summed against their team. One declared bundle.
3. End to end (~40 min). The whole NBA path on the server's own runner, dry, on this Mac with today's inputs: draws, prices, choices, both passes. What 184.4 could not run. Fix what breaks.
4. No market lost in silence (~35 min). The first pass waits and asks again on 429 and on a server error, then writes how many series it asked for, got and lost; a lost series is an ALARM line, not a shorter list. All three sports.
5. The switch file (~10 min). `PM_NBA_TRIES` into `deploy/board_switches_184.env` if the bar is met, with its result file; box key `bundle_nba_dry` still under 300 MB.
6. One real game (~20 min). Every line, player and choice before and after, with the switch that moved it.

The bar: all on beats 184.2's three on player points and on at least one other stat, and is no worse on margin, total or any stat (interval not wholly worse); the full path runs end to end; a made-up 429 loses no series and a made-up outage raises the alarm. If time runs short: cut the "player switch alone" run.

Output: RESULT_W185_4.md, SPEC, the together table, the end-to-end log, the retry with tests, the switch file, one game.

Handoff (/session-end): the bundle, miss before and after, clashes, series lost before and after, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.5 — BACK UP: LAST NIGHT CHANGES TONIGHT

```
W185.5 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w185-5-learn", cd into it, then: python3 scripts/session_start.py W185.5
SUBJECT: Each night's fills, costs and results move the worth the trees read
BACKLOG: S-22, S-24
BET TEST: none
PURPOSE: EXECUTION E1 and PROOF P1 (NBA, NFL, NHL). We have 1,011 cost lessons, 104 result lessons and 17 resting lessons, and no tree reads one: 0 of 5 order streams change a decision. The worth in a choices file is frozen the day it is written. Make it move with what happens, slowly and visibly.
EXPERT: the head of model risk at a market maker; would reject a number that chases last week, and an update nobody can trace back to the nights that caused it.
IF IT WORKS: a kind of bet that stops filling, or starts losing, loses its place by itself, and one that keeps paying gains it. If a season's prior swamps every update, the block says how many nights it takes to move one answer.
DECIDES DIFFERENTLY: every cell with choices, through the worth of each arm; shown on one replayed fortnight: which answers changed, on which morning, and why.
TRAVELS: down to every arm in every cell · across: an update in one kind moves its neighbours a little, by the shared pooling · back up: this is that link
ASSETS: results_back, cost_in_choice, line_choices_shared, player_parlay_choices_183
TRUTH: none - the block predicts nothing; its replay is checked by hand on three orders from log to lesson to answer
METHODS: M4 (sequential evidence, pooling), M5, M8, M11 (model risk). Work as the leading expert in online updating under a safety floor.
Inputs:
- `scripts/results_back.py`, `scripts/run_fills_back_nightly.py`, `src/prediction_market_bot/decision_trees/lessons/` (`execution.jsonl`, `resting.jsonl`), `src/prediction_market_bot/decision_trees/arm_costs/choice_cost.py`, `one_machine.py` (`lesson`, `load_lessons`). Repo read.
- `12_EXPLORATORY/resting_184/resting.py` and the quotes file: a past season to replay night by night. In git; raw prices in the Mac's main folder.
- `12_EXPLORATORY/results_back_183/`, `12_EXPLORATORY/fills_back_183/`. In git.

Known limits: Hard Rule 4: no automatic retraining of a model in production. This updates the worth of an arm from its own results, inside bounds written in advance, and never a model, a frozen test or its books; say so in the file. Demo fills are not real fills and are never pooled with real trades. H-POOLED-1, H-EXEC-4 and LEAF-MAP-FWD rows are sealed and are not read. 185.1's judged rule is frozen: its worth is updated for display and never changes what that test logs. `results_back` is approved and waits on the server's memory; `fills_back` is not installed.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M5, M11; RESULT_W183_4.md; RESULT_W183_6.md; RESULT_W184_3.md; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). The rule on one page: what counts as one night of evidence, how much a season's prior weighs against it, how far a worth may move in a week, when an arm may be switched off by results (easy) and when on (hard). Fixed before the replay.
2. The update (~45 min), new `fresh.py`, pure: a choices file plus the lessons since, gives today's worth and error for each arm, with the nights behind it. Same inputs, same answer.
3. The replay (~40 min). Last season's NBA props, night by night, as if live: the frozen worth against the moving one. Did moving help, hurt or do nothing, per order? Plant an arm that dies in February: how many nights until it is off? Plant one that is only unlucky: is it left alone?
4. Read it (~25 min). `choice_cost.py` and the nightly jobs write and read it behind a new switch `PM_FRESH_WORTH`, OFF; off is byte-identical. The five order streams each write their nightly line in the one format; name any that cannot and why.
5. One fortnight (~15 min). Every answer that changed, the morning it changed, and the orders that caused it.

The bar: the planted dying arm is off within 30 nights, the unlucky one stays on in at least 90 of 100 runs, the moving worth is no worse than the frozen one per order, and any answer traces to its orders in one step. If time runs short: cut the neighbours' share of the update.

Output: RESULT_W185_5.md, SPEC, new `fresh.py` with tests, the switch, the replay, the fortnight.

Handoff (/session-end): nights to switch an arm off, false alarms, streams that now write back, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---
