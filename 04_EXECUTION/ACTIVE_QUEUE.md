# Active queue — the only prompt file to read

> **Wave 182 is out (2026-12-25): six blocks, below. Wave 181 is landed (#946).**
> **Building is frozen after Wave 182 (Earl 12-25 17:49 PT).** From 183 we only join what we own: the shared game, the quant, the trees, the fills, in all four sports. Finished = the bot decides differently. DOCTRINE 7; today's count: `02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md`.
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

## ▶ NOW — WAVE 182 · SW-12 · six blocks, 182.1-182.6, drawn from the backlog

**What this wave is.** Four sports-and-money blocks that each fix a measured miss, one that makes parlays log every night, and one that makes room on the server for what is already built and approved. Wave 181 found the misses; this wave closes them.

| Block | Subject | The miss, measured | What the bot can do after |
|---|---|---|---|
| 182.1 | NBA props: a season of real quotes, does our price add to Kalshi's, and the tree | we have 1,464 quotes from 127 games, which can only see an effect of 4.2c; about 980 games are there to be pulled, and every month from late November on answered a test pull | we know if our best model may vote on a prop bet and with what weight, and every later props model has a real ruler |
| 182.2 | NBA game: good teams, late scratches, totals | 20% of our March gap is underrating good teams, 24% is players who sat without being listed; totals never had a ruler | the February to April price, on sides and totals |
| 182.3 | NFL: our own margin drives the simulated game, with the right links | the board copies the market's margin; two receivers rise together in our corrected games (+6.1c) and do not in life (-0.5c) | football prices the whole board from our number, logged beside the market's, in time for the playoffs |
| 182.4 | NHL: the spread of totals, star assists, the goalie | total over 4.5 moved 2c and nobody checked which is right; top-30 stars get .617 assists a game expected, .729 real | hockey totals and assists we can trust; pairs with period legs |
| 182.5 | Parlays that log every night | none of the 11 unbuilt parlay cells logs; the hockey pairs are priced and never judged | one nightly log for the parlays people buy, with a status on every pair |
| 182.6 | Room on the server | hockey players 290 MB of 300; board facts 196 to 250 of 200; the second look at the board not installed | the upgrades Earl already approved can run |
| 182.7 | The NBA total, rebuilt (added 12-25 after 182.2) | our total misses by 18.48 points; the plainest proper model already gets 18.40 | an NBA total we built, on the same possessions as the players |

**What it moves:** PROOF and the tree (182.1), DEPTH engines (182.2 to 182.4), pot of gold and BREADTH (182.5), RUNNING (182.6). **What it leaves out, on purpose:** baseball (date-bound, must land by Wave 188), in-game bets (they need 182.6's room first), new orders of any kind. "What a bet costs" (S-05) was next in the backlog and is not a block: Waves 106 and 174 hold the cost of taking a price, Wave 172 left resting bids undecided, Wave 164 built the tool and gave no number. The window writes the page and says which is which. Also left out: NBA threes and an NFL total of our own (it adds nothing to the close, t -0.5 to 0.1).
**Pushback:** (1) 182.1 is the riskiest. Props cost about 4c between bid and ask, so the tree on top will most likely say no bet when we pay the ask. The judged question is therefore the one the sample can settle: does our price add anything to Kalshi's. (2) Football's season ends soon: what 182.3 builds logs the playoffs, then waits for September.
**Connector:** the window: 182.6's switches on the server, 182.2's weights into the live file, 182.5's install by name.
**Directives:** D-01, D-04, D-06, D-07, D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-09 (parlays, SHRUNK, 182.5), EL-10 (pipes feeding each other, SHRUNK, 182.1, 182.3), EL-12 (182.1). Not moved: EL-03, EL-05, EL-07, EL-08.
**Audit:** read-only audit agent, 12-25, all six blocks, one pass, 14 corrections. The two that mattered: football's second price would have landed in the file the demo order jobs read (now its own file), and 182.1's power line was only true for a tree that bets two thirds of all quotes (the block now judges whether our price adds to Kalshi's, which the sample can settle, and only describes the tree). Also: the NBA lead number was a price that is not switched on (14.56; the shipped one is 14.62), hockey's memory fix was partly done already, open parlay tickets are 97% unquoted so the log follows trades, and two blocks shared a file. **Run by the window:** every input file opened; 13.506, 14.62, 14.56 and 14.22 (NBA), 12.73 and 12.41 and the .26 weight (NFL) recomputed; the quote pull tested on 21 games, October to April. **Not checked:** the older worktrees on the Mac (each block has a rebuild path), anything on the server, build times, whether 182.6's memory bars can be reached.
**Already ours:** used: 180.1's props price and its caches, `tree_refit_nba`'s pull code and its totals quotes, 181's pair table and refitted NBA weights, 181.5's one-game quote reader. Not used, on purpose: `leaf_map.json` as proof (173.7), compound branches (181.4), the 181.2 backup prior (it hurt totals).
**If it works / if it fails:** one line in each block.

**Pillars:** PROOF (182.1) · DEPTH (182.2, 182.3, 182.4) · BREADTH (182.5) · PLUMBING (182.6, the only one).

**Dependencies:** none. Every block starts now and needs nothing from another.

**Rules for all six.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed with its number. Everything ships OFF or logging only: no install, no order, Kelly 0.
**Nothing live moves when you merge.** A file a running job reads changes only behind a new switch, default OFF, with a test that OFF is byte-identical. No test touches the network.
**Re-measure the block's lead number first, on the path it names.** If it does not reproduce, say so in the first line of the result and work from what you found.
**Two rulers for a price.** (1) Results: the pass rule. (2) Kalshi's last pre-game price: reported beside it, never the verdict, never an input to the price.
**Seals.** No final score, settled result or market outcome of a game on or after 2026-11-01 is used to fit, choose or judge anything. Frozen tests, their order logs, EXP-037, EXP-038, EXP-047 and its versions, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`: your own rows only. `box_sources.py` and `producers.py`: 182.2 the NBA part, 182.3 the NFL part, 182.4 the NHL part. A new switch needs a row in `running_inventory.py` and in `job_memory_fit.py`. Commit every file your tests read. Take a gap number live from the log when you write it. Wave 180 and 181 worktrees may still be on this Mac with their caches: read them, never write in them. If one is gone, rebuild: NBA events `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021` (about 10 minutes, start it in minute one); NHL events are in the main project's `exp_output/NHL_EVENTS`; football comes from nflverse's public files.

| Block | Owns |
|---|---|
| 182.1 | new `12_EXPLORATORY/nba_props_tree_182/` only |
| 182.2 | `src/prediction_market_bot/nba_engine/season_shifts.py`, `season_stakes.py`, `team_form.py`, `who_plays.py`, new `12_EXPLORATORY/nba_182/`. Not `data/reference/season_shift_weights.json`: it is live, the window edits it |
| 182.3 | `src/prediction_market_bot/nfl_engine/draws_adapter.py`, `v3_players.py`, `player_layer.py`, `passer.py`, new `src/prediction_market_bot/board_draws/own_centre.py` and its one call in `run()` of `challenger.py`, `nfl_engine/game_rating.py` (numeric fields beside the text, text unchanged), new `12_EXPLORATORY/nfl_182/` |
| 182.4 | `src/prediction_market_bot/nhl_engine/goals.py`, `board_draws_v1.py`, `player_usage_nhl.py`, `player_layer_v1.py`, `late_game.py`, new `12_EXPLORATORY/nhl_182/` |
| 182.5 | `scripts/run_pot_of_gold.py`, `src/prediction_market_bot/board_draws/pairs.py`, `price.py` (`refused_together`), new `12_EXPLORATORY/parlay_182/` |
| 182.6 | `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `scripts/run_board_near_start.py`, `src/prediction_market_bot/board_draws/challenger.py` (all but 182.3's one call), `scripts/board_draws_produce.py`, `src/prediction_market_bot/decision_trees/filter_supply.py` (loading only), `read_games` in `player_usage_nhl.py` (182.4 does not touch that function), new `12_EXPLORATORY/server_room_182/`. Not `box_sources.py` or `producers.py` |
| 182.7 | new `src/prediction_market_bot/nba_engine/total_v2.py`, the NBA part of `src/prediction_market_bot/board_draws/box_sources.py`, new `12_EXPLORATORY/nba_total_182/` (add beside the pilot) |

---

### W182.1 — NBA PROPS: A SEASON OF REAL QUOTES, AND THE TREE ON TOP

```
W182.1 - PROOF - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w182-1-props", cd into it, then: python3 scripts/session_start.py W182.1
SUBJECT: Does our NBA prop price know anything Kalshi's does not, on a full season of quotes; then the tree on top
BACKLOG: S-02
BET TEST: routing - the tree chooses ride, fade, follow or no bet per leaf; our price is one input and never the bet alone
PURPOSE: PROOF P1 and DEPTH D6. Our best model is the NBA player price: on results it beat our old one on points, rebounds and assists. It has only ever met 1,464 Kalshi quotes from 127 games, too few to say whether it adds anything to Kalshi's own price. That one answer decides whether our number may sit in the props tree at all. Last season's quotes are free to read. Get them all, answer it, then let the tree choose.
EXPERT: the head of player props trading at a professional betting group; would reject a mid price treated as a price you can get, a leaf chosen and judged on the same games, and twenty props from one game counted as twenty bets.
IF IT WORKS: our price joins the props tree with a measured weight, and a blended price (Kalshi plus our share) is logged beside ours on this season's rows; a leaf that pays after costs becomes a DRAFT pre-registration. If our price adds nothing: it stays out of every props bet, the props tree runs on market facts only, and the season of quotes is the ruler the next props model must beat.
METHODS: M3 (bid, ask, fee, what a taker really pays), M1 (hierarchical leaves with shrinkage), M4 (many leaves, honest correction), M10 (time split). Work as the leading expert in player prop markets.
Power: the judged number is the weight on (our price minus Kalshi's middle) when both explain the result, over about 11,000 quotes from 980 games. Our price sits about 10c from Kalshi's, so the test detects 1.5c of real information a quote (a weight of .15) and expected 2c (a weight near .20; a guess, football's margin shows .26). The window planted weights of .10, .15 and .20 in made-up seasons of this size: found 58%, 87% and 100% of the time; false alarm 3%. The tree's net is NOT the judged number: it can only see 2.8c a bet if it bets one quote in five, so it is reported with its upper limit.
Inputs:
- `12_EXPLORATORY/nba_props_179/money.py` (working code: `historical/markets` by event, then 1-minute candles, paced; the cost is in the last line of this list) and `quotes.json.gz`. In git.
- `12_EXPLORATORY/nba_180/props.py`, `RESULT_W180_1.md` (the v2 price for every player game of 2025-26). Code in git; the per-player prices are not: `nba_180/cache/` in Wave 180's worktree on this Mac, or rebuild with `props.py` in the background from minute one.
- `12_EXPLORATORY/tree_refit_nba/lib.py`, `SPEC.md` (leaf grid, shrinkage, look rules) and `12_EXPLORATORY/tree_refit_nba/RESULT_W173_1.md`. In git.
- Kalshi public history: about 16,000 calls at 5 calls per second, about 55 minutes in the background, resumable, saved as it goes. No key needed.

Known limits: Kalshi listed no NBA props before mid November 2025 (the window looked at 8 October and early November games: none). Few players a game early on: about 11 player-stats a game with a quote. Median gap between bid and ask is 4c on points, rebounds and assists, 5c on threes. The v2 price was fitted on 2023-24 and 2024-25, but its chance-to-play rates came from 2025-26. 127 games' bet results were read in 179.2: report the judged number with and without them. Some strikes had no trade or quote in the five hours (2 of 16 in the window's test): counted, not guessed. Playoffs are in the season: report them apart. Ties in the old engine's draws are mis-split (GG-2083): v2 does not use them, check that once.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M3, M4, M10; RESULT_W180_1.md; RESULT_W173_1.md.

1. Expert sheet and SPEC (~20 min). Fix before any result is joined: leaves (stat, price tier, side, move since four hours out, our price above or below, role of the player, a star out), arms, six date blocks (each graded by a tree fitted on the other five), the one judged number.
2. Start the pull (~10 min, then background). For each player-stat the strike nearest the player's own season average before that game (box scores only, never our price), one candle call each; report how far the chosen strikes sit from 50c. Candles from five hours to 30 minutes before tip in one call. Save bid, ask and volume at 4 hours, 60 and 30 minutes.
3. While it runs (~40 min): price every player game with the v2 price as of four hours out; check 50 against `PARITY.json`.
4. The ruler (~20 min). Distance to Kalshi by stat, month and role, on all quotes; is the market itself off anywhere (overs, stars, low lines)?
5. The tree (~40 min). Arms chosen inside the five fitting blocks with shrinkage, at the ask plus fee. A shuffled check first: shuffle results within a stat and price tier by night; the tree must arm almost nothing. Then plant a 3c pattern in the real rows and show the method finds it.
6. Judge once (~20 min). The weight, by game-clustered 95% interval, all quotes, one number; then by stat, corrected together. Beside it: log loss of Kalshi alone against the blend, weight learned on the other date blocks. Then the tree's net per bet by game over the six graded blocks, against no bet and always under, with its upper limit, and the leaf table, described.
7. A resting price, described (~15 min): how often a bid one cent inside was traded through in the next hour, and what those fills earned.

The bar: the weight clear of zero and the blend better than Kalshi alone on log loss. Either way write the interval in plain words. The tree arms a leaf only with a 90% interval by game clear of zero. If time runs short: cut step 7, then playoffs.

Output: RESULT_W182_1.md, SPEC, the quotes file (compressed, under 10 MB) with its reader, the leaf table, the ruler table.

Handoff (/session-end): games and quotes pulled, the shuffled and planted checks, the weight with its interval, the tree's net and upper limit, distance to Kalshi by stat, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### ADD-ON to W182.1 — paste into that terminal (12-25 16:30 PT)

```
ADD-ON to W182.1, from the operator (12-25 16:05 and 16:07 PT): this price is too new to be judged against the market. Keep everything you have. Change what the block is for.
Keep: step 2 (the pull) and step 3 (pricing every player game). Finish them as written.
Change: the weight and the tree become description. Compute the weight if it is quick. Do steps 5 and 7 only if time is left. No verdict on our price is written, and nothing in the build stops or turns on either number.
Spend the time on these four, in this order:
A. THE RULER. One row per player-stat: Kalshi's bid, ask and middle at the three times, our price, the strike, the result, minutes expected and played, rate expected and real, role, a star teammate out, back-to-back, Kalshi's spread. One file under 10 MB, one reader function, a README that says what each column is and where it came from.
B. WHERE WE ARE WRONG AND WHY. Split each miss into minutes and rate. Then by stat, role, minutes band, star out, back-to-back, month and size of the spread: how far we sit from Kalshi, and which of the two sits nearer the results. Rank the ten causes that carry most of the gap; beside each, the change to the model it points to.
C. ONE GAME OR SEVERAL. Add up our players' expected points by team and compare with our own team price (`12_EXPLORATORY/nba_joined_run/season_table.csv.gz`: eng_total and eng_margin). How often are they 3 points or more apart, in which games, and which is nearer the results?
D. THREES. They are the one stat that did not pass. Is it attempts or makes, for whom, and what does Kalshi's price seem to know?
New bar: A and B delivered, C answered. If time runs short: cut D, then steps 5 and 7.
In RESULT_W182_1.md the first section is the build list from B, C and D, in order of points gained. The next NBA block is written from it.
END OF ADD-ON
```

### W182.2 — NBA GAME: GOOD TEAMS, LATE SCRATCHES, TOTALS

```
W182.2 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w182-2-nba", cd into it, then: python3 scripts/session_start.py W182.2
SUBJECT: NBA game price for February to April, sides and totals
BACKLOG: S-07
BET TEST: none
PURPOSE: DEPTH D4 (NBA). Our shipped price misses by 14.62 points where Kalshi misses by 14.22 (896 games of 2025-26); with player worth, which is not switched on, 14.56. 181.1 named what Kalshi knew in the 300 worst games: players who sat without being listed (24% of the gap), the team's record (20%, we underrate good teams), being eliminated (17%). None is in the price. And our total has never been measured against Kalshi at all. February is five weeks away.
EXPERT: the person who prices NBA sides and totals at a professional betting group; would reject a rating that shrinks a 60-win team as hard as a 40-win one, and a total that only adds two offences together.
IF IT WORKS: new weights for sides and a total with its own terms, ready for the window to switch on before February. If team strength or scratches do not help results: they stay out, the season weights from 181.1 stand, and the totals ruler is the result.
METHODS: M2 (rating shrinkage by proven strength, chance to play), M3 (distance to the market), M10 (walk forward). Work as the leading expert in NBA ratings.
Inputs:
- `12_EXPLORATORY/nba_180/team_games.csv.gz` (4,855 games with our price and Kalshi's margin for 896) and `12_EXPLORATORY/nba_180/team.py`. In git.
- `12_EXPLORATORY/nba_181/` (`RESULT_W181_1.md`, `CAUSES.json`, `causes.py`, `judge.py`). In git.
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`: Kalshi total quotes, 1,026 games of 2025-26 with playoffs; 924 join our regular-season table, 863 with three rungs at the last time step. The ruler for totals. In git.
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz` (`eng_total`, `eng_margin`, four seasons). In git.
- `src/prediction_market_bot/nba_engine/` (`season_shifts.py`, `team_form.py`, `season_stakes.py`, `who_plays.py`). Repo read. Raw events: Wave 181's worktree on this Mac.

Known limits: one line in 181.1's result is mislabelled. Its "with-report price plus pieces (13.715)" is the no-report price plus pieces; the real one is 13.506 (`shipped_179_1`, same 3,642 games), so the injury report does help and there is no puzzle to explain. Fix that line. 2025-26 has been read several times: beside, not judged. Late scratches cannot be known by name four hours out, only by chance.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M3, M10; RESULT_W181_1.md; `12_EXPLORATORY/nba_price_179/RESULT_W179_1.md`.

1. Expert sheet and SPEC (~15 min). Reproduce 13.506, and 14.62 and 14.56 against 14.22, from the csv.
2. Good and bad teams (~30 min). Is the miss a rating shrunk too hard, or something the record adds (coaching, health, motive)? Split our error by rating and by record, then one term: shrinkage that eases as a team proves itself over a season, last season's strength included.
3. Who sits without being listed (~30 min). The chance a listed-healthy player sits, from age, load, back-to-back, nothing to play for, days since an injury. Price the average over who plays, not the full squad.
4. The totals ruler (~20 min). Turn the three rungs into Kalshi's total per game; our miss against theirs, by month, and in which games we are furthest.
5. Totals terms (~35 min). Pace of the two teams together, who is out on defence, back-to-back, late season, blowout minutes. Fit on 2022-23 to 2024-25, one season out at a time.
6. Judge once each (~15 min): margin and total against today's shipped price (`shipped_179_1`, `new_players` beside it), squared error by date, 95%, the two corrected together. From 1 February beside it.
7. Wire (~15 min): each term behind one new switch, OFF; weights in a new file, not the live one. Ten games live against offline.

The bar: the margin or the total clearly better on results over all games. Report the two separately. If time runs short: cut step 3 to the measured average loss by month.

Output: RESULT_W182_2.md, SPEC, the totals ruler table, the weights file, tests.

Handoff (/session-end): margin and total before and after, gap to Kalshi by month for both, weights for the window, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W182.3 — NFL: OUR OWN MARGIN DRIVES THE GAME, AND THE PLAYERS MOVE TOGETHER THE WAY THEY DO

```
W182.3 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w182-3-nfl", cd into it, then: python3 scripts/session_start.py W182.3
SUBJECT: The NFL simulated game: our centre, right links
BACKLOG: S-03
BET TEST: none
PURPOSE: DEPTH D4 (NFL). The football board is centred on the market's own spread and total, so it can never disagree with the market about a game. Our margin misses by 12.73 and the close by 12.41; ours may hold a little the close does not (weight .26, t 1.46, 678 games: not proven), and only logging it can tell. And the players in our games do not move together the way they do on Sunday: in the corrected layer two teammates' receiving yards are 6.1c above independent where history says 0.5c below, and a running back's yards and his touchdown 1.0c where history says 6.5c (GG-2189). One simulated game has to price everything.
EXPERT: the head of NFL simulation at a syndicate; would reject a joint price from games where both receivers have big days together because the team factor is too strong, and our own total sold as information when it has none.
IF IT WORKS: every NFL market gets a second price from our own margin, logged beside the market's through the playoffs, and football pairs can be priced from the games at any line. If the links cannot be fixed without moving single prices: `pairs.py` stays the only source for pairs, and our centre still logs.
METHODS: M6 (joint structure, shared factors), M1 (every single price held), M7 (scenario games), M10. Work as the leading expert in football simulation.
Inputs:
- `12_EXPLORATORY/nfl_rating_180/judge_games.csv` (678 games: ours, the close, the result, for margin and total). In git.
- `12_EXPLORATORY/nfl_passer_181/` (`own_game.py`, `own_game.md`, `RESULT_W181_2.md`, `sim_study.py`). In git.
- `12_EXPLORATORY/parlay_181/` (`links.json`, `draws.json`, `draws.py`, `history.py`): measured links for twenty pairs, 1,359 games. In git; the player cache is in Wave 181's worktree on this Mac.
- `src/prediction_market_bot/nfl_engine/` (`draws_adapter.py`, `v3_players.py`, `passer.py`), `src/prediction_market_bot/nfl_engine/player_layer.py` and `src/prediction_market_bot/board_draws/anchor.py`. Repo read.

Known limits: our total adds nothing to the close (t -0.5 on 678 games) and matching the close exactly would need about 830 games to show, so the total stays the market's and no totals model is built here. 181.6 measured the links on an older player layer with a stand-in board: measure them first on what the server runs since 12-26 (`PM_NFL_PLAYER_USAGE` and `PM_NFL_SIM_V4` on). The server has 60 MB to spare for football: no second simulation. Code that keeps only "REG" games misses the playoffs (GG-2184): step 7 covers what this block writes.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M6, M7; RESULT_W181_2.md; RESULT_W181_6.md; GG-2189.

1. Expert sheet and SPEC (~15 min). Links on the shipped layer: the eight NFL pairs in `links.json` that matter most (receiver x receiver, mates and opponents; passer x receiver; passer x touchdown; back's yards x his touchdown; touchdown x touchdown; receiving yards x touchdown).
2. Why (~20 min). Which shared factor makes receivers rise together, and why a back's yards do not carry his touchdown.
3. Fix the structure (~60 min). Yards split between targets: a team passing day, then shares that compete. Touchdowns follow usage near the goal line. Fit on 2021 to 2023.
4. Hold the singles (~20 min). Every player's own price moves by less than half a cent on average; if not, say which.
5. Judge once (~20 min). 2024 and 2025: the eight links inside their measured range, and log loss of the accepted pairs from the games against multiplying.
6. Our centre (~35 min). New `own_centre.py`: reweight the same simulated games to our margin and the market's total, then price every market a second time. Rows go to their own file, `exp_output/BOARD_OWN_CENTRE/`, never into `BOARD_CHALLENGER.jsonl`: two order jobs and the settle job read that one by ticker. A test proves both order jobs see the same rows with the switch on. New switch, OFF. Peak memory at most 10 MB above today's. Reweighting far from the market must report how many games still count.
7. Playoff games (~10 min): neutral site and no ties, ten games priced both ways.

The bar: at least six of the eight links inside their range on 2024-25 with single prices held; and our-centre rows written for one full replayed slate. Report the two separately. If time runs short: cut step 7.

Output: RESULT_W182_3.md, SPEC, link table before and after, `own_centre.py` with tests, one slate priced both ways, peak memory.

Handoff (/session-end): links before and after, rows written, peak memory, the switch name, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### ADD-ON to W182.3 — paste into that terminal (12-25 16:30 PT)

```
ADD-ON to W182.3, from the window: the public games list names the wrong starting quarterback in 61 team-games, 51 of them inside our judged seasons (2024 to 2026). Checked against play-by-play: the man who threw first and most. GG-2191.
1. Merge main in. The fixes are in `data/reference/nfl_starter_corrections.csv` (game_id, team, listed_id, true_id).
2. In `passer.py` only (`home_qb_id` and `away_qb_id` are read there): let the loader take the corrected starters, default OFF, OFF identical to today. Do not touch `nfl_qb_features.py` or EXP-037: frozen.
3. Re-run 181.2's margin once with the corrected starters (`12_EXPLORATORY/nfl_passer_181/rating_study.py`). It was 12.679 against 12.726. Say what changes. The window already re-scored the starter's name: wrong 7.2% now against 13.4% before (it was 7.1% and 11.9% on the listed names).
4. Before step 6: our own margin should come from the corrected build if step 3 is no worse. Say which one you used.
5. Your links come from box scores, not from this list. Check that once and write one line.
About 25 minutes. If time runs short, do 1 and 3 and hand 2 back.
END OF ADD-ON
```

### W182.4 — HOCKEY: THE SPREAD OF TOTALS, STAR ASSISTS, THE GOALIE

```
W182.4 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w182-4-nhl", cd into it, then: python3 scripts/session_start.py W182.4
SUBJECT: NHL totals and star assists
BACKLOG: S-04
BET TEST: none
PURPOSE: DEPTH D4 (NHL). Hockey is the sport where our winner is level with Kalshi. What is left: 181.3's new shape moved the chance of over 4.5 goals by 2.0c on average and nobody checked which version is right; one period link cannot be fixed until the spread of a team's goals is; and the top 30 scorers get .617 assists a game in our price where they had .729, while their goals, ice time and power play share are right. That gap is most of the 3.4c on points.
EXPERT: the head of hockey pricing at a professional betting group; would reject a total with the right average and the wrong tails, an assist shared out by ice time alone, and a price that does not know who is in goal.
IF IT WORKS: hockey totals, periods and points join goals as prices we trust, and period legs may enter pairs. If totals do not improve: the shipped spread stays, 181.3's shape stays off for totals, and the points price keeps its gap with the cause written down.
METHODS: M6 (total and period structure), M2 (allocation of assists), M1 (calibration at every line), M10. Work as the leading expert in hockey modelling.
Inputs:
- `12_EXPLORATORY/nhl_181/` (`RESULT_W181_3.md`, `shape.py`, `shape_fit.json`, `shape_judge.json`, `players.py`, `tables.py`). In git.
- `12_EXPLORATORY/nhl_player_180/` (`fit.py`, `inputs.py`, `evaluate.py`, `ruler.py`). In git; the ruler's quotes are in Wave 180's worktree on this Mac.
- `12_EXPLORATORY/nhl_price_179/` (`RESULT_W179_3.md`, `KALSHI.md`). In git.
- `src/prediction_market_bot/nhl_engine/` (`goals.py`, `src/prediction_market_bot/nhl_engine/board_draws_v1.py`, `player_usage_nhl.py`, `player_layer_v1.py`). Repo read. The NHL event store: `NHL_EVENTS_DIR` as `shape.py` uses it, on this Mac.

Known limits: about 5,250 games over four seasons can see a 1.9c error in one total line, not less: pool the lines. Goalie news earns no bet by its timing (W118.3): here he is only part of the price. Rest days moved our gap to Kalshi by .02 goals: small, test it once. Linemates added nothing (180.5). Already failed in 181.3, do not refit: concentration on every stat, season weight, prior size, age. Untested: concentration on assists only. 2025-26 has been read several times. The winner's price must not move.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6; RESULT_W181_3.md; RESULT_W179_3.md; GG-2155.

1. Expert sheet and SPEC (~15 min). Calibration of total over 3.5 to 8.5 and team totals: real against shipped against 181.3's shape, four seasons.
2. The spread (~40 min). What makes the total wider or tighter than ours: empty-net goals, score effects, overtime's one goal, the goalie's bad night. One declared version; the average number of goals in every game held.
3. Periods (~15 min). With the new spread, are all three period links inside their range?
4. Goalie and rest (~25 min). The named starter's worth on the total, back-to-back starts, the second goalie: against results, on top of today's price.
5. Star assists (~35 min). Who gets the assist when a star is on the ice: his share of his line's goals, power play apart, not his ice time alone. Top 30, middle and bottom each on their own.
6. Judge once (~20 min). Totals: log loss pooled over lines, 2025-26, 90% by game. Assists, points and two or more points: the same. Corrected together. Then distance to Kalshi on points.
7. Wire (~10 min). Totals behind `PM_NHL_SHAPE_V2`'s next value, assists behind `PM_NHL_PLAYER_USAGE`'s next value, both OFF. Peak memory of a full slate, no higher than today's 221 MB.

The bar: totals clearly better on results with the winner unchanged; or assists and points clearly better. Report the two separately. If time runs short: cut the rest part of step 4.

Output: RESULT_W182_4.md, SPEC, the calibration table by line, the star table, tests, one slate sheet.

Handoff (/session-end): totals by line before and after, star assists before and after, points distance to Kalshi, period links, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### ADD-ON to W182.4 — paste into that terminal (12-25 16:30 PT)

```
ADD-ON to W182.4, from the window: for step 4, take who was in goal from the NHL's own box scores (your event store). Do NOT use the archive's 2025-26 goalie history (`backfill/nhl/goalies/`): 23 of 119 confirmed starters in it are wrong, because the source shows last season's games with today's rosters. The 2026-27 files are good (159 of 159). So "was he announced in time" can only be asked for this season; for 2022-23 to 2025-26 judge the goalie who really played, and say so in the result.
END OF ADD-ON
```

### ADD-ON 2 to W182.4 — paste into that terminal now (12-25 17:35 PT)

```
ADD-ON 2 to W182.4, from the window. My block pointed you at a correction on top of the old score table. That was my mistake: we already own the model that causes the shape, and I did not tell you.
WHAT WE FOUND: our live price says the home team wins by two or more 27.5% of the time; it happens 32.7% (5,248 games, 2022-23 to 2025-26). Away: 22.5% against 27.2%. The cause is the empty net. `src/prediction_market_bot/nhl_engine/late_game.py` (Wave 98) plays the last five minutes by score. It was proven on goal spreads then and never wired.
The window re-ran it on today's rates: goal spreads -0.0082 log loss a line [-0.0095, -0.0069], better in 4 of 4 seasons; winner unchanged; totals a hair worse (+0.0003). Home by two or more goes to 31.4%. Code and table: `12_EXPLORATORY/nhl_endgame_182/pilot.py`, `pilot.json` (merge main in). Late goals from the event store match the results file on 5,248 of 5,248 games.
DO THIS, in this order, before anything still open:
1. Keep what you have finished. If your spread correction (S2) is not judged yet, stop it: it becomes the comparator only.
2. Build the game in three pieces: 55 minutes, 55 to 58, 58 to 60, each side's rate set by the score, as in the pilot. You may edit `late_game.py`; it is yours now.
3. What is still wrong after it, and is yours to find: wins by three or more (real 22.4%, pilot 19.3% at home) and the totals' level (over 4.5 real 79.1%, pilot 76.3%). Diagnose first: is it goals by season, a team's night being good or bad all at once, or the goalie? Then build that piece. One failed version sends you back to the diagnosis, not to the write-up.
4. Choose everything on 2022-23 to 2024-25. Open 2025-26 once, at the end: winner, goal spreads, totals, team totals, periods.
5. Assists: build arm L (who is on the ice for the goal) properly first. The exponent (arm C) is the comparator.
6. Wire behind `PM_NHL_ENDGAME` (new), OFF, byte-identical when off; players and period links must still add up to the same game. Board row in `ASSET_REGISTRY.toml`, then `python3 scripts/asset_board.py --write`.
New bar: goal spreads clearly better with the winner unchanged and totals no worse. Totals clearly better is the second half. If time runs short: cut rest days and the goalie, not step 3.
END OF ADD-ON
```

### W182.5 — PARLAYS THAT LOG EVERY NIGHT

```
W182.5 - BREADTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w182-5-parlay", cd into it, then: python3 scripts/session_start.py W182.5
SUBJECT: Parlays: hockey pairs, three legs that matter, and a nightly log
BACKLOG: S-06
BET TEST: none
PURPOSE: BREADTH B4. 181.6 priced 12 of the 20 pairs people buy most and learned that buyers pay about 1.1c over independent legs, close to our joint price, plus the fee. None of it is written down on a normal night: none of the 11 unbuilt parlay cells logs (NBA same-game T1 and T2, NFL same-game 3, multi-game 3, cross-category 3), football and basketball three-leg tickets come back "unproven", and hockey's pairs have never been judged. Earl's first step is "beating buddy off his phone placing parlays": to know what buddy overpays, the tickets he buys have to be logged.
EXPERT: the person who runs same-game parlay pricing at a sportsbook; would reject three legs multiplied when two of them are the same man, and a "we beat it" claim from mid prices.
IF IT WORKS: one runner logs every two to four leg ticket people bought that night with the price paid, our price, the independent price, the ask and a status for each pair, ready to install by name; after a month it says which kinds buyers overpay most. If three legs still do not beat multiplying: they log as "unproven" with our number beside, and only pairs count.
METHODS: M6 (joint prices from pair links), M1, M3 (what the ticket costs), M10. Work as the leading expert in correlated tickets.
Inputs:
- `12_EXPLORATORY/parlay_181/` (`RESULT_W181_6.md`, `bought.json`, `links.json`, `judge.json`, `fit.py`, `history.py`, `leg_quotes.jsonl.gz`). In git.
- `src/prediction_market_bot/board_draws/pairs.py`, `price.py` (`refused_together`), `legs.py`; `scripts/run_pot_of_gold.py` (OFF, `PM_POG_PAIR_PRICE` OFF). Repo read.
- `12_EXPLORATORY/nhl_181/links.py` and the hockey player games it reads (Wave 181's worktree on this Mac).
- `scripts/nfl_multigame_combo_shadow.py`, `scripts/nfl_combo_shadow.py`: the old runners this one replaces, for what they log. Repo read.
- Tonight's traded tickets from Kalshi's public trades and markets: at most 600 calls at 5 calls per second, 2 minutes.

Known limits: 181.6 drew three-leg sets at random, so most links were near zero; it did not test strong ones. Two touchdown scorers on opposite teams, the most bought pair, was refused: it stays refused unless this season's rows say otherwise, which they may not (sealed). Hockey pairs price from draws only with `PM_NHL_SHAPE_V2` and `PM_NHL_PLAYER_USAGE` on: use measured links here, not draws. Tickets across games are independent legs in our price; say so on the row. Football's simulated links overshoot (GG-2189): measured links only. NBA injury history is thin (GG-2174). The old combo writers have no memory or disk bound we can read (GG-2081): this one prints both. Kalshi's settlement terms for a leg are not read by our code (`legs.py`): a leg it cannot name gets a reason, never a guess. The combo fee is unverified (`nfl_combo_shadow.py` uses .07): say so on the row. Non-sport legs have no price: status only. Of 61,000 open tickets sampled, 97.4% had no quote: what buyers pay is in the trades. No start-time file exists: take it from the draws or the schedule. The server's disk is at 77% and that blocks installs (GG-2049): under 1 MB a night, and say what the disk gate answers.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M3, M6; RESULT_W181_6.md; `12_EXPLORATORY/pot_of_gold/RESULT_W163_1.md`.

1. Expert sheet and SPEC (~15 min). Reproduce the 12 accepted pairs and one judged number.
2. Hockey (~35 min). Teammates' points, points with own team winning, points with the total, goals with the total: measured on 2022-23 to 2024-25, judged on 2025-26 against multiplying, same rule as 181.6.
3. Three legs that matter (~30 min). Declared before scoring: only sets holding at least one pair with a link of 1c or more, the kinds in `bought.json` first. Our price against multiplying AND against "price the strong pair, multiply the third".
4. The runner (~50 min). One nightly pass over tickets of two to four legs that traded since the last pass or show an ask, same game and across games: price paid, each leg's quote at that minute, our price, the independent price, fee, a status for each pair and for the ticket, refusals counted by reason. No trade and no ask: counted, not logged. Leg quotes are the main path; saved draws are optional. It can cover the first eight cells, and cross-category only when every leg is a sport.
5. Replay (~15 min). One past night for each sport from saved files; rows by status, bytes, seconds, peak memory (bar: 150 MB).
6. Install task (~10 min): `parlay_log_install` with `_readback` and `_uninstall` (new, not run), registry row paused, memory check inside, hours that miss the board runs at 07:05Z and 14:30Z.

The bar: the runner writes a full replayed night for NFL, NBA and NHL with a status on every ticket; hockey pairs judged. Three legs reported whichever way it falls. If time runs short: cut "price the strong pair, multiply the third".

Output: RESULT_W182_5.md, SPEC, the pair table with hockey, the runner with tests, one replayed night per sport.

Handoff (/session-end): pairs accepted by sport, three-leg result, rows and bytes a night, which of the 11 cells the runner covers, the install name, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W182.6 — ROOM ON THE SERVER FOR WHAT EARL ALREADY APPROVED

```
W182.6 - PLUMBING - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w182-6-room", cd into it, then: python3 scripts/session_start.py W182.6
SUBJECT: Memory of the board run
BACKLOG: S-01
BET TEST: none
PURPOSE: PLUMBING, RUNNING R1. Three upgrades Earl approved on 12-25 are built and cannot run: hockey players peak at 290 MB of a 300 limit, the facts step at 250 (NBA), 205 (NFL) and 196 (NHL) of a 200 limit. In-game work waits behind the same wall. 181.5 found the lever by accident: reading one game's quotes instead of the whole day's file took a step from 211 to 145 MB with every row identical.
EXPERT: an engineer who runs a trading system on a one-gigabyte machine; would reject a higher limit in place of less memory, and a saving measured on a Mac and called done.
IF IT WORKS: the window measures it on the server and turns on hockey players and the facts on every sport the same day. If it cannot fit: a table of what each upgrade needs goes to Earl as one choice.
METHODS: M9 (memory, shared locks, one-gigabyte box), M12 (live equals offline). Work as the leading expert in small-memory data systems.
Inputs:
- `12_EXPLORATORY/near_start_181/RESULT_W181_5.md` (memory by step, the one-game filter; it lives in the near-start runner only). In git. `PM_BOARD_GAME_QUOTES` is something else: it saves files after the run and saves no memory.
- Box results in `04_EXECUTION/BOX_TASKS/results/`: `20261225T194801Z_board_facts_nba_dry.md`, `20261225T194906Z_board_facts_nhl_dry.md`, `20261225T194955Z_board_facts_nfl_dry.md`, `20261224T154933Z_mem_sample_read.md`. In git.
- `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `scripts/run_board_near_start.py`, `scripts/board_draws_produce.py`, `src/prediction_market_bot/board_draws/challenger.py`. Repo read.

Known limits: you have no server access; the window runs every box step. Linux and the Mac differ: 181.3 read 199 MB on the Mac with everything off. The server's daily low was 185 MB on 12-23 and 400 or more on 12-24. The morning run may take longer, not later: hockey's second run must still finish before 15:00Z. Limits in `MEMORY_MAX_MB` are not raised. `challenger.py`'s notes about when a market settled are about the row's fields: this block changes no field.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M9, M12; RESULT_W181_5.md.

1. Where it goes (~25 min). Memory by phase for four cases on one real slate: hockey produce with players on; facts on NBA, NFL, NHL. Imports, quotes, draws, facts, rows.
2. The morning run, one game at a time (~40 min). Quotes and draws for one game, write, release, next. Behind a new switch, OFF. Rows byte-identical to today's on a full slate for each sport.
3. Hockey players (~30 min). The shift files are already read in batches, and 290 MB is with that. Find what else is held (box tables, events, draws, every game's shifts at once) and release it game by game. Same draws, same seed.
4. Facts (~25 min). Which fact files are read whole and used for one game. Same method.
5. In Linux if a container is on this Mac, else say so (~10 min): peak for the four cases.
6. Box dry-run tasks (~10 min): one read-only task for each sport that runs the new path into a scratch folder and prints the peak (new names, not run).
7. What else sits in memory (~10 min): the 12-24 sample shows `thin_market_depth_capture.py` at 150 MB in most hours and `run_t4_mlb_live.py` at 46 to 114 MB with baseball over. Which are needed all day? A list for the window, nothing switched off.

The bar: hockey players at 240 MB or less, facts at 160 or less on every sport, rows byte-identical. If time runs short: cut step 5.

Output: RESULT_W182_6.md, the memory table before and after, the switch with its identity test, three dry-run tasks.

Handoff (/session-end): the table, seconds before and after, the switch and task names, step 7's list, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W182.7 — THE NBA TOTAL, REBUILT AS A MODEL (replaces 182.2; its terminal is free)

```
W182.7 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w182-7-nba-total", cd into it, then: python3 scripts/session_start.py W182.7
SUBJECT: The NBA total as its own model: possessions times points per possession
BACKLOG: S-07
BET TEST: none
PURPOSE: DEPTH D4 (NBA). 182.2 bent the leftover error of an old total with five straight lines and made it worse. That was a patch, and the window designed it. A totals desk builds the number: how many possessions tonight, how many points each is worth for these players against that defence. The window built the plainest version of that in 60 lines, with nobody's absence in it, and moving our total half way to it already beats what we ship: 18.403 against 18.479 on 3,642 games, -2.80 [-4.88, -0.79] squared points. Take it from a floor to a real total before February.
EXPERT: the head of NBA totals at a professional betting group; would reject a correction bolted onto somebody else's number, one scoring level for the whole season, an absence that changes points but not pace, and a total with no spread around it.
IF IT WORKS: the NBA board prices totals and team totals from this model behind a switch, and the same possessions feed the player price and the rest-of-game price, so one game stands behind all three. If the richer model does not beat the pilot: the pilot's version ships behind the switch, and the table says which piece failed and why.
METHODS: M2 (possessions, minutes, availability), M1 (shrinkage, the whole distribution), M10 (walk forward), M12 (live equals offline). Work as the leading expert in NBA totals.
CHAIN: load M2 > diagnose M3 > build M2 > calibrate M1 > judge M10
PILOT: possessions x efficiency, blended 18.403 against 18.479 shipped `12_EXPLORATORY/nba_total_182/pilot.py`
TRUTH: final totals checked against ESPN's scores, same day: 0 of 4855 differ
ASSETS: nba_game_price, nba_player_worth, nba_player_price
Inputs:
- `12_EXPLORATORY/nba_total_182/` (`pilot.py`, `README.md`). In git.
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz` (our total, four seasons) and `12_EXPLORATORY/nba_team_form/shift.csv.gz`. In git.
- NBA events with possessions: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021`, 10 minutes; look for a copy in the main project or Wave 181's worktree first.
- Kalshi's totals, 863 games: `12_EXPLORATORY/nba_182/totals_ruler.csv.gz` on branch `session/20261225T235705Z-w182-2-nba` (PR #947): `git fetch origin` and `git show origin/session/20261225T235705Z-w182-2-nba:12_EXPLORATORY/nba_182/totals_ruler.csv.gz`.
- `src/prediction_market_bot/nba_engine/who_plays.py`, `player_credit.py`, `prop_minutes.py`: tonight's minutes. Repo read; import, do not change.

Known limits: the judged seasons have been opened twice (182.2 and the pilot), so they are not fresh: every choice is made on 2021-22 and inside the fitting seasons, and the judged seasons are opened ONCE, at the end. The pilot runs 2.9 points high in 2022-23 and 1.7 in 2024-25: its scoring level is wrong. Injury reports start in 2022-23. The smallest gain 3,642 games can show is about 2.1 squared points. Referee crews did not help props (179.2).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M10, M12; the pilot's README.

1. Load and diagnose (~25 min). Expert sheet. Re-run the pilot: 18.403 and 18.479 must come back. Then split its misses: possessions or points per possession? By month, scoring level, absences, back-to-back, blowouts, overtime. The two largest causes decide the order of step 2.
2. Build, one layer at a time, each kept only if it helps on 2021-22 and inside the fitting seasons (~70 min):
   a. The scoring level: how fast the league's level moves, and why the pilot runs high.
   b. Points per possession from parts: rim, middle, three, free throws, second chances, turnovers, for this offence against that defence, luck taken out.
   c. Who plays: both numbers built from tonight's expected minutes, so a missing big man changes pace and offence and defence.
   d. Rest and travel, on pace and on points separately.
3. If a layer fails, say why from the diagnosis, change it once, and move on. One failed version is not the end of the block.
4. The spread (~20 min): how wide the total is for THIS game, overtime included. Chance of over at every half point from 200 to 250, against results.
5. Open the judged seasons once (~15 min): the full model, the pilot and today's total; squared error by date, 95%; from 1 February beside. Then distance to Kalshi by month.
6. Wire (~20 min): new switch `PM_NBA_TOTAL_V2` (new), OFF, byte-identical when off; ten games live against offline; peak memory. Add its row to the board (`ASSET_REGISTRY.toml`), then `python3 scripts/asset_board.py --write`.

The bar: clearly better than today's total on results, and the chance of over right within sampling error across the range. If time runs short: cut 2d, then travel.

Output: RESULT_W182_7.md, SPEC with the expert sheet, the diagnosis table, the model with tests, the board row.

Handoff (/session-end): misses split before and after, what each layer added, the judged number, distance to Kalshi by month, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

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

