# Active queue — the only prompt file to read

> **Wave 183 is out (2026-12-26): six blocks, below. Wave 182 is landed (#954).**
> **Building is frozen (Earl 12-25 17:49 PT).** From 183 we only join what we own: the shared game, the quant, the trees, the fills, in all four sports. Finished = the bot decides differently. DOCTRINE 7; today's count: `02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md`.
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> **What we have already built, on or off, and which sport lacks what: `02_ARCHITECTURE_DESIGN/ASSET_BOARD.md`** (also "The board" on the Visual Dashboard).
> **What Earl asked for and where it stands: `04_EXECUTION/EARLS_LIST.md`** · Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## SW-12 goals (set 12-22; the window finishes at about Wave 190, operator 18:03 PT)

> Operator, 12-22 18:03 PT: "You'll finish your wave around 190 -- giving you large enough of a runway to take advantage of the valuable context that
> you'll inevitably build, while pulling the cord before you face severe rot."

| # | Goal | Done when |
|---|---|---|
| 1 | Find who overpays, and why they would pay us | the pools are mapped and at least 5 ideas got a real test; each names the payer, the dollars and what kills it |
| 2 | Spend evidence on few questions | every live test reaches a date, is answered from history, or is parked; 1-2 pooled questions chosen |
| 3 | One NBA path end to end | one decision is traced through all seven layers, and we know which inputs can change a bet |
| 4 | Execution truth without real money | posting is replayed on real trades with best and worst fill bounds; one-page case to the operator |
| 5 | MLB questions ready before opening day | 2-3 questions pre-tested on 2026 history, sized and drafted |

| Phase | Waves | Exit: what must be true to move on |
|---|---|---|
| **Map** | 172-175 | we know where money is lost and whether posting can reach it; every live test is sorted |
| **Test** | 176-181 | the ideas from the map are judged on held-out history; survivors named, the rest parked |
| **Confirm** | 182-187 | survivors run forward on the box; the NBA path runs in shadow; the 01-05 and 01-19 looks are read if they have landed |
| **Decide** | 188-190 | the real-money page, MLB drafts, audit and handoff |

### 🌲 Whole-project view (SW-12; read BEFORE drafting a wave, rewritten at every close)

> Operator, 12-22 18:29 PT: "you have to ensure you're also keeping it aligned with "distance to optimum", my north star, and the rest of the structural
> components of the project so you're not just putting on blinders and keeping the full project in scope. ... Other waves have done well tactically ...
> They've done very bad with strategic design -- which if done well, will LEAD TO GREAT TACTICAL DECISIONS IN THE WAVE BLOCKS."

**How the money question feeds the whole bot.** Each answer decides what gets built, in what order, everywhere else:
- **where money is lost (172.1)** orders the 91 unbuilt cells by dollars, not by sport;
- **posted prices (172.2)** decides whether the tree gets a new arm and a different execution layer;
- **in-game overshoot (172.3)** decides how much the in-play bands (T4 / T5) are worth, 35 of the 91 unbuilt cells;
- **what can change a bet (172.5)** decides which engine, PAM and Muse inputs get wired next and which wait.

| Part of the project | Now (12-25, after Wave 181) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 90 of 180 cells registered as logging; 10 of them new and not yet seen writing. T3 (17 cells) unreachable until something runs close to game time | the window checks the ten on the server | 180.6 |
| **DEPTH** engines, factors | distance to Kalshi: NBA 3.47 points (not proven part included), NBA props 10.0c, NHL .354 goals, NHL goals 1.7c and points 3.4c, MLB .87 runs. NFL margin misses by 12.73 against the close's 12.41 | quarterback changes; the baseball lineup feed; hitter rates | 180.1 to 180.5 |
| **DEPTH** PAM | no leaf on game lines or scorers; types carried no weight in the reason score (177.2). PAM and matchup filters never reach a props row (GG-2175) | 179.2 takes them to a props row | 177.2 |
| **DEPTH** Muse, qualitative | inactives, lineups and the NBA injury report have readers; hockey injuries have a contract, no reader | 178.5 reads them | 177.1 |
| **EXECUTION** | NBA and NHL map orders stopped 12-23; the NBA props stream never placed an order until its fault was fixed 12-24 (GG-2175; first chance 12-25); exits: hold (177.3); order permit and exit manager built, OFF | the window checks the first props orders and moves the job earlier | 177.3 |
| **PROOF** | game lines at the ask pay in no wide leaf (174.1); no map leaf passes luck (173.7) | no new test block in 175 | 174 |
| **RUNNING** | about 150 components off or not writing (box 12-23) | 178.4: who-plays, the late pass and a nightly score against Kalshi | #909 |
| **Risk and sizing** | Kelly 0; order permit, game limit and paper size built, OFF; the $1 floor on unproven picks is the loss (177.4) | nothing this wave | 177.4 |
| **MLB** | engine closed against 2026 prices; three 2027 questions drafted | 179.5: yardstick, the lean, form | 173.3 |

**The scaffolding itself (last commit per area, 12-23; added after operator 19:08 PT named all of it).** A wave draws on these; it is not only the pillars above.

| Area | Last touched | Why SW-12 needs it |
|---|---|---|
| 00 admin, 02 architecture, 03 decisions, 04 execution, 11 handoff, 12 exploratory | 12-22 | in daily use |
| 05 pre-registered experiments | 12-06 | survivors of the Test phase are registered here before they run forward |
| 01 spec | 12-04 | says what each layer must do; 172.8 checks the code against it |
| 08 model risk and governance | **11-18** | `G6_GATE_CHECKLIST.md` and `MODEL_CARD.md` must be current before the real-money page (188) |
| 10 infrastructure and operations | **10-30** | the box has changed since; runbooks are read when something breaks |
| 06 code, execution, reproducibility | **10-27** | a result we act on must be re-runnable by someone else |
| 07 test, validation, evidence | **10-19** | where a confirmed idea's proof belongs |
| 09 security, privacy, compliance | **10-19** | the repo is public and holds the path to a trading account; must be re-checked before real money |

172.8 reports what is stale in them; the window places the work across the Test and Confirm phases, not at the end.

**How it is used.** A wave is designed from this table down: which rows it moves, which it leaves on purpose, and why. A row untouched for three waves gets a block
or a stated reason. A close reports the rows that moved, with the number.

**Every wave** starts from `EARLS_LIST.md`; at least 3 of 5 blocks serve goals 1, 2 or 4. Contents come from the last wave's results, never drafted ahead. **Every close:** which goal moved
and by what number; two closes with none = the plan changes, unprompted. **Rot check at 180 and 185:** mistakes per wave from the error log against the
first five waves. **When a mistake repeats** (operator 12-22 22:11 PT: "You need to learn
from your mistakes"): the window stays, finds the shared cause of the repeats, and changes how it drafts. Handing off is not a fix.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Status: OPEN gaps **87 on 2026-12-22 (192 on 12-21; 214 peak 12-05) — under 100 reached.** A gap stays OPEN only while it is consequential now (operator 12-21 21:35 / 21:37 PT); closures carry evidence or a retirement reason (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` 6cbdeb6c, GitHub REST and box results, 2026-12-22 ~22:00Z (SW-12). Each row carries the date of the read under it.

| Fact | Value | Read |
|---|---|---|
| Wave 173 | #886 merged 12-23 (173.4 earlier as #879) | GitHub REST 12-23 |
| Wave 172 | #878 merged 12-23; #870-#877 closed; #800 and #824 closed | GitHub REST 12-23 |
| Wave 171 | #869 merged 12-23 02:20Z; #864-#868 closed | GitHub REST 12-23 |
| Wave 170 | #863 merged 21:20Z (before 12-23T00:00Z); #856-#862 closed or merged | GitHub REST 12-22 |
| Highest GG / ADR / EXP | GG-2169 · ADR-0079 · EXP-047 (never pre-assigned here) | gap log at the Wave 172 landing |
| Gap log | **82 OPEN** | live count at the Wave 172 landing |
| Registry | **171 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 91 not built** | registry code 12-22 |
| Box code | HEAD = origin/main; Wave 172 code is live | `deploy_truth_read` 20261223T063718Z |
| Capital | **$0 real.** Kelly 0 on every live band; flat demo stakes only | code 12-22 |
| Open PRs | #686 (parked draft) | GitHub REST 12-23 |

---

## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-12 from Wave 171, 2026-12-22 →**; SW-11 ran Waves 151 → 170. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*The previous sitrep and table are archived verbatim in ACTIVE_QUEUE_ARCHIVE.md ("SW-12 prune, 2026-12-22").*

### 📏 DISTANCE TO OPTIMUM — SW-12 opening read, 2026-12-22 (**repo side fresh; box side still to come after 04Z**)

| Measure | Value | Box or code read it rests on |
|---|---|---|
| B1 | **77 / 171** (was 77 / 129: the board grew 12-16, the running count did not) | code 12-22 |
| B1H | 65 writing | **box 12-09, 13 days old** |
| B2 · B3 · B4 | 22 / 40 · 5 of 5 bands · 6 props families, 1 parlay family | code 12-22 |
| D5b applied | NFL 18 of 27 · NBA 11 of 17 · NHL 8 of 12 · MLB none | seats, 12-17 |
| D6 | 14 / 129 loose | **box 12-04, 18 days old** |
| E1 · E2 · E3 | 6.5% of 6,931 filled · +$0.049 a contract · fills 52.1% vs non-fills 48.4% | **box 12-03, 19 days old** |
| E, history replay | taker net spans 0 on every arm: RIDE +0.0076, FADE +0.0068, MOMENTUM +0.0121 | box 20261222T042642Z |
| P2 | **13 second looks read today: 9 hypotheses closed, 4 unresolved, 0 passed** | box 20261222T215033Z |
| P3 | H-DESK-LATE-1 / MID-1 **01-05**; EXP-045 01-12 | pre-registrations |
| R2 built, not running | **150**: switch 65 (35 of them Muse files with no reader) · no path 50 · approval 18 · memory 10 · look 4 · defect 2 · season 1 | code 12-22 |
| Demo fills by timing | 12-02 to 12-23: 9,242 orders. Placed 2 hours or less before start: 76 of 1,583 filled (4.8%). Placed earlier: 26 of 7,659 (0.3%) | `order_attribution_read` 20261223T071129Z |
| Live tests | 66: 40 on track, 10 cannot reach their sample this season, 14 not started, 1 per leaf, 1 silent (H-INPLAY-NFL-1, known) | `forward_look_ledger_read` 20261223T074246Z, after the GG-2169 fix |
| Serving map, cell by cell | 0 of 153 cells pass multiple-testing control on settled, unsealed rows | `desk_confirm_gate1_read` 20261223T065943Z |
| Box keys that failed 12-23 | `exec_backfill_net_read` hit its time limit; `nba_current_season_refresh` was killed at its 300 MB cap (whether its daily cron run also fails is NOT checked); `exec_backfill_pull_prints` stopped after 500 of 66,338 and is dropped (W173.4 answered most of it from real prints) | results 12-23 07Z |
| Box memory | NOT green: 185 MB at 00Z on 12-23 against 280; 01Z-04Z were 335 / 390 / 453 / 369 | box 20261223T042319Z |
| Disk | 77% (12-22); a dry run could free about 1.2 GB by compressing old files whose readers are verified; not run | `disk_retention_dryrun` 20261223T071040Z |

### The five look dates that had passed

| Look | What happened |
|---|---|
| E03, E04 (NFL cells) | Scored by the box, never read. Read today, above. |
| E07, E08 (NBA engines) | Never missed. The registry carried a superseded date; the frozen pre-registrations say 01-31 and 04-20. Corrected. |
| H-INPLAY-NFL-1 | **Dead recorder.** Blind since ESPN blocked the box on 12-04 (GG-2037). It cannot reach 40 games this season. |

---

## ▶ NOW — WAVE 183 · SW-12 · six blocks, 183.1-183.6: the money path becomes one machine

**What this wave is.** The first wave that only joins (Earl 12-25 17:49 PT; DOCTRINE 1c). 90+ cells stay 90+ specialists. This wave gives them one set of shared layers to read from and write back to. Six blocks, six links of the same chain, one shared format the window wrote first: `src/prediction_market_bot/decision_trees/one_machine.py` (choices, and lessons).

| Block | Link | Today, measured | After |
|---|---|---|---|
| 183.1 | **Down:** every gain in the game reaches every player and line | the new NBA total and its pace (182.7) reach no player; a football back's yards follow his team too little | one nudge at the bottom moves every price that should move, all four sports, and a test says so |
| 183.2 | **Across:** game-line cells ask the game and start from their neighbours | 5.3% of choices change when our price does; a cell learning alone misses by 4.28c, worse than knowing nothing (3.96c); sharing, 3.24c | 33 cells in three sports choose with the game in view and with what the others learned |
| 183.3 | **Across:** props, parlays, hockey team totals get choices, pot of gold among them | 24 live cells (and 4 idle baseball ones) have no choices at all; pot of gold was never scored as one | every one of them scores all five arms |
| 183.4 | **Back up:** every result names what caused it | 7,653 shared-game rows, 0 settled; reports nobody reads | each settled row becomes a lesson the game and the trees read |
| 183.5 | **One line, many structures, one budget** | five order streams with separate caps; about 33 bets a game act like a handful | one view of a game becomes its best few structures, sized together |
| 183.6 | **Back up:** fills and costs change what a choice is worth | 0 of 5 order streams teach a tree | each kind of bet carries its real cost and its chance to fill |

**What it moves:** DEPTH (183.1, 183.2), BREADTH (183.3), PROOF (183.4), EXECUTION (183.5, 183.6). **What it leaves out, on purpose:** the supporting half (alarms, backup, December's items, results off the board), which is 184; baseball, idle, whose trees take the same format before March; in-game bets.
**Pushback:** (1) Better joined is not the same as winning: most cells will still answer "no bet" at the asking price, and that is a choice made with the game in view, not a failure. What we judge is whether the choice listens. (2) The window said on 12-25 that football's players are cut off from their team's scoring. Its own pilot says that was overstated: catches barely follow a team's expected points (b .20, no gain), yards on the ground do (b .35). 183.1 fixes what is real and leaves the rest alone.
**Connector:** all six. The window joins them at landing: runs one real game through all six, shows Earl which decisions changed, then switches the new choices on beside the old ones. Until that switch the count "0 of 91 cells decide on the shared game" does not move, and S-21 and S-22 stay open.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-40.
**Earl's list:** EL-09 (parlays, 183.3, 183.5), EL-10 (pipes feeding each other, all six), EL-12 (profit by kind of bet, 183.2, 183.6), EL-13 (size to the reason, 183.5).
**Audit:** read-only audit agent, 12-26, all six blocks: no reject, 183.1 sent as drafted, 16 corrections to the rest. The one that mattered: 183.2 would have asked each cell's old separate model instead of the shared game, so 33 cells would have passed their test and joined nothing. Also: costs would have been charged twice between 183.2 and 183.6; football alone does not gain from sharing, so the bar is now to beat assuming nothing; 24 live cells, not 28; 183.5's bar was already met by a switch we own; 183.4 would have read a frozen test. **Run by the window:** both pilots, 2,754 football outcomes against final scores, 182.7's 18.312 (exact), the shared format and its tests.
**Already ours:** used: 182.7's total, `follow_game`, `partial_pool`, the reasons, `retro_route`'s arm nets, `slate_exposure`, `order_permit`, `exec_backfill`, `board_ledger_settle`. Not used, on purpose: `leaf_map.json` as proof (173.7: cannot be told from luck; it keeps logging for the frozen tests), compound branches (181.4), the reason score (failed 177.2; the reasons themselves are used as questions).
**If it works / if it fails:** one line in each block.

**Pillars:** DEPTH (183.1, 183.2) · BREADTH (183.3) · PROOF (183.4) · EXECUTION (183.5, 183.6).

**Dependencies:** none. Every block starts now. Where a block would read another's output it reads the shared file if it is there and says "none yet" if not; tests use a made-up file in the shared format. Nobody waits.

**Rules for all six.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow and demo only: no install, no real order, Kelly 0.
**The shared format is fixed.** Nobody edits `one_machine.py`. If it cannot hold what you need, write one line under OPEN FOR THE WINDOW and store it beside your file. An arm's `net` is always bought at the ask and after the taker fee: nobody takes a cost off it again. What a lesson has no field for goes in its `name`: `take_cost:p00-15:h06-24`, `price_error:<price version>`.
**Nothing live moves when you merge.** A file a running job reads changes only behind a new switch, default OFF, with a test that OFF is byte-identical. No test touches the network.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after. "Better but nothing changed" is reported as not finished.
**Last season's lines.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `strike` column or `legs.parse_ticker`, never the digits in the ticker. Hockey's old numbering has not been read: check it before you use last season's hockey lines.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. Nothing is fitted on games from 2026-11-01 on, except 183.4's lessons, which leave the sealed rows out. 183.6 may use whether and when an order filled after 11-01, never `net` or `take_net`. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`: your own rows only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`. Older waves' worktrees may still be on this Mac with their caches: read, never write. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate them in your PR, never hand-merge.

| Block | Owns |
|---|---|
| 183.1 | `src/prediction_market_bot/nba_engine/follow_game.py`, `total_v2.py`, `rest_of_game.py`, `props_v2.py`, `src/prediction_market_bot/nfl_engine/draws_adapter.py`, `src/prediction_market_bot/nfl_engine/player_layer.py`, `src/prediction_market_bot/board_draws/box_sources.py`, `producers.py`, new `12_EXPLORATORY/one_game_183/` |
| 183.2 | `src/prediction_market_bot/decision_trees/shadow_route.py`, new `src/prediction_market_bot/decision_trees/choices/` files ending `_lines.json`, new `12_EXPLORATORY/line_choices_183/` |
| 183.3 | `prop_decision` in `src/prediction_market_bot/board_draws/challenger.py`, `src/prediction_market_bot/board_draws/pairs.py` (183.5 reads it as it is today), `scripts/run_parlay_log.py`, `scripts/run_pot_of_gold.py`, new `choices/` files: a player part and a parlay part per sport, new `12_EXPLORATORY/player_choices_183/` |
| 183.4 | `scripts/board_ledger_settle.py`, `src/prediction_market_bot/decision_trees/evidence/weekly.py`, new `src/prediction_market_bot/decision_trees/lessons/` files `game.jsonl` and `information.jsonl`, new `12_EXPLORATORY/results_back_183/` |
| 183.5 | new `src/prediction_market_bot/decision_trees/structures.py`, `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`, `src/prediction_market_bot/decision_trees/order_permit.py`, `order_permit_io.py`, `row_sizing.py`, new `12_EXPLORATORY/structures_183/` |
| 183.6 | `src/prediction_market_bot/decision_trees/arm_costs/`, `src/prediction_market_bot/quant/fills.py`, `fill_decomposition.py`, new `lessons/execution.jsonl`, new `12_EXPLORATORY/fills_back_183/` |

---

### W183.1 — DOWN: EVERY GAIN IN THE GAME REACHES EVERY PLAYER AND LINE, ALL FOUR SPORTS

```
W183.1 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w183-1-down", cd into it, then: python3 scripts/session_start.py W183.1
SUBJECT: How a gain in the game reaches players and lines
BACKLOG: S-20
BET TEST: none
PURPOSE: DEPTH D4 (NBA, NFL, NHL, MLB). A better game is worth nothing if the prices on top do not hear it. 182.7 built an NBA total that misses by 18.31 points against 18.48, on possessions, and no player, no rest-of-game price and no team total test reads those possessions. A football back's yards follow his team's expected points (b .35) and nobody checked what our game does. Finish it once, for all four sports, with a test that fails if it ever breaks.
EXPERT: the head of simulation at a multi-sport pricing desk; would reject a player scaled by his team's points when his own history says he does not follow them, and a pace counted twice, once in the total and once in the player.
IF IT WORKS: one better fact moves the total, both team totals, the spread, the players and the parlays together. If a stat does not follow its team, it is left alone and the test says so.
DECIDES DIFFERENTLY: NBA player and team-total cells at T1 to T3 price off the new possessions, football rushing cells off the team's expected points; shown on one NBA and one NFL game, every price before and after.
TRAVELS: down to every NBA, NFL and NHL player, team-total and parlay cell · across: the measured follow size is tried first in each sport from its neighbour's, then kept only on its own games · back up: the nudge test names the price that stopped listening
ASSETS: nba_players_follow_game, nba_player_price, nba_rest_of_game, nfl_player_price, nhl_player_price, mlb_game_price
PILOT: follow the team's expected points, football rushing yards 31.544 against 31.676 `12_EXPLORATORY/connection_182/pilot_nfl.py`
CHAIN: load M2 > diagnose M2 > build M2 > calibrate M1 > judge M10
TRUTH: football box scores checked against play-by-play for 2024: 28 of 3804 receiving lines and 3 of 2197 rushing lines differ (laterals)
METHODS: M2 (player layers inside one game), M1 (every single price held or explained), M6 (links), M10. Work as the leading expert in sports simulation.
Inputs:
- `12_EXPLORATORY/connection_182/` (`fit_follow.py`, `nudge.py`, `nudge_other_sports.py`, `pilot_nfl.py`, `README.md`). In git. NBA today: points .45, rebounds .20, assists .50, threes .65.
- `12_EXPLORATORY/nba_total_182/` (`RESULT_W182_7.md`, `pred.csv.gz`, `walk.py`) and `src/prediction_market_bot/nba_engine/total_v2.py`. In git.
- `12_EXPLORATORY/nba_props_tree_182/` (`team_games.csv`, `causes.csv`, `RESULT_W182_1.md`). In git: summed player points are 3 or more away from our team price in 87% of team games.
- `src/prediction_market_bot/nfl_engine/player_layer.py`, `src/prediction_market_bot/nhl_engine/player_layer_v1.py`, `src/prediction_market_bot/nhl_engine/goals.py`. Repo read. nflverse weekly player files 2018 to 2025: 8 files, about 2 minutes.

Known limits: 182.1 showed that forcing players to add up to the team price loses badly: never do that, the follow is partial and per stat. 182.7 was never run on the server and its possessions are not better than the pilot's; what is better is the level and the pace-and-efficiency base. `follow_game` was fitted on today's total: if players now read possessions, refit once on 2022-24 and read on 2024-26, do not stack both. Football: catches show no gain (b .20) and receiving yards -1.3 [-4.7, +2.2]: leave them. Football code that keeps only "REG" games misses the playoffs (GG-2184): check what you touch. Hockey pairs across periods carry a known sign error (GG-2155), not this block's. The files `box_sources.py` and `producers.py` run nightly: every change behind a switch.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W182_7.md; `connection_182/README.md`; GG-2192, GG-2193.

1. Expert sheet and SPEC (~15 min). For each sport and stat: how much a player really follows his team's expected scoring (or pace), and how much our game makes him. Two columns, one table. Hockey and baseball pass the first check already: confirm with real games, not only a nudge.
2. NBA (~50 min). Players and the rest-of-game price read 182.7's possessions. One declared version, fitted on 2022-24, read on 2024-26: squared error by stat against today's `follow_game`, and in the fastest and slowest fifth of games.
3. Football (~30 min). Rushing yards, passing yards and touchdowns at their measured size; touchdowns move 1.2 today, check that too. Receivers unchanged unless the data says so on 2023-25.
4. The test that stays (~25 min). A new `tests/test_the_game_reaches_every_price.py`: push one team's scoring in each of the four sports, list every family that must move and by about how much; a family that stands still, or moves the wrong way, fails. Families that should not move are named with the reason.
5. Same minutes (~15 min). The NBA player price and the game must use the same expected minutes for the same player. Count the players where they differ on ten games; fix the wiring if it is ours.
6. One real game each (~15 min): NBA and NFL, every family's price before and after with the switch.

The bar: the test passes for all four sports, no stat's error is worse on the reading seasons, and at least one player family per sport is shown moving with a better game. If time runs short: cut step 5.

Output: RESULT_W183_1.md, SPEC, the two-column table, the test, the switch (OFF), one game per sport before and after.

Handoff (/session-end): the table, which cells price differently, `travelled:`, the switch name, peak memory, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W183.2 — ACROSS: GAME-LINE CELLS ASK THE GAME AND START FROM THEIR NEIGHBOURS

```
W183.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w183-2-lines", cd into it, then: python3 scripts/session_start.py W183.2
SUBJECT: The choices of every game-line cell
BACKLOG: S-21
BET TEST: routing - the tree scores every arm; a bet that rests on our price alone is only one of the five
PURPOSE: DEPTH D6 (NBA, NFL, NHL). 345 of 365 choices look only at the market, and each cell learned alone from too few games, so W169.4 could add our price and change nothing. The window's pilot on 36,765 rows says why: a cell's own estimate misses by 4.28c, worse than assuming nothing (3.96c); starting from its neighbours, 3.24c, better in 40 of 40 random halves (all sports together; football alone, sharing 2.89 does not beat assuming nothing, 2.66). Give every game-line cell choices that ask about the game, learned together, still its own.
EXPERT: a quant who builds hierarchical models for many thin markets; would reject one rule for all cells dressed up as sharing, a leaf chosen for its best-looking arm, and any arm left out of the table.
IF IT WORKS: 33 cells choose with our price, its certainty, the other lines and the reason in view, beside the old map from the next slate. If sharing does not hold for a sport, its cells start from no bet and the file says so.
DECIDES DIFFERENTLY: moneyline, spread, total and team total in the NBA and NFL, and moneyline, puck line and total in the NHL, T1 to T3; shown on one game a sport, old choice and new choice for every line.
TRAVELS: down from the shared game into 33 cells · across lines, bands, markets and sports through the shared estimate, each cell keeping what its own games earn · back up: the file names the cells with too few games so 183.4's lessons fill them first
ASSETS: nba_game_price, nba_morning_price, nfl_game_rating, nhl_game_price
PILOT: sharing what cells learn 3.24 against 4.28 `12_EXPLORATORY/connection_182/pilot_share.py`
CHAIN: load M4 > diagnose M1 > build M4 > calibrate M1 > judge M10
TRUTH: NFL line results checked against final scores: 0 of 2754 differ once last season's numbering is read right (74 before, GG-2199)
METHODS: M4 (many cells at once), M1 (our price's certainty), M5 (scoring arms not taken), M10. Work as the leading expert in hierarchical models for markets.
Inputs:
- `12_EXPLORATORY/one_tree/pooled.csv.gz` (36,765 rows, 2,725 games; NBA, NFL, MLB) and `12_EXPLORATORY/one_tree/run.py`. In git.
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`, `12_EXPLORATORY/tree_refit_nfl/nfl_rows.csv.gz` (both carry `strike`, bid, ask, move, result). In git. Hockey: `12_EXPLORATORY/tree_refit_nhl/pull.py` and its caches in Wave 173's worktree if still there; else 764 games from Kalshi's public history, about 25 minutes at 5 calls a second, in the background.
- Our price for past games: NBA total `12_EXPLORATORY/nba_total_182/pred.csv.gz`; NBA margin `eng_margin` in `12_EXPLORATORY/nba_props_tree_182/team_games.csv` (1,172 games, no playoffs; confirm it was priced without the game); NFL `12_EXPLORATORY/nfl_rating_180/judge_games.csv`; NHL base rates `12_EXPLORATORY/nhl_who_plays/yardstick.csv.gz` plus the shifts in `12_EXPLORATORY/nhl_price_179/joined_shift.npz`. In git.
- `src/prediction_market_bot/quant/retro_route.py` (`arm_nets`, `extra_nets` for pot of gold), `src/prediction_market_bot/quant/variance.py` (`partial_pool`), `src/prediction_market_bot/quant/coherence.py`, `src/prediction_market_bot/decision_trees/reasons.py`. Repo read.

Known limits: `one_tree` (W174.1) already showed that price and time alone pay nothing at the ask on any wide leaf: do not redo it, the new part is the game and the sharing. `partial_pool` assumes cells are alike and their errors independent; cells share games, so cluster by game and learn a level per sport and market, not one for all. The spread cells' fade arm is H-POOLED-1's: last season only, never this season's rows. An arm that does not apply at a price (pot of gold outside its price range) is null, not zero.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M5; RESULT_W174_1.md; RESULT_W169_4.md; `one_machine.py` top to bottom; GG-2199.

1. Expert sheet and SPEC (~20 min). The questions, from `one_machine.QUESTIONS`: price, spread, move, hours, our gap to the market, how sure we are, whether the other lines on the game agree, why (injury, pace, quarterback, goalie). The levels that share: line, band, market, sport.
2. The table (~50 min). One row per market and time for last season: answers to the questions, net of every one of the five arms after fees, game id. Our price only as it stood without that game.
3. Learn together (~50 min). Each cell's leaves with every arm's net, starting from the level above and moving with its own games. Declared before scoring: how leaves are cut (few and wide), how much a cell may move.
4. Judge once (~25 min). Hold out whole games. Miss of the estimates: alone, sharing, zero, by sport. Then what the chosen arm returned after costs against the old map and against no bet, by arm: reported, not the verdict.
5. Write the files (~15 min). New `choices/nba_lines.json`, `nfl_lines.json`, `nhl_lines.json`; `check_choices` clean. A cell too thin says so and still carries the shared estimate.
6. Wire it (~25 min), new switch `PM_ONE_MACHINE`, OFF. `shadow_route.py` answers the questions from the live row, except our price and its certainty: those come from the shared game (`src/prediction_market_bot/board_draws/store.py` `load`, `price.py` `price_leg`), NEVER from the row's own `p_yes`, which is each cell's old separate model. No saved game means the question is unanswered. In its own try, so a bad choices file cannot break the old router's answer. It logs the new choice beside the old one. Then the nudge: move the shared game's price three points on 200 real rows and count the choices that change, by sport and market.

The bar: all 33 cells carry choices with all five arms listed (the 6 football moneyline and team-total cells have no past rows and are marked borrowed); sharing beats both learning alone and assuming nothing on held-out games in each sport kept, and a sport where it does not starts from no bet; and choices that answer to our price rise from 5.3% to at least 15%. If time runs short: cut hockey to the moneyline and total.

Output: RESULT_W183_2.md, SPEC, three choices files, the wiring with tests, the nudge count, one game a sport old and new.

Handoff (/session-end): cells covered, miss alone and sharing by sport, share of choices that listen, arm counts old and new, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W183.3 — ACROSS: PROPS, PARLAYS AND HOCKEY TEAM TOTALS GET THEIR CHOICES, POT OF GOLD INCLUDED

```
W183.3 - BREADTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w183-3-players", cd into it, then: python3 scripts/session_start.py W183.3
SUBJECT: The choices of every prop, parlay and team-total cell without a tree
BACKLOG: S-25
BET TEST: routing - these cells get choices with all five arms scored; none is a verdict on our price
PURPOSE: BREADTH B4 (NBA, NFL, NHL). 24 logging cells have no choices, so they are fixed at no bet or run on their own model: 13 NBA props, 9 football player cells, the NBA parlay, the hockey team total (4 more are baseball hits, idle until March). 182.1's props tree armed nothing with or without our price: what is new here is sharing across cells and pot of gold. That is where pot of gold lives, and it was never scored as an option when the trees were set. On 125 settled parlay quotes our price said 26% and 37% hit, and 112 of the 125 were the demo's fixed 45/55 price: the price is off and the quote was not a market. Give these cells real choices and fix the price under the parlays.
EXPERT: the head of props and parlays at a retail sportsbook; would reject a longshot rule read off last week's winners, a parlay priced by multiplying its legs, and a cell that skips an arm because it looks unlikely.
IF IT WORKS: every prop and parlay row carries a choice made on the shared game, with pot of gold weighed beside the others. If a cell has too few games, it starts from its neighbours and says how many it needs.
DECIDES DIFFERENTLY: 24 cells with no choices today: NBA points, rebounds, assists, threes and PRA, the football player cells, the NBA parlay and the NHL team total; shown on one slate, every row's choice before and after.
TRAVELS: down from the shared game to 24 cells and the 12 priced parlay pairs · across: a stat, a price range or a sport with few games starts from its neighbours · back up: parlay misses name the leg or the link that was wrong
ASSETS: nba_player_price, nba_star_out_shares, nfl_player_price, nhl_player_price, parlay_pairs, facts_on_rows
TRUTH: none - prop quotes carry Kalshi's settlement and no second source was read by the window: step 1 checks 200 of them against box scores before anything is fitted
METHODS: M6 (parlays and the pot of gold), M4 (thin cells), M7 (what retail overpays for), M5, M10. Work as the leading expert in props and parlays.
Inputs:
- `12_EXPLORATORY/nba_props_tree_182/` (`quotes.json.gz`: 13,665 judged quotes, 1,021 games; `price.py`, `RESULT_W182_1.md`). In git.
- `12_EXPLORATORY/parlay_182/RESULT_W182_5.md`, `scripts/run_parlay_log.py`, `src/prediction_market_bot/board_draws/pairs.py`. In git: pairs that beat multiplying, NFL 8, NBA 4, NHL 4.
- `12_EXPLORATORY/pot_of_gold/` (`w171_2_quotes.jsonl.gz`, `w171_2_legs.jsonl.gz`, `w169_1_public_combos.jsonl.gz`, `ROUTER_TREE.md`, `POT_OF_GOLD_DEFINITION.md`). In git.
- `04_EXECUTION/BOX_TASKS/results/20261223T071354Z_combo_rfq_settle_read.md`: the 125 tickets, legs counted, our price, result. In git. No leg list, so legs against links is answered on W171.2's tickets.
- `src/prediction_market_bot/decision_trees/longshot_cells_w122.toml`, `src/prediction_market_bot/quant/longshot_bias.py`, `src/prediction_market_bot/quant/retro_route.py` (`extra_nets`), `src/prediction_market_bot/quant/variance.py` (`partial_pool`). Repo read.
- Which 24 cells: `02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md` against the market types in `leaf_map.json`. Repo read.

Known limits: football props have no season of quotes with results: their cells start from the NBA's estimates by price range and are marked borrowed. The longshot table has 485 price cells, 202 failed and none passed, each learned alone: that is the problem 183.2's pilot measured, so pool before you judge. The 125 parlay quotes are 23 nights and mostly a fixed demo price: use them for our price's error, never for what a buyer pays. H-COMBO tests are drafts, not frozen; EXP-047's rows are frozen and stay as they are. `w166_2_nfl_a` overshoots receiver links (GG-2189) and no pricer reads it: keep it that way. Injury reports for January to April 2026 are thin (GG-2174): "star out" is unknown there, not no. `run_parlay_log.py`'s fee rate is marked NOT verified: check it against `money.py`.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M6; RESULT_W182_1.md; RESULT_W182_5.md; `ROUTER_TREE.md`; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). List the 24 cells. For each: how many games with a price and a result, and which neighbour it starts from. Check 200 quotes against box scores.
2. Why the parlay price is low (~30 min). 26% said, 37% hit: by leg count and by kind, is it the legs (each leg's own price) or the links (how they move together)? Fix the one it is in our combo price path; re-read on the public tickets of W171.2.
3. NBA player choices (~50 min). Points, rebounds, assists, threes, PRA: all five arms after fees on last season's quotes, by price range, spread, our gap, why (star out, minutes moving). Pooled across stats and ranges. Hold out whole games.
4. Pot of gold as an arm (~25 min). Longshots of 15c and under in props, game lines and parlays, pooled by family, both sides: buying them and selling them.
5. Football props, hockey team totals and parlays (~30 min). Same format, borrowed where thin, with the number of games each needs before it stands alone.
6. Wire it (~25 min). `prop_decision` and the parlay log read their parts of `choices/`, new switch `PM_ONE_MACHINE_PLAYERS`, OFF. Only player, parlay and hockey team-total rows change: a game-line row stays byte-identical with the switch on. Count the rows on one replayed slate whose choice changed.

The bar: all 24 cells have choices with all five arms listed, borrowed ones marked; the parlay price's gap is explained and smaller on tickets it was not fitted on; and one slate shows the choices. If time runs short: hockey team totals borrow, do not fit.

Output: RESULT_W183_3.md, SPEC, new `tests/test_every_cell_has_choices.py`, choices files per sport, the parlay fix with before and after, the wiring with tests, one slate.

Handoff (/session-end): cells covered and borrowed, arm counts with pot of gold named, parlay gap before and after, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W183.4 — BACK UP: EVERY RESULT NAMES WHAT CAUSED IT

```
W183.4 - PROOF - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w183-4-results", cd into it, then: python3 scripts/session_start.py W183.4
SUBJECT: What settled results teach the shared layers
BACKLOG: S-24
BET TEST: none
PURPOSE: PROOF P1 (NBA, NFL, NHL). The shared game has logged 7,653 rows beside the cells since mid-December and not one has a result (5,590 may be settled; 2,063 are H-POOLED-1's), because the job that settles them is run by hand and nobody runs it. The weekly look runs and nothing reads its answer. Settle every row that may be settled, say for each miss which link caused it (what we knew, the game, the choice, the fill), and write that where the game and the trees read it.
Power: at most about 76 games so far, which detects 14.3c a contract at even prices, expected 3.0c. UNDERPOWERED ON PURPOSE: this block builds the return path and its first lessons; each lesson carries its own error and nothing is switched on one night's word.
EXPERT: the head of post-trade analysis at a systematic fund; would reject a result blamed on luck or skill without splitting it by link, and a lesson with no error bar.
IF IT WORKS: each morning the last slate's results are lessons in the shared file, and a cell with none of its own starts from the nearest one. If a link cannot be told apart from another, they are written as one and named so.
DECIDES DIFFERENTLY: every cell that reads the shared game, through lessons on our price's error by sport, market and band; shown on last week's slate: which cells' estimates move, and by how much.
TRAVELS: down to every cell on the shared game · across: a lesson written for a sport or market reaches cells that have none · back up: this is that link: wrong minutes goes to the game, late news to information
ASSETS: order_permit, facts_on_rows, nba_late_reprice
TRUTH: Kalshi's settlement checked against final scores on the same games: step 2 counts N of M that differ before any lesson is written; last season's check found 74 of 2754 differ, all one numbering rule (GG-2199)
METHODS: M1 (error by link), M10 (validity), M12 (a job that proves it ran), M9 (1 GB server). Work as the leading expert in post-trade attribution.
Inputs:
- `scripts/board_ledger_settle.py`, box keys `board_ledger_settle_run` and `board_ledger_settle_read` (both exist and may be run by request; counts come back in `04_EXECUTION/BOX_TASKS/results/`). Repo read.
- `12_EXPLORATORY/board_forward/forward_score.py`, box key `board_forward_score_read`. Repo read.
- `src/prediction_market_bot/decision_trees/evidence/` (`weekly.py`, `pipeline.py`, `profit_bands.py`), `src/prediction_market_bot/board_draws/challenger.py` (`SETTLEMENT_FIELDS`, `build_row`). Repo read.
- `scripts/engine_vs_kalshi_nightly.py` and `scripts/board_draws_stamps_read.py` (which switches built each price). Repo read.

Known limits: the rows live on the server, 961 MB of memory: 250 MB a job, one request a push, outside 16Z-04Z, not during 07:05Z or 14:30Z. Copying them to the Mac is not possible through the bridge: summaries only. Spread and puck line rows from 12-14 are H-POOLED-1's and stay sealed; the settle script already refuses them. Prices changed on 12-24, 12-25 and 12-26 as switches went on: a lesson says which price version it is about, never pools across them. A nightly run is an install: prepare it, do not run it. The weekly look's saved state is not repeatable run to run (GG-2029): sort before summing. In `challenger.py`, `outcome` stays absent on a row until its market is settled, never inferred.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M10, M12; `one_machine.py` top to bottom; `board_ledger_settle.py` docstring; H-ANCHOR-CMP-1 in HYPOTHESIS_DOCTRINE.md.

1. Expert sheet and SPEC (~15 min). The links a miss can come from, the field in the row that shows each, and what cannot be separated.
2. Settle (~30 min, mostly waiting on the server while you do step 3). Run the existing key until the counts stop moving. Check 50 results against final scores.
3. The splitter (~45 min). For each settled row: the information we had against what happened (who played, who started), the game's miss, the price's miss given the game, the choice given the price. Pure function, tests on made-up rows. The choice link is never scored for the old map's arm (`dual`, serving route): those are LEAF-MAP-FWD's rows from 11-12. Until new choices are logged, that link says "not read".
4. Lessons (~30 min), new files. Error of our price by sport, market, band and price version, shrunk toward the level above, in `lessons/game.jsonl` and `information.jsonl`; `check_lesson` clean. State how many games each rests on.
5. The weekly look gets a reader (~15 min). `evidence/weekly.py` writes its answer as lessons too, and says in one line what changed since last week: row counts and evidence state only, no net for the old map or router-v2.
6. Every morning (~20 min). A box task that settles, splits and writes, with its memory measured, an alarm when it wrote nothing, and a new `results_back_install` prepared and NOT run.

The bar: every row that may be settled is settled, the count of rows left is explained, and at least ten lessons with errors stand in the shared file and are read by a test cell. If time runs short: cut step 5.

Output: RESULT_W183_4.md, SPEC, new `tests/test_results_go_back.py`, the splitter with tests, the two lessons files, the box task and its installer, last week's slate by link.

Handoff (/session-end): rows settled, sealed and left, the largest link by sport, the lessons, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W183.5 — ONE LINE, MANY STRUCTURES, ONE BUDGET

```
W183.5 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w183-5-structures", cd into it, then: python3 scripts/session_start.py W183.5
SUBJECT: Which structures a view of a game becomes, and what they may cost together
BACKLOG: S-26
BET TEST: none
PURPOSE: EXECUTION E2 (NBA, NFL, NHL). One line routes into many cells and many betting structures (D-40). Today each cell bets alone: about 33 bets on one game that win and lose together, sized as if they did not, from five order streams with a cap each. A 1-in-100 night is 1.68 times worse than sizing assumes and 462 bets act like 81 (W173.5). Take one view of a game, lay out every structure that expresses it, and pick the best few under one budget.
EXPERT: a derivatives structurer who moved to sports; would reject forty copies of one opinion called diversification, a parlay priced as if its legs were strangers, and a cap that rewards whichever job ran first.
IF IT WORKS: a view of Minnesota v Oklahoma City becomes the side, another line, a prop, a parlay or nothing, the best few together, with one budget a game. If the links between legs are not good enough for a structure, it is listed and refused with the reason.
DECIDES DIFFERENTLY: every cell of a game at once: which of its bets stand, which are the same bet twice, and what each may cost; shown on one real game per sport, today's bets against the chosen structures.
TRAVELS: down from the game's one set of simulated results to every structure on it · across: the same code for all three sports and for props, lines and parlays · back up: the refused structures name the link that is missing
ASSETS: order_permit, paper_stake, parlay_pairs, hold_rule, near_start_look
TRUTH: none - no result is read here; the overlap is checked against W173.5's measured nights
METHODS: M8 (sizing and risk, research only), M6 (joint results), M3 (what can be bought at size), M10. Work as the leading expert in structured products and portfolio risk.
Inputs:
- `src/prediction_market_bot/c4_risk_engine/slate_exposure.py` (`win_matrix`, `game_worst_usd`, `report`), `src/prediction_market_bot/c4_risk_engine/paper_stake.py`, `src/prediction_market_bot/decision_trees/order_permit.py`, `order_permit_tests.toml`, `src/prediction_market_bot/decision_trees/row_sizing.py`. Repo read.
- `12_EXPLORATORY/slate_risk/` (nights and ladders), `12_EXPLORATORY/order_permit/SPEC.md`, `12_EXPLORATORY/paper_stake/`, `12_EXPLORATORY/conviction_board/`. In git.
- `src/prediction_market_bot/board_draws/` (`contract.py`, `price.py`, `pairs.py`, `store.py`): one game's simulated results price any line and any pair. Repo read.
- `12_EXPLORATORY/market_calibration/rows.parquet`: prices for game lines and props, NBA, NFL, NHL; the 46 nights are rebuilt from it. In git. Never load its `y` column.
- `src/prediction_market_bot/quant/tails.py`, `src/prediction_market_bot/quant/bayes_skill.py`: owned, read by nothing. Repo read.

Known limits: some links are unmeasured (three NBA legs, player legs on the hockey end game): refuse, do not guess. The football correction `w166_2_nfl_a` overshoots receiver links (GG-2189): use `pairs.py`, not it. Injury reports for January to April 2026 are thin (GG-2174). `slate_exposure` treats a leg it does not know as fully linked against us, which is safe and coarse. No limit is raised: hard limits need Earl and an ADR, ADR-0081 is only proposed. Five order streams keep their own caps until the window joins them: this block logs what one budget would have allowed. Our price is not good enough to size on alone: stakes stay flat, Kelly 0, and the budget only cuts.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M6, M8; RESULT_W173_5.md; `12_EXPLORATORY/order_permit/SPEC.md`; `one_machine.py` top to bottom; D-40 in OPERATOR_DIRECTIVES.md.

1. Expert sheet and SPEC (~15 min). What a view is (from the game's simulated results: a side, a number, a player, a script), and the structures that express it: main line, another line, team total, prop, two or three legs, a pair that offsets, nothing.
2. The structure list (~45 min). `structures.py`: from one game's simulated results and its open prices, every structure with its price, our chance, the cost to enter, and how it wins and loses with the others.
3. Pick the few (~35 min). The set that keeps most of the view for the least shared risk; the same opinion twice counts once. Use `tails.py` for the bad night. Declared rule, no fitting on results.
4. One budget (~30 min), new log-only switch `PM_ONE_BUDGET`, OFF. `order_permit` answers for a whole game across all five streams: props, lines, parlays and resting bids together.
5. Read the choices (~10 min). Structures start from the picks in `choices/` when the files exist, and from the old map when they do not.
6. Three real games (~20 min): one per sport from `12_EXPLORATORY/market_calibration/rows.parquet`, joint results from `slate_exposure.win_matrix`: today's bets, the structures, the chosen few, the worst night of each.

The bar: on W173.5's 46 nights (NBA and NHL game lines only) the chosen set's 1-in-100 loss per unit staked beats both the same stake spread evenly and the existing `PM_SAME_GAME_DRAWS` cut (72 units on 235 staked; fewer bets alone does not count), and three real games show many structures considered and few chosen, with a reason for each refusal. If time runs short: cut resting bids from step 4.

Output: RESULT_W183_5.md, SPEC, new `tests/test_one_line_many_structures.py`, `structures.py` with tests, the one-budget log, the 46 nights before and after, three games.

Handoff (/session-end): structures per view, bets a game before and after, worst night before and after, refusals by reason, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W183.6 — BACK UP: FILLS AND COSTS CHANGE WHAT A CHOICE IS WORTH

```
W183.6 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w183-6-fills", cd into it, then: python3 scripts/session_start.py W183.6
SUBJECT: What a bet costs and whether it fills, by kind of bet
BACKLOG: S-22
BET TEST: none
PURPOSE: EXECUTION E1 (NBA, NFL, NHL). Five order streams run or have run and none has ever changed what a tree thinks a bet is worth. The one cost table is a frozen backfill, switched off. A choice that looks good at the mid and costs 4c to enter, or never fills, is not a good choice. Put the real cost and the chance to fill beside every arm, by sport, market, price and hours to start, from what we already measured.
EXPERT: the head of execution at an electronic trading firm; would reject a cost taken from the mid, a fill rate from a demo market sold as real, and one number for props and game lines.
IF IT WORKS: every arm's worth is after its own cost and fill chance, and a kind of bet that fills badly loses its place by itself. If the data cannot tell two kinds apart, they share one number and the file says so.
DECIDES DIFFERENTLY: every cell with choices, through the cost of each arm: taking the ask, resting a bid, a wide prop, a parlay quote; shown on one slate: the picks that change once cost and fill are in.
TRAVELS: down to every arm in every cell · across: thin markets start from the nearest price range, market and sport · back up: this is that link: a bet that never fills goes back to the choice, not to the price
ASSETS: hold_rule, paper_stake, near_start_look
TRUTH: none - fills come from the exchange's own order log; step 1 checks our join against its counts
METHODS: M3 (execution), M5 (what orders we did not send would have done), M9, M10. Work as the leading expert in market microstructure.
Inputs:
- `src/prediction_market_bot/quant/fills.py`, `src/prediction_market_bot/quant/fill_decomposition.py`, `src/prediction_market_bot/quant/costs.py`, `src/prediction_market_bot/quant/money.py`, `src/prediction_market_bot/decision_trees/arm_costs/arm_cost_table.json`, `src/prediction_market_bot/decision_trees/placement_branch.py`. Repo read.
- `12_EXPLORATORY/exec_backfill/` (`RESULT_W164_5.md`, `RESULT_W166_3.md`), `12_EXPLORATORY/entry_policy/RESULT_W173_4.md`, `12_EXPLORATORY/posted_price/score.py`, `12_EXPLORATORY/demo_liquidity_why/`, `12_EXPLORATORY/fees_exact/RESULT_W172_6.md`. In git.
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`, `12_EXPLORATORY/tree_refit_nfl/nfl_rows.csv.gz`, `12_EXPLORATORY/nba_props_tree_182/quotes.json.gz`: bid and ask by market, price and hours for last season. In git.
- Box keys `fill_cause_read`, `placement_fill_read`, `props_arm_orders_counts_read`, `pot_of_gold_rfq_answers_read` (counts only). Repo read.

Known limits: H-EXEC-4 is parked but its fill outcomes are still sealed: read whether, when and at what price an order filled, never whether it won. The demo market is not the real one: 112 of 125 parlay quotes were a fixed 45/55, so demo fill rates are written as demo and never mixed with the real trades. Waves 106, 164, 172, 173 and 174 each measured a piece: start by putting them in one table, not by measuring again. Fees come from `money.py` `fee_rate`; `kalshi_fees_w92.json` is dated and `costs.py`'s k007 overstates: neither is a source.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M5; RESULT_W164_5.md; RESULT_W172_6.md; RESULT_W173_4.md; RESULT_W174_1.md; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~15 min). Every cost and fill number we own, by wave, on one page: what it measured, on which market, real or demo, and where two disagree.
2. What it costs to take (~35 min). Half the spread plus the fee, by sport, market, price range and hours, from last season's quotes, with thin ranges starting from their neighbours.
3. What it costs to wait (~40 min). Chance a resting bid fills, and what the market does after it fills, from this season's real trades already scored in `12_EXPLORATORY/posted_price/posts.parquet` (6,938 posts) and `12_EXPLORATORY/entry_policy/intents_scored.csv` (best and worst place in line; spreads only in the second); demo beside it, labelled. Start from W172.2: posting beat taking by about 2c, and last in line gets picked off.
4. Lessons (~20 min), a new file. `lessons/execution.jsonl`: `take_cost`, `rest_fill`, `rest_cost`, by sport, market and band; `check_lesson` clean.
5. Into the choice (~25 min). A pure function that takes an arm's `net` (already at the ask, after fee), adds back the taking cost to reach the mid, then gives its net for resting after `rest_cost` and `rest_fill`. Test it on a made-up choices file; run it on the old map's arms and count the picks that change.
6. Every night (~15 min). The nightly update from the order logs as a box task, memory measured, a new `fills_back_install` prepared and NOT run.

The bar: every sport, market and band with choices has a taking cost and a resting cost with errors (a kind of bet with no quotes borrows and is marked), one slate shows the picks that change, and the one-page table settles which older number stands. If time runs short: cut step 6.

Output: RESULT_W183_6.md, SPEC, the one-page cost table, `lessons/execution.jsonl`, the function with tests, the box task.

Handoff (/session-end): cost and fill by kind of bet, picks changed, older numbers replaced, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

## ✅ Wave 182, closed 2026-12-26 (landed as #954; nothing new is switched on by the merge)

| Block | Came back | Re-run by the window |
|---|---|---|
| 182.1 NBA props | A season of real quotes (13,665). **Kalshi is still ahead of our price; 80% of the miss is how much a player does per minute, not how long he plays.** Threes and star-out are the two small gains | file read only |
| 182.2 NBA terms | Did not help: margin and total both slightly worse. It named the month and team where we miss | file read only |
| 182.3 NFL | Links between players right on 8 of 8. Football can price the board from our own number beside the market's | file read only |
| 182.4 NHL | The last five minutes by score makes goal spreads better. Star assists not clearly | file read only |
| 182.5 Parlays | Pairs beat multiplying in all three sports (NFL 8, NBA 4, NHL 4). Nightly log built, not installed | file read only |
| 182.6 Server room | A low-memory way to run the board, built and off. Not measured on the server | file read only |
| 182.7 NBA total | **Our first total to pass: misses by 18.31 points against 18.48 on 3,642 games.** Finished on the Mac at 21:51 PT; the terminal closed before it pushed, the window pushed it (#953) | yes, exact (18.312 v 18.479) |

**What it means:** the parts got better and none of them reaches a decision. That is Wave 183.

## ✅ Wave 181, closed 2026-12-25 (landed as #946; nothing new is switched on by the merge)

| Block | Came back | Re-run by the window |
|---|---|---|
| 181.1 NBA, second half | **A morning price that needs no injury report, clearly better than what runs** (13.58 v 13.90 points on 3,642 games). 543 of 546 prop quotes priced, 403 before. From February: better with player worth in, on a plain 95% only. Late-season minutes add nothing | saved results read, not re-run |
| 181.2 NFL quarterbacks | **Starter named wrong 6.8% of the time, 12.2% today.** The margin barely moved (12.73 to 12.68): most of the gap is not the name. Passing yards not clear | yes, exact |
| 181.3 NHL | Rookies were priced too high, fixed. **Points still 3.4c from Kalshi.** Stars are short on assists. Two legs can be priced for the pairs that passed | file read only |
| 181.4 Compound splits | **No branches from this.** NBA could not be judged, NFL's pass does not hold up. Facts stay in the price one at a time | file read only |
| 181.5 Last hours | Second and third look built and replayed for NBA (football and hockey not replayed). Waits on an install | file read only |
| 181.6 Parlays | 12 of the 20 most bought pairs priced. Three and four legs unproven. Buyers pay about our price, then the fee. **Our simulated games link receivers wrongly** (GG-2189) | file read only |
| 181.7 News | Four broken links: old goalie folder, lineups reach one path, football inactives late, copy job 2 to 6 times a day | file read only |
| 181.8 Baseball | 7.41 of 9 starters named against 6.82. Morning price works. New hit rates missed their bar | lineups yes, exact |

**What it means:** two clear gains (the NBA morning price, baseball's expected lineup), one honest no (compound splits), and the plumbing between news and price is now known link by link. No bet passed anything.

## ✅ Wave 180, closed 2026-12-25 (landed as #937; everything OFF or logging only)

| Block | Came back | Re-run by the window |
|---|---|---|
| 180.1 NBA, game and players | **Player price passes on 3 of 4 stats** (points, rebounds, assists; threes do not): 12.4c to 10.0c from Kalshi on 1,464 quotes. **Team side: 3.78 to 3.47 points from Kalshi, not proven** (-0.54 [-1.13, +0.04]); weight 0 | team side yes, exact; the season left out of the fit also points the right way (-1.22). Players: file read only |
| 180.2 Our football number | **Misses margins by 12.73**; today's rating 13.07, the closing line 12.41. Passes on margin, not on totals. Same quarterbacks: 12.07 against 11.96. **After a quarterback change: 14.84 against 13.90. That is the gap** | yes, exact |
| 180.3 Football simulation | 3-point wins 9.5% to 14.0% (life 14.8%) by a fitted correction; the play rules did not get there. Catches better, carries 0.4% worse. Totals under 40 still need 179.4's patch | real rates yes; the rest file read only |
| 180.4 Baseball | Hitters 3 points too high to 1; **misses its bar**, and a plain level shift does as well. Home field in. Ballparks: totals .96 to .87 runs from Kalshi. Priced a slate end to end. **No feed of lineups and starters before the game, so it cannot log a forward row yet** | file read only |
| 180.5 Hockey players | **All four measures better.** Goals 3.6c to 1.7c from Kalshi and level on results; points 5.1c to 3.4c, still behind. Cause: every skater shrunk to one league average | no: no rows saved |
| 180.6 The whole board | One decision path for football, NBA and hockey, lines and props. 10 cells turned on (the block allowed up to 17). Facts are empty on the server until `PM_BOARD_FACTS` is on. Nothing has run on the server yet | no |

**What it means:** four of the five models got closer to life. Three things now stand between them and a bet: the better prices are switched off, nothing on the board carries its facts, and no leaf has been earned on the new prices. **Window's error:** block 180.3 said our draws do not link a quarterback to his receivers (.03); they do, too strongly (.41 to .50 against .36). The .03 was the parlay layer.

## ✅ Wave 179, closed 2026-12-25 (landed as #930; everything OFF)

| Block | Came back | Re-run by the window |
|---|---|---|
| 179.1 NBA game price | **4.60 to 3.78 points from Kalshi.** Form + stakes + back-to-back pass (-4.04 [-5.74, -2.39]); totals pass (-15.5); server and test numbers now agree | yes, exact |
| 179.2 NBA players | Label leak closed (0 to 68 matchup filters a row). Tonight's minutes and opponent earned on props; player type and crew did not. Order job moved to :42 (561 of 778 games were missed at :47) | no: the box score store run was not repeated |
| 179.3 Hockey | **0.388 to 0.354 goals.** Form + absences pass 4 of 4 seasons. The price faded because the league got even. Winners now score level with Kalshi (.6796 v .6819, not beyond chance) | yes, on regulation goals: -.067 [-.106, -.030] |
| 179.4 Football | Playoff games now price (every one would have failed). Totals under 40 too narrow, patch built. Found: 3-point wins 9.5% on our board, 14.8% in life (GG-2185). Week 18 hooks in | no: result files read only |
| 179.5 Baseball | **The under-lean was base-running** (about 0.9 runs). 0.60 to 0.44 runs on margin, 1.30 to 0.96 on totals. Missing: home field, ballpark | yes: run levels and home wins |
| 179.6 Football players | Model better on 7 of 8 stats held out; receptions .77 to .55 from Kalshi. The simulated game keeps only part of it: 2 of 4, **bar not met**, stays OFF | yes: catches, yards, carries, touchdowns |

**What it means:** in all three team prices the largest thing left is the same teams missed night after night. Wave 180 starts there. **Waiting on Earl:** the switch list (Needs your decision).

## ✅ Wave 178, closed 2026-12-24 (landed as #923)

| Block | Came back |
|---|---|
| 178.1 team form | **Works.** Margin squared error -2.11 [-3.65, -0.64]; totals -16.5. Built, OFF |
| 178.2 season stakes | Just missed alone (-2.23 [-4.67, +0.007]); helps in the joint fit. No team flips before about 2027-02-12 |
| 178.3 player value | No gain alone (+0.24). The switch that drops traded players from props is built, OFF |
| 178.4 join, late pass, nightly score | Built, OFF. Server total runs 1.9 points under the tested one; memory on Linux not measured |
| 178.5 hockey absences | Winner too small to prove (-.0009); totals pass (-.0018 [-.0032, -.0003]). Form helps hockey margins: a side finding, now 179.3 |
| 178.6 football last week | Passes in Week 18, nothing in Week 17. Built, two hooks not wired (179.4) |

**Joined by the window** (`12_EXPLORATORY/nba_season_shifts/JOINT_FIT.md`): form + stakes + value pass together, -2.22 [-3.84, -0.69]. **What went wrong:** one subject was split over four terminals; the answer existed only after the window added them up. Wave 179 is cut one subject per terminal.

## ✅ Wave 177, closed 2026-12-24 (landed as #916)

| Block | Came back |
|---|---|
| 177.1 who is playing | **Works.** Spread Brier -.0067 and team total -.0025 against today's engine on 1,130 unseen games; the window reproduced it. OFF until the box run (178.4) |
| 177.2 one reason score | Failed held out (-4.0c, wrong way round). Hypothesis closed (W177.2, parked for R&D); reasons are written on rows, no arm changes |
| 177.3 exits | Hold for every kind of bet: no exit rule beats betting less. Exit manager and exact close built, OFF |
| 177.4 paper size | Loses less than flat, still loses: the $1 floor on unproven picks is the loss. OFF |
| 177.5 live price | Knowing the five on the floor did not improve the price. Recorder and installer ready, waiting for Earl by name |
| 177.6 shot matchup | Rebounds a little better (-.013), points and threes no change. OFF |

**The joined run** (`12_EXPLORATORY/nba_joined_run/README.md`): who is playing closes about 40% of the engine's gap to Kalshi. The rest opens in February, when the engine stops recognising teams. That is Wave 178.

## ✅ Wave 176, closed 2026-12-24 (landed as #908)

| Block | Result |
|---|---|
| 176.1 | One Kalshi live reader for NFL, NBA, NHL; period scores match on 60 of 60 finished games. NFL source and NBA recorder built, OFF. Speed of the feed not shown |
| 176.2 | The NBA engine prices the rest of a game, halves and quarters; beats the plain walk at all five checkpoints on 1,321 unseen games; not ahead of Kalshi's price |
| 176.3 | Any ten players get a value; better than team averages on unseen possessions, small. The in-game bet on it: hypothesis closed (T4-LINEUP, parked for R&D) |
| 176.4 | Who takes a missing star's points: error 40.4 against 45.8 for the old rule. Price test underpowered (H-PROPS-OUT-1, parked for R&D); can be rerun, the reports it lacked are in git |
| 176.5 | Scorer bid stays OFF: filled bids lose, unfilled ones ran up; no pull rule helped |
| 176.6 | One permit for every routed order, default off; the scorer stream was connected at the landing. Two older paths are outside it (GG-2171) |

## ✅ Wave 175, closed 2026-12-23 (landed as #896 and #899)

| Block | Result |
|---|---|
| 175.1 | NFL player props run from price to settled row: 6,144 rows from one saved slate on a Mac. Our touchdown price is worse than the market's (log loss +.0305), so the arm is no bet. 12 cells move to SHADOW when the box writes its first rows. |
| 175.2 | NHL player price fixed: goals +0.08c, points -1.05c from the mid (bar 1.5c). Nine cells registered (171 to 180). Switch OFF; next NHL slate 12-27. |
| 175.3 | Three jobs shrunk (719 to 149 MB, 235 to 155, about 31 saved); **bar not met**, evenings still under 280 MB. "What fits, by hour" table: `MEMORY_FIT_W175_3.md`. |
| 175.4 | Resting scorer bid built, OFF. Worst place -0.5c [-5.3, +4.4], best +2.4c [-1.2, +6.0]: not answered. Next: 176.5. Not asked for install yet. |
| 175.5 | PAM and Muse leaves on props rows: none separates on 2,016 scorer rows; "who is out" not scored. Next: 176.4. |

## ✅ Wave 174, closed 2026-12-23 (landed as #891 and #895; 174.3 with this commit)

| Block | Result |
|---|---|
| 174.1 | Twelve wide leaves on 2,725 NBA, MLB and NFL games: none pays at the ask, at a resting price or at the mid. It could miss 2c. The evidence gate is built, wired to nothing. |
| 174.2 | Buying scorers at the ask: -1.75c [-3.13, -0.37], hypothesis closed, parked for R&D. At the mid +1.48c [+0.10, +2.86]; best between 10c and 20c. Next: 175.4. |
| 174.3 | Selling whole first-scorer boards: last in line +10.5c a dollar [-35, +52], not shown. Boards can pay more than $1 (did-not-play settles at a price). |
| 174.4 | Resting seller in live NHL overs: judge +6.1c, fit -15.7c, both -4.9c [-13.2, +3.0]. Not shown; parked. |
| 174.5 | NFL player props first: about $5.6M a day, 12 cells, no runner. NHL props now price (OFF). 18 cells off the plan. Next: 175.1, 175.2. |
| 174.6 | Seven folders brought up to date; superseded pages bannered; two dead switches marked. |

**Same day, outside the wave:** NBA and NHL map demo orders stopped, H-EXEC-4 parked, H-POOLED-1 counts hockey and its Look 1 read (-4.35c, continues), the wave auditor back on.

## Needs your decision

> **Nothing open.** Four switches from Wave 181 were put to Earl too early on 12-25 and withdrawn (15:54 PT: "Stop bringing me shit for approvals if the sequencing doesn't make sense for the deployment of them"). The window holds each until it can go live the same day:
> - `board_near_start_install`: after 182.6 lands (it rewrites that runner's memory) and the server read clears; football and hockey replayed first.
> - `PM_NBA_NO_REPORT_PRICE`: after 182.2 lands (it refits the same weights). One change, not two.
> - Muse "out" rows as NBA injury news: after the news copy job is on and seen working, and the reader is built.
> - `PM_NFL_AVAILABILITY`: after inactives reach the server before kickoff (181.7: today they usually arrive after it) and 182.6 makes room.

> **Ruled 2026-12-25 11:13 PT: "Yes to both"** (the window proposed item 0 as one question and items 1 to 5 as the other; he approved). Logging only: no orders, Kelly 0. Memory first, one at a time; a switch counts as on only when a server read shows it used on a row.
> 0. `nba_late_reprice_install` (an install, so by name): prices each NBA game again when its injury report changes, 9 AM to 7 PM Pacific. Without it the better NBA price you approved is not used at all, because both daily runs come before the first report. The window reads memory first (Mac 46 MB for the pricing step; server not measured).
> 1. `PM_NBA_PROPS_V2`: the better NBA player price, logged beside today's.
> 2. `PM_NHL_PLAYER_DRAWS` with `PM_NHL_PLAYER_USAGE`: hockey player props start logging, on the better price.
> 3. `PM_NFL_PLAYER_USAGE` with `PM_NFL_SIM_V4`: better football players and the right winning margins.
> 4. `PM_NFL_GAME_RATING`: our own football number stamped beside the market's.
> 5. `PM_BOARD_FACTS` with `PM_PROPS_CONTEXT`: every row carries its facts (today they are empty).

> **Ruled 2026-12-25 02:06 PT: "And yes -- proceed with recommendations."** The window proposed, he approved. All fake money or logging only.
> 1. `props_arm_orders_install` (:47 to :42): approved. INSTALLED 13:58Z (first try 10:09Z refused by Hard Rule 14, GG-2187, fixed since).
> 2. **Better NBA price** (`PM_NBA_WHO_PLAYS`, `PM_NBA_SEASON_SHIFTS`): ON from the 14:30Z run, **but not used yet**: no injury report existed at either run (181.1 step 1b, and item 0 above). Memory peak 238 MB of 300. No orders follow it.
> 3. **Better hockey price** (`PM_NHL_TEAM_FORM`): ON from the 14:30Z run. Memory peak 172 MB. No orders follow it.

> **Ruled 2026-12-23 09:12 PT: "Yes count hockey."** H-POOLED-1 Amendment 1, written before any look (GG-2169). Look 1 READ 2026-12-23 (due since 12-22 10:00Z once hockey counted, Amendment 1): -0.0435 net per contract [-0.0866, -0.0014], 118 games, z -1.70 against 4.23, not crossed, UNDECIDED, the test continues; Look 2 at 235 games (`looks/LOOK_1.json`).

> **Ruled 2026-12-23 10:00 PT: "Yes proceed with recommendations."** NBA and NHL map demo orders stopped (`PM_MAP_ORDERS_OFF=nhl,nba`); H-EXEC-4 parked, undecided.

> **Ruled 2026-12-23 11:05 PT: "Yes proceed with the install."** `board_engines_install`: the 07:05Z and 14:30Z lines, judged on free memory in the hours they run; 11:00Z is held until 175.3. Rows only, no orders, Kelly 0. **Installed 20:19Z** (box readback), after the leftover `.env.bak_w153_5` was compared (11 of 11 settings match) and deleted on his 12:00 PT approval; it had kept the health check RED and refused the install at 19:16Z. First run 12-24 07:05Z: rows not yet seen.

Ruled 2026-12-22 14:25 PT (operator: "Proceed with recommendations for those tactical matters that require operating decisions"), as recommended:

1. **WITHDRAWN 2026-12-24 (the window's proposal, never his words):** main-line engine depth paused for Waves 171-180, only for work whose sole goal is to beat the mid. Engines keep running, frozen tests keep running, PAM and factor splits continue. DOCTRINE §7.
2. **Combo work before trade tape** for box memory and disk.
3. **`archive_dense_install` shelved.** Both approvals below stand unused; it is not run.
4. **Earned NFL spread leaf's closing line** is the last archived mid before kickoff (`12_EXPLORATORY/earned_leaf/AMENDMENT_2026-12-22_CLV_CLOSE.md`).
5. **Hard Rule 9** reworded to match ADR-0068.
6. **The stale Mac checkout (GG-2054)** is the window's to move; nothing is deleted.
7. SW-11's 04:10Z scheduled task is switched off; SW-12 runs its box reads.

**Coming, nothing to decide now:** if selling combos survives 171.2 and its forward test, whether to build a G6 path for a very small real quoting test.

**Housekeeping:** Muse's GitHub token (`muse-archive`) expires about 2026-12-30; Earl renews it.

**Standing approvals not yet run (verbatim):**

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> *(SW-12 12-22: of these five, `props_arm_orders_install` and `nhl_inplay_install` are installed; `data_offload_install`, `archive_dense_install` and `mlb_board_install` were refused by the disk gate 12-04.)*

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

