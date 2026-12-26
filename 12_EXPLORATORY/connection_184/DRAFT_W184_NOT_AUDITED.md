## ▶ NOW — WAVE 184 · SW-12 · five blocks, 184.1-184.5: what we own goes to work

**What this wave is.** Wave 183 joined the parts and no decision changed: at a typical game line the best of the five arms still loses about 1.4 cents after costs, so every answer is "no bet". Two things change that: a better price, or a cheaper way in. We own pieces of both that are switched off or unread. This wave puts them to work, and first makes sure our records cannot be lost. No new building beyond what joins (DOCTRINE 7).

| Block | Link | Today, measured | After |
|---|---|---|---|
| 184.1 | **Back up:** the records every lesson comes from | 10 GB on one disk, no copy (GG-2197); an NBA alarm read the schedule it was checking | one ledger restored from a copy off the server and matched; alarms that do not share a source with what they watch |
| 184.2 | **Down:** what passed is switched on, together, old beside new | 9 of 19 proven gains running; the new ones have never been run together | one full slate a sport priced both ways, and the env file that turns them on |
| 184.3 | **Across:** a cheaper way in | two of our own results disagree on resting bids: +1.6c a fill, and "not a reason to bet" | one answer by kind of bet, wait and place in line, and it is an arm the choices can pick |
| 184.4 | **Down:** what an NBA player does per minute | our player rate is his season so far, with no recent form; half of the miss is shots going in, which nobody can price | the half that can be priced: how many shots he takes tonight |
| 184.5 | **Across:** parlays | on real tickets, linked pairs hit 4.2c more than our linked price says; our own ticket price and the legs' market price were never compared on the same ticket | links right by kind (some too weak, football receivers far too strong), one ticket priced both ways |

**What it moves:** DEPTH (184.2, 184.4), EXECUTION (184.3), BREADTH (184.5), PLUMBING (184.1). **What it leaves out, on purpose:** results teaching every morning (the job works and waits for Earl's yes on `results_back_install`, no terminal needed); rules against code and December's open items (185 or a gap session); baseball.
**Pushback:** (1) 184.4 will not win back "80% of our prop miss". The window's own pilot shows about half of the per-minute miss is whether shots went in. (2) The window told Earl that pricing parlays from the legs' market prices cuts the miss from 11 cents to under 1. Those were different kinds of ticket (2.6% hitters against 37% hitters), so it is not shown; 184.5 tests it properly. (3) A better price is still not a winning bet. Each block says what would.
**Connector:** all five. At landing the window measures 184.2's switches on the server, turns them on beside the old price for one slate a sport, and shows Earl one real game a sport with every decision that changed. Until then none of this counts as finished.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-40.
**Earl's list:** EL-09 (parlays, 184.5), EL-10 (pipes feeding each other, all five), EL-12 (profit by kind of bet, 184.3).
**Audit:** AUDIT-LINE
**Run by the window:** 183.1 NBA re-run, exact (-0.0559, -0.0112); 183.3's parlay file re-run, no difference; RERUN-1835; two pilots (`12_EXPLORATORY/connection_184/PILOTS.md`); answer keys: 0 of 4,855 NBA games, 0 of 15,552 team scores, 3 of 16,178 prop settlements differ.
**Already ours:** used: every switch in 184.2, `follow_game`, `S.shrunk_rate`, the star-out shares, `pairs.py` links, W122's and W173.4's post tables, the 1,011 cost lessons, `silent_arms.py`, `assert_ledger_invariants.py`. Not used, on purpose: `leaf_map.json` as proof (173.7), 183.5's structures (worse nights than `PM_SAME_GAME_DRAWS`, which goes in 184.2 instead), `nba_shot_matchup` (failed 182).
**If it works / if it fails:** one line in each block.

**Pillars:** PLUMBING (184.1) · DEPTH (184.2, 184.4) · EXECUTION (184.3) · BREADTH (184.5).

**Dependencies:** none. Every block starts now; no block reads another's output.

**Rules for all five.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow and demo only: no install, no real order, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**The shared format is fixed.** Nobody edits `one_machine.py`. If it cannot hold what you need, write one line under OPEN FOR THE WINDOW and store it beside your file. An arm's `net` is always bought at the ask and after the taker fee.
**Nothing live moves when you merge.** A file a running job reads changes only behind a new switch, default OFF, with a test that OFF is byte-identical. No test touches the network.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after. "Better but nothing changed" is reported as not finished.
**Last season's lines.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `strike` column or `legs.parse_ticker`, never the digits in the ticker. Hockey's old numbering has not been read: check it before you use last season's hockey lines.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. Nothing is fitted on games from 2026-11-01 on; 184.5 may read the public tickets already read by 183.3, and says so. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`: your own rows only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`. Older waves' worktrees may still be on this Mac with their caches: read, never write. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate them in your PR, never hand-merge.

| Block | Owns |
|---|---|
| 184.1 | new `scripts/ledger_copy.py`, `src/prediction_market_bot/pregame_shadow/silent_arms.py`, `scripts/assert_ledger_invariants.py`, new `tests/test_alarms_do_not_share_a_source.py`, new `12_EXPLORATORY/second_copy_184/` |
| 184.2 | `scripts/board_draws_produce.py`, `scripts/run_board_challenger.py`, `src/prediction_market_bot/board_draws/producers.py`, new `deploy/board_switches_184.env`, new `12_EXPLORATORY/switch_on_184/` |
| 184.3 | `src/prediction_market_bot/decision_trees/arm_costs/`, `src/prediction_market_bot/decision_trees/placement_branch.py`, new `src/prediction_market_bot/decision_trees/lessons/resting.jsonl`, new `12_EXPLORATORY/resting_184/` |
| 184.4 | `src/prediction_market_bot/nba_engine/props_v2.py`, new `src/prediction_market_bot/nba_engine/shot_volume.py`, new `12_EXPLORATORY/per_minute_184/` |
| 184.5 | `src/prediction_market_bot/board_draws/pairs.py`, `scripts/run_parlay_log.py`, new `12_EXPLORATORY/parlay_legs_184/` |

---

### W184.1 — BACK UP: A SECOND COPY OF THE RECORDS, AND ALARMS THAT CANNOT GO BLIND

```
W184.1 - PLUMBING - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w184-1-copy", cd into it, then: python3 scripts/session_start.py W184.1
SUBJECT: A second copy of the records, and alarms that do not share a source with what they watch
BACKLOG: S-27
BET TEST: none
PURPOSE: PLUMBING. Every lesson this bot will ever learn comes from rows on one disk: 7.0 GB of results and 3.2 GB of logs, no copy anywhere (GG-2197). Rows logged before a game cannot be made again. And in December an NBA alarm stayed quiet because it read the same broken schedule as the job it was watching (GG-2194).
EXPERT: the head of data operations at a trading firm; would reject a backup nobody has restored from, and an alarm that asks the patient how he feels.
IF IT WORKS: losing the server costs a day, not a season, and a dead part is seen the same day. If a part stays blind, it is named.
DECIDES DIFFERENTLY: no bet changes. Every cell's record survives the server, and a cell that stops writing is seen from outside its own inputs.
TRAVELS: down to every ledger the trees learn from · across: one alarm rule for all four sports and all order streams · back up: a silent cell reaches the window the day it goes silent
ASSETS: results_back, facts_on_rows
TRUTH: none - the block predicts nothing; its restore is compared row by row with the original
METHODS: M9 (one-gigabyte box), M12 (reliability). Work as the leading expert in data reliability.
Inputs:
- `scripts/disk_read.py`, `scripts/box_tasks.py`, `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml`. Repo read.
- `src/prediction_market_bot/pregame_shadow/silent_arms.py`, `scripts/assert_ledger_invariants.py`, `src/prediction_market_bot/c1_signal_ingestion/nba_static_schedule.py`. Repo read.

Known limits: GG-2197 (open), GG-2194 and GG-2195 (open until the near-tip NBA cells are proven). The server has 1 GB of memory and 77% of its disk used: an archive of everything will not fit beside the original. `data_offload.py` is a downloader, not a backup. Nothing is deleted, on the server or anywhere. GG-2161 (stale football quotes) and GG-187 (an old baseball formula the integrity check cannot use) are open and not touched.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M9, M12; GG-2197, GG-2194, GG-206 in GOVERNANCE_GAP_LOG.md; RESULT_W182_6 in `12_EXPLORATORY/server_room_182/`.

1. Expert sheet and SPEC (~20 min). Every folder under `exp_output/` and `logs/`, in three lists: cannot be made again (pre-game rows, order logs, books, frozen tests), can be fetched again, can be computed again. Only the first list must have a copy.
2. Where the copy lives (~20 min). Compare, at $0: a weekly pull to Earl's Mac, and files attached to our own private GitHub repository. For each: size limits read from the provider's own page, what happens when the Mac is asleep, who can read it, how a missed copy is noticed. Recommend one; the window puts it to Earl.
3. The copier (~45 min), new `scripts/ledger_copy.py`: streams one file at a time, compresses, writes a checksum and row count for each, only what changed since the last copy, memory under 100 MB, never deletes. No secrets: refuse any `.env`, key or token file, with a test.
4. The restore (~20 min). The same script restores one named ledger to a new folder and compares rows and checksum. Prove it on a made-up ledger; prepare box keys `ledger_copy_dry` and `ledger_copy_one` for the window. No install is run.
5. Alarms with their own eyes (~40 min). List every alarm, what it reads and what the job it watches reads; any shared source is a fault. Fix silent_arms for all three live sports with a second schedule source already in the repo. A new `tests/test_alarms_do_not_share_a_source.py` fails when a new alarm shares one.
6. The live books are checked (~15 min). `assert_ledger_invariants.py` covers only the old baseball books: add the NBA, NFL and NHL shadow ledgers, alarm only.

The bar: a ledger restored on the Mac matches in rows and checksum, the copier stays under 100 MB on a 1 GB made-up folder, and with December's broken NBA schedule replayed, the alarm fires. If time runs short: cut step 6.

Output: RESULT_W184_1.md, SPEC, `ledger_copy.py` with tests, the two box keys, the alarm table, `tests/test_alarms_do_not_share_a_source.py`.

Handoff (/session-end): GB that cannot be remade, the recommended home and why, peak memory, alarms that shared a source, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.2 — DOWN: SWITCH ON WHAT PASSED, TOGETHER, OLD BESIDE NEW

```
W184.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-2-switch-on", cd into it, then: python3 scripts/session_start.py W184.2
SUBJECT: Every proven gain on together for one slate a sport, old beside new
BACKLOG: S-18, S-15
BET TEST: none
PURPOSE: DEPTH D4 (NBA, NFL, NHL). Nine of nineteen proven gains are running. The rest each passed alone and sit off, and nobody has run them together: two that both fix the same miss could fix it twice. Run them as one, find any that clash, and hand the window one file that turns them on.
EXPERT: the release lead at a pricing desk; would reject ten changes switched on at once with no way to see which one moved the price, and a release with no way back.
IF IT WORKS: three sports price tonight's games with everything we have proven, beside the old price, and the new tree can lead the demo orders after one full slate. If two clash, the pair is named and the weaker one stays off.
DECIDES DIFFERENTLY: every NBA, NFL and NHL cell that reads the shared game, at T1 to T3; shown on one real game a sport, each price and each choice before and after.
TRAVELS: down to every game line, player and parlay in three sports · across: one switch file and one clash test for all sports · back up: each saved price names the switches it was built with, so a result finds its cause
ASSETS: nba_total, nba_players_follow_pace, nba_morning_price, nfl_players_follow_team, nfl_own_centre, nhl_endgame, board_low_mem, line_choices_shared, player_parlay_choices_183
PILOT: none of these has been run together; alone, the NBA total misses by 18.312 against 18.479 (re-run by the window, `12_EXPLORATORY/nba_total_182/`)
CHAIN: load M1 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA margin and total checked against team box scores: 0 of 4,855 differ (window, `truth_games.py`); football 0 of 2,754 (Wave 183); hockey unchecked, step 2 checks it first
METHODS: M1 (calibration), M2 (engines), M9, M10. Work as the leading expert in release engineering for simulation pricing.
Inputs:
- `scripts/running_inventory.py`, `scripts/job_memory_fit.py`, `02_ARCHITECTURE_DESIGN/ASSET_BOARD.md`: what is on, off and why. Repo read.
- `scripts/board_draws_produce.py`, `scripts/run_board_challenger.py`, `src/prediction_market_bot/board_draws/`. Repo read.
- `12_EXPLORATORY/one_game_183/` (`one_game_nba.py`, `one_game_nfl.py`), `12_EXPLORATORY/nba_total_182/`, `12_EXPLORATORY/line_choices_183/`, `12_EXPLORATORY/player_choices_183/slate.py`. In git.

Known limits: `PM_NBA_PACE_FOLLOW` does nothing unless `PM_NBA_TOTAL_V2` and `PM_NBA_WHO_PLAYS` are on. The server prices the NBA without an injury report, so `PM_NBA_WHO_PLAYS` has not been used on any live game; `PM_NBA_NO_REPORT_PRICE` is for exactly that case. Memory is measured on a Mac only: the window runs the server dry runs. GG-2201 (hockey and baseball players follow the game too much), GG-2202 and GG-2203 stay open and are not fixed here. `nfl_own_centre` is not proven: it is logged as a second price, never the price. The old tree keeps logging for the frozen tests. `running_inventory.py` is a list, not proof that anything runs: the window's server read decides.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9, M10; RESULT_W183_1.md; RESULT_W183_2.md; RESULT_W182_7.md; RESULT_W182_4 and RESULT_W182_6 in `12_EXPLORATORY/`; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). One table: every switch that is off with a passed result, what it changes, what it needs on first, what it could double-count with, what it costs in memory. Say for each: in, or out with the reason.
2. Alone and together (~55 min). Last season's held-out games, NBA, NFL, NHL: the miss on margin and total with none on, each alone, and all on. A switch that helps alone and hurts in company is a clash. One declared bundle a sport.
3. Old beside new (~35 min). One run writes both prices for each game, the new one stamped with its switches; the old rows stay byte-identical. The choices (`PM_ONE_MACHINE`, `PM_ONE_MACHINE_PLAYERS`) read the new price.
4. The switch file (~15 min). New `deploy/board_switches_184.env`, one bundle a sport, each line with its result file, and the one line that turns it all back.
5. The server's room (~20 min). Peak memory on the Mac for the full bundle a sport with `PM_BOARD_LOW_MEM` on; prepare box keys `bundle_nba_dry`, `bundle_nfl_dry`, `bundle_nhl_dry` with a 300 MB cap for the window.
6. One real game a sport (~25 min). Every line, player and choice, before and after, and which switch moved it.

The bar: in each sport the bundle's miss on held-out games is no worse than the best single switch and better than none on; the old rows are byte-identical; and one game a sport lists every price and choice that changed. A sport that misses the bar ships the best smaller bundle and says so. If time runs short: cut hockey's single-switch runs to the endgame.

Output: RESULT_W184_2.md, SPEC, the switch table, the bundle file, the dry-run keys, three games before and after, tests for "off is identical" and "every price names its switches".

Handoff (/session-end): the bundle a sport, miss before and after, clashes, choices that changed, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.3 — ACROSS: A CHEAPER WAY IN

```
W184.3 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-3-resting", cd into it, then: python3 scripts/session_start.py W184.3
SUBJECT: When waiting at a better price beats paying the ask
BACKLOG: S-22
BET TEST: routing
PURPOSE: EXECUTION E2 (NBA, NFL, NHL). Taking the ask costs 1.7 to 4.7 cents and the typical best arm is 1.4 cents short after that cost. So the cost is the difference between bet and no bet. Our own two results on waiting disagree: on NBA props a bid one cent inside, four hours out, made +1.6c a fill (0.2 to 3.1) over 862 games; 183.6 found 30-minute bids add .04 to .06c. They used different waits and different places in line. Settle it.
EXPERT: the head of market making at an electronic trading firm; would reject a fill counted when the price only touched, and an average that hides that the unfilled orders were the good ones.
IF IT WORKS: "no bet at the ask" becomes "rest a bid at this price, this long before the game" in the kinds of bet where it pays, and the choices can pick it. If it does not pay, waiting is closed as tested (parked for R&D) with the number of games a two-cent gain would have needed.
DECIDES DIFFERENTLY: every NBA prop cell and every game-line cell now at no bet because of cost; shown on one slate: which would rest a bid, where, and at what price.
TRAVELS: down to every arm that dies on cost · across: a kind with few games starts from its neighbour's · back up: each fill and miss updates the resting lesson of its kind
ASSETS: cost_in_choice, line_choices_shared, player_parlay_choices_183, order_permit
TRUTH: NBA prop settlements checked against box scores: 3 of 16,178 differ, all rebounds one apart (window, `truth_props.py`)
Power: 862 games gave +1.6c with an interval 2.9c wide; a true +1.6c on a fresh half of the games has an interval about 4c wide, so a pass needs all games or a gain near 2.5c. State the size this test can see, by kind, before scoring.
METHODS: M3 (execution), M4, M5 (orders we did not send), M10. Work as the leading expert in market microstructure.
Inputs:
- `12_EXPLORATORY/nba_props_tree_182/analyze.py` (`resting`), `build.py`, `quotes.json.gz`, `RESULT_W182_1.md`. In git.
- `12_EXPLORATORY/posted_price/posts.parquet`, `12_EXPLORATORY/entry_policy/intents_scored.csv`, `12_EXPLORATORY/fills_back_183/RESULT_W183_6.md`, `src/prediction_market_bot/decision_trees/lessons/execution.jsonl`. In git.
- `src/prediction_market_bot/decision_trees/arm_costs/`, `placement_branch.py`, `src/prediction_market_bot/quant/money.py` (`fee_rate`, maker side). Repo read.

Known limits: the +1.6c was not planned in advance, sits on 2025-26 only, and the unfilled orders would have earned 3.9c: the fills are the worse ones. Under bets made +2.4c on 33% fills, over bets lost 3.0c on 6%: the side was seen after the fact. Place in line is unknown. Demo fills are not real fills and are never mixed in. H-EXEC-4's fill outcomes stay sealed: whether and when an order filled, never what it won. Fees come from `money.py` `fee_rate`; `kalshi_fees_w92.json` is dated and is not a source.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M5; RESULT_W182_1.md section 6; RESULT_W183_6.md; RESULT_W172_2 and RESULT_W173_4 where they exist; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~25 min). The two results side by side: price offered, hours out, wait, what counts as a fill, place in line, games. Rerun 182.1's number first and write whether it reproduces. Then declare the grid: a few waits, a few offers, a few start hours.
2. A fill that can be believed (~35 min). Filled only if a trade prints through the price, best and worst place in line both reported, the maker fee charged, the price move after the fill kept.
3. Judge once (~45 min). Whole games held out by date. Worth of an ORDER, not of a fill: fill chance times net, so an order that never fills is worth nothing. By kind of bet, side and price range, against taking the ask and against no bet.
4. What we do not get (~20 min). What the unfilled orders would have made, and whether taking the ask late rescues any of it after its cost.
5. Into the choice (~35 min). New `lessons/resting.jsonl` in the shared format; behind a new switch `PM_RESTING_ARM`, OFF, a choice may answer "rest at this price" where the worst-place number is above zero. Off is byte-identical.
6. One slate (~20 min). Every market: its answer at the ask, and its answer when it may wait.

The bar: held out, the worth of an order at worst place in line has a 90% lower bound above zero in at least one kind of bet, counted after correcting for the kinds tried; and the older two numbers are explained by wait and place in line or one is withdrawn. If time runs short: cut step 4's late rescue.

Output: RESULT_W184_3.md, SPEC, the side-by-side table, `lessons/resting.jsonl`, the switch with tests, one slate.

Handoff (/session-end): worth of an order by kind, which older number stands, answers that changed, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.4 — DOWN: WHAT A PLAYER DOES PER MINUTE

```
W184.4 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-4-per-minute", cd into it, then: python3 scripts/session_start.py W184.4
SUBJECT: How many shots, passes and rebounds an NBA player gets tonight, not only on average
BACKLOG: S-19, S-28
BET TEST: none
PURPOSE: DEPTH D1 (NBA). Eighty percent of our NBA player miss comes from what he does per minute, and our rate per minute is his season so far, with nothing about his last week, tonight's opponent or tonight's teammates beyond a missing star. The window's pilot: about half of that miss is whether shots went in, which nobody can price. The other half is how many he takes, and that is where the work is.
EXPERT: the lead analyst of an NBA front office; would reject a hot-hand story told with makes, and a matchup effect found on ten games.
IF IT WORKS: points, assists and rebounds price off the shots and touches he should get tonight, and every parlay with him in it follows. If a source adds nothing, it is closed with its number, and that goes for PAM and Muse's files too.
DECIDES DIFFERENTLY: the 13 NBA player cells at T1 to T3 and every NBA parlay leg; shown on one real game, each player before and after.
TRAVELS: down to every NBA player, team-total and parlay price · across: the same split (tries, then makes) is written so football targets and hockey shots can use it · back up: each miss is filed as tries or makes, so we stop chasing luck
ASSETS: nba_player_price, nba_star_out_shares, nba_players_follow_game, nba_players_follow_pace
PILOT: last five games' shot volume at weight .30, squared miss on points 34.300 against 34.574, change -0.274 (se 0.049), real minutes given `12_EXPLORATORY/connection_184/pilot_rate.py`
CHAIN: load M2 > diagnose M2 > build M2 > calibrate M1 > judge M10
TRUTH: player points summed checked against team scores: 0 of 15,552 differ (window, `truth_games.py`)
METHODS: M1, M2 (player layers), M4, M10. Work as the leading expert in basketball player projection.
Inputs:
- `src/prediction_market_bot/nba_engine/props_v2.py` (`rate`, `usage`, `star_increment`), `follow_game.py`. Repo read.
- Box and play-by-play files 2021-22 to 2025-26: `exp_output/NBA_EVENTS/raw/` in an older worktree on this Mac (`w177-land-all` or the main folder); if missing, the session says so and uses the public files the loader in `12_EXPLORATORY/one_game_183/tables.py` expects.
- `12_EXPLORATORY/nba_props_tree_182/RESULT_W182_1.md` (where we miss), `12_EXPLORATORY/pam_nba_engine/`, `12_EXPLORATORY/nba_props_role/`, `12_EXPLORATORY/nba_lineups/`, `12_EXPLORATORY/muse_consumer_map/`. In git.

Known limits: GG-2192 (open until the window closes it): players follow the game's points since 12-25; do not add that effect again. GG-2203: the game and the player price keep two sets of minutes; use the player price's. The pilot was given the real minutes and orders games by id. Shot matchups already failed (Wave 182). Threes: accuracy is 58% of the miss. Playoff rows carry a large part of the gap and sit in one block of dates. Muse's archive is read only through files already in this repository: never clone it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W182_1.md sections 2 and 4; RESULT_W183_1.md; the W180.1 result for `props_v2`; `12_EXPLORATORY/connection_184/PILOTS.md`.

1. Expert sheet and SPEC (~20 min). Points, rebounds, assists, threes: split each miss into minutes, tries per minute, and makes. Say what share could ever be priced. That number is the ceiling, and the report leads with it.
2. Recent form in tries (~40 min). Last five and ten games' shot volume, assist chances where we have them, rebound chances; each pulled toward the season by its own games. Fit on 2021-24, read 2024-26. Makes are never given recent form unless the data insists.
3. Tonight (~45 min). One at a time on top of step 2: opponent (tries allowed to his role), teammates in and out beyond the star rule, PAM's role, rest. Keep what still helps with the others in; list what did not.
4. The files nobody reads (~20 min). Muse's NBA tracking files in this repository: which could feed step 3, which are too thin, which have no use. One line each.
5. Wire it (~35 min), new switch `PM_NBA_TRIES`, OFF, in `props_v2.py`. Off is byte-identical. Check it with `PM_NBA_PACE_FOLLOW`: pace must not be counted twice.
6. Against the market (~20 min). On 182.1's quotes: our distance to Kalshi before and after, tight quotes apart. Reported, not the verdict. One real game, every player before and after.

The bar: on the reading seasons, squared error on points and on at least one of rebounds or assists falls with the interval clear of zero, no stat gets worse, using our own expected minutes and not the real ones. If time runs short: cut rest from step 3.

Output: RESULT_W184_4.md, SPEC, the ceiling table, `shot_volume.py` with tests, the switch (OFF), one game before and after.

Handoff (/session-end): the ceiling, what was kept and what was not, error before and after by stat, distance to Kalshi, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.5 — ACROSS: PARLAYS, PRICED FROM THEIR LEGS, BOTH SIDES

```
W184.5 - BREADTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-5-parlays", cd into it, then: python3 scripts/session_start.py W184.5
SUBJECT: One parlay ticket priced both ways, and links that match real tickets
BACKLOG: S-25
BET TEST: routing
PURPOSE: BREADTH B4 (NBA, NFL, NHL). Our parlay price said 26% on tickets that hit 37% of the time. The legs' market prices looked far better, but on different tickets: long ones that hit 2.6%. No ticket has ever been priced both ways. And on real tickets, two linked legs from one game hit together 4.2c (1.5 to 6.9) more often than our linked price says, so most links look too weak, while football's receiver pairs are known to be far too strong (GG-2189). Pot of gold needs both answers: when a longshot is worth buying, and when a ticket is worth selling.
EXPERT: the head of same-game parlay pricing at a sportsbook; would reject a joint price tested only on ten-leg tickets, and links fitted on the tickets people chose to buy.
IF IT WORKS: each ticket is priced from its legs with links that match what happens, and buy, sell or pass follows for either side. If the legs' prices are no better on the same tickets, 183.3's switch stays off and the reason is written.
DECIDES DIFFERENTLY: the NBA, NFL and NHL parlay cells and pot of gold in each: which tickets we would buy, sell or pass, before and after; shown on one night.
TRAVELS: down to every parlay cell and the pot-of-gold arm · across: one way to build a ticket for three sports, links shared where a sport has few games · back up: each settled ticket says whether the legs or the links were wrong
ASSETS: parlay_pairs, parlay_log, player_parlay_choices_183, nba_players_follow_game
TRUTH: NBA prop legs checked against box scores: 3 of 16,178 differ (window, `truth_props.py`)
Power: 2,277 linked pairs gave an interval 5.4c wide; short tickets built from last season's legs give thousands, but nights are the unit. State what 2, 3 and 4 legs can each see before scoring.
METHODS: M1, M4 (pooling), M6 (correlated outcomes), M10. Work as the leading expert in correlated-event pricing.
Inputs:
- `12_EXPLORATORY/player_choices_183/parlay_gap.py`, `parlay_gap.json`, `RESULT_W183_3.md`; `12_EXPLORATORY/pot_of_gold/`. In git.
- `src/prediction_market_bot/board_draws/pairs.py` (`LINKS`, `matrix`), `price.py`, `store.py`; `scripts/run_parlay_log.py`, `scripts/combo_rfq_demo.py`. Repo read.
- Last season's legs with prices and results: `12_EXPLORATORY/nba_props_tree_182/quotes.json.gz`, `12_EXPLORATORY/market_calibration/rows.parquet`. In git.

Known limits: the 125 tickets kept no leg list, so they cannot be priced again; 112 of them were a fixed demo 45/55. Public tickets are 8 legs or more. A link measured on tickets people bought may only say which pairs people like to buy: the size must come from last season's games, and the tickets only check it. Two teammates' points: 7.1c gap, and our link recovers none of it. Links are not all weak: football's receiver pairs run about ten times too strong (GG-2189), so each kind is fixed by its own size and sign, never by one scale. GG-2174: no official injury reports for January to April 2026, so who was out is thin there. `run_parlay_log.py` says its own fee for tickets is NOT verified for combos: use it, and say so. Nothing is fitted on games from 11-01 on.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M4, M6; RESULT_W183_3.md; the W181 parlay-pairs result; W110's same-game correlation; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). What a fair ticket price is, what a buyer pays over it, and the three ways ours can be wrong: a leg, a link, or the way they are multiplied.
2. The same tickets, both ways (~45 min). Build 2, 3 and 4 leg tickets from last season's NBA props and lines (same game and across games, chosen by a fixed rule, not by result), priced 15 to 60 cents. Each priced three ways: multiplied market legs, market legs with links, our own simulated game. Miss of each on the same tickets.
3. The links (~45 min). Why do they recover so little? Check the sign, the scale (a link between scores is not a link between hits), and the two-teammates case by hand. Refit on last season with held-out games; the public tickets are the check, once.
4. Both sides (~25 min). With the better price: what buying and selling each kind returned after fees against prices tickets really traded at. Longshots apart: that is the pot-of-gold arm, scored, not assumed.
5. Keep the legs (~20 min). From now on every ticket we price or quote saves its legs, each leg's market price, both ticket prices and the result, in `run_parlay_log.py`, behind its existing install. Memory measured.
6. Into the choice (~20 min). The better links behind a new switch `PM_PARLAY_LINKS_V2`, OFF; one night of tickets: buy, sell or pass, before and after.

The bar: on the same held-out tickets, the chosen price misses by less than our simulated-game price and less than plain multiplying, by night, for 2 and 3 legs; and the linked-pair gap on the public tickets falls from 4.2c toward zero. If time runs short: cut 4-leg tickets.

Output: RESULT_W184_5.md, SPEC, the same-ticket table, the links before and after, buy and sell results with longshots apart, the log with its legs, one night.

Handoff (/session-end): miss of the three prices on the same tickets, what was wrong with the links, buy and sell by kind, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---
