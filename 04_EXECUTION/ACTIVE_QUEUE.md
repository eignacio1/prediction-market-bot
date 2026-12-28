# Active queue — the only prompt file to read

> **Wave 183 is landed (#961). No wave is out.**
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

## ▶ NOW — WAVE 184 · SW-12 · five blocks, 184.1-184.5: what we own goes to work

**What this wave is.** Wave 183 joined the parts and no decision changed: at a typical game line the best of the five arms still loses about 1.4 cents after costs, so every answer is "no bet". Two things change that: a better price, or a cheaper way in. We own pieces of both that are switched off or unread. This wave puts them to work, and first makes sure our records cannot be lost. No new building beyond what joins (DOCTRINE 7).

| Block | Link | Today, measured | After |
|---|---|---|---|
| 184.1 | **Back up:** the records every lesson comes from | 10 GB on one disk, no copy (GG-2197); an NBA alarm read the schedule it was checking | one ledger restored from a copy off the server and matched; alarms that do not share a source with what they watch |
| 184.2 | **Down:** what passed is switched on, together, old beside new | 7 of 19 proven gains running (the board said 9: two rows were misread, fixed); the rest have never been run together | one full slate a sport priced both ways by the server's own runner, one file that turns it on or back |
| 184.3 | **Across:** a cheaper way in | two of our own results disagree on resting bids: +1.6c a fill, and "not a reason to bet" | one answer for NBA props by offer and wait, and it is an arm the choices can pick |
| 184.4 | **Down:** what an NBA player does per minute | our player rate is his season so far; about half of the miss is shots going in, which nobody can price; the board's own player means are a separate, older number | how many shots he takes tonight, in the shared game's players, not only in a side price |
| 184.5 | **Across:** parlays | our own ticket price and the legs' market price were never compared on the same ticket; linked pairs on tickets people bought hit 4.2c more than our links say, on last season's games they do not | one NBA ticket priced three ways on the same games, and the reason for that gap |

**What it moves:** DEPTH (184.2, 184.4), EXECUTION (184.3), BREADTH (184.5), PLUMBING (184.1). **What it leaves out, on purpose:** results teaching every morning (the job works and waits for Earl's yes on `results_back_install`, no terminal needed); rules against code and December's open items (185 or a gap session); baseball.
**Pushback:** (1) 184.4 will not win back "80% of our prop miss". The window's own pilot shows about half of the per-minute miss is whether shots went in. (2) Against our own rate the window's recent-form pilot is not clear: -0.17 (error 0.14) on squared error of 51, so 184.4 has a stop point. (3) The window told Earl that pricing parlays from the legs' market prices cuts the miss from 11 cents to under 1. Those were different kinds of ticket (2.6% hitters against 37% hitters), so it is not shown; 184.5 tests it properly. (4) A better price is still not a winning bet. Each block says what would.
**Connector:** all five. At landing the window measures 184.2's switches on the server, turns them on beside the old price for one slate a sport, and shows Earl one real game a sport with every decision that changed. Until then none of this counts as finished.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-40.
**Earl's list:** EL-09 (parlays, 184.5), EL-10 (pipes feeding each other, all five), EL-12 (profit by kind of bet, 184.3).
**Audit:** read-only audit agent, 12-26, all five blocks: no reject of a subject, every block corrected. The one that mattered: 184.2 and 184.4 would have met their bars and changed nothing, because the server's runner never read the new switch file and the player work sat in a side price nothing reads. Also: 184.2 asked football and hockey for a smaller miss on lines their switches do not move; 184.3 could only be judged on NBA props; 184.5 would have trained our links on the tickets people chose to buy, and called football's links too strong when only the simulated ones are; 184.1 named a second hockey schedule that does not exist.
**Run by the window:** 183.1 NBA re-run, exact (-0.0559, -0.0112); 183.3's parlay file re-run, no difference; 183.5 re-run, same verdict to three decimals (.436, .399, .315); three pilots (`12_EXPLORATORY/connection_184/PILOTS.md`); answer keys: 0 of 4,855 NBA games, 0 of 15,552 team scores, 3 of 16,178 prop settlements differ.
**Already ours:** used: every switch in 184.2, `follow_game`, `S.shrunk_rate`, the star-out shares, `pairs.py` links, W122's and W173.4's post tables, the 1,011 cost lessons, `silent_arms.py`, `assert_ledger_invariants.py`. Not used, on purpose: `leaf_map.json` as proof (173.7), 183.5's structures (worse nights than `PM_SAME_GAME_DRAWS`; that switch cuts order stakes, is not a price, and is put to Earl by the window on its own), `nba_shot_matchup` (failed 182).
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
| 184.2 | new `deploy/board_switches_184.env`, `scripts/board_draws_produce.py`, `scripts/run_board_challenger.py`, `scripts/run_board_engines.py`, `src/prediction_market_bot/board_draws/producers.py`, new `12_EXPLORATORY/switch_on_184/` |
| 184.3 | `src/prediction_market_bot/decision_trees/arm_costs/`, `src/prediction_market_bot/decision_trees/placement_branch.py`, new `src/prediction_market_bot/decision_trees/lessons/resting.jsonl`, new `12_EXPLORATORY/resting_184/` |
| 184.4 | new `src/prediction_market_bot/nba_engine/shot_volume.py`, `src/prediction_market_bot/nba_engine/props_v2.py`, `src/prediction_market_bot/pregame_shadow/nba_engine_props_v2_forecaster.py`, the NBA player means in `src/prediction_market_bot/board_draws/box_sources.py` (184.2 reads that file, never edits it), new `12_EXPLORATORY/per_minute_184/` |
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

Known limits: GG-2197 (open), GG-2194 and GG-2195. The 12-26 fix covers a schedule that ends early; what remains is that `silent_arms.py` still loads the runner's own schedule. The server has 1 GB of memory and 77% of its disk used: an archive of everything will not fit beside the original. `data_offload.py` is a downloader, not a backup. Nothing is deleted, on the server or anywhere. GG-2161 (stale football quotes) and GG-187 (an old baseball formula the integrity check cannot use) are open and not touched.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M9, M12; GG-2197, GG-2194, GG-206 in GOVERNANCE_GAP_LOG.md; RESULT_W182_6 in `12_EXPLORATORY/server_room_182/`.

1. Expert sheet and SPEC (~20 min). Every folder under `exp_output/` and `logs/`, in three lists: cannot be made again (pre-game rows, order logs, books, frozen tests), can be fetched again, can be computed again. Only the first list must have a copy.
2. Where the copy lives (~20 min). Compare, at $0: a weekly pull to Earl's Mac, and files attached to our own private GitHub repository. For each: size limits read from the provider's own page, what happens when the Mac is asleep, who can read it, how a missed copy is noticed. The Mac is the likely answer: the other needs a write key on the server. Recommend one; the window puts it to Earl.
3. The copier (~45 min), new `scripts/ledger_copy.py`: streams one file at a time, compresses, writes a checksum and row count for each, only what changed since the last copy, memory under 100 MB, never deletes. Sealed frozen-test rows never go to a place terminals can read. No secrets: refuse any `.env`, key or token file, with a test.
4. The restore (~20 min). The same script restores one named ledger to a new folder and compares rows and checksum. Prove it on a made-up ledger; prepare box keys `ledger_copy_dry` and `ledger_copy_one` for the window. No install is run.
5. Alarms with their own eyes (~40 min). List every alarm, what it reads and what the job it watches reads; any shared source is a fault. Fix silent_arms with a second source: `data/reference/nba_schedule_2026_27.json` and `data/schedules/nfl_2026.json`. Hockey has none in the repo: add one from a source we already use, or name hockey as still blind. A new `tests/test_alarms_do_not_share_a_source.py` fails when a new alarm shares one.
6. The live books are checked (~15 min). `assert_ledger_invariants.py` covers only the old baseball books: add the NBA, NFL and NHL shadow ledgers, alarm only.

The bar: a made-up ledger restored on the Mac matches in rows and checksum (the real one, off the server, is the window's step before S-27 closes), the copier stays under 100 MB on a 1 GB made-up folder, and with December's broken NBA schedule replayed, the alarm fires. If time runs short: cut step 6.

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
PURPOSE: DEPTH D4 (NBA, NFL, NHL). Seven of nineteen proven gains are running. The rest each passed alone and sit off, and nobody has run them together: two that both fix the same miss could fix it twice. The server's morning run sets its switches in `run_board_engines.py` `step_env`, so a file nobody reads there changes nothing. Run them as one, find any that clash, and wire one file the server's own runner reads.
EXPERT: the release lead at a pricing desk; would reject ten changes switched on at once with no way to see which one moved the price, and a release with no way back.
IF IT WORKS: three sports price tonight's games with everything we have proven, beside the old price, and the new tree can lead the demo orders after one full slate. If two clash, the pair is named and the weaker one stays off.
DECIDES DIFFERENTLY: every NBA, NFL and NHL cell that reads the shared game, at T1 to T3; shown on one real game a sport, each price and each choice before and after.
TRAVELS: down to every game line, player and parlay in three sports · across: one switch file and one clash test for all sports · back up: each saved price names the switches it was built with, so a result finds its cause
ASSETS: nba_total, nba_players_follow_pace, nba_morning_price, nba_game_price, nfl_players_follow_team, nfl_own_centre, nhl_endgame, nhl_player_price, board_low_mem, line_choices_shared, player_parlay_choices_183
PILOT: none of these has been run together; alone, the NBA total misses by 18.312 against 18.479 (re-run by the window, `12_EXPLORATORY/nba_total_182/`)
CHAIN: load M1 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA margin and total checked against team box scores: 0 of 4,855 differ (window, `truth_games.py`); football 0 of 2,754 (Wave 183); hockey unchecked, step 2 checks it first
METHODS: M1 (calibration), M2 (engines), M9, M10. Work as the leading expert in release engineering for simulation pricing.
Inputs:
- `scripts/running_inventory.py`, `scripts/job_memory_fit.py`, `02_ARCHITECTURE_DESIGN/ASSET_BOARD.md`: what is on, off and why. Repo read.
- `scripts/board_draws_produce.py`, `scripts/run_board_challenger.py`, `src/prediction_market_bot/board_draws/`. Repo read.
- `12_EXPLORATORY/one_game_183/` (`one_game_nba.py`, `one_game_nfl.py`), `12_EXPLORATORY/nba_total_182/`, `12_EXPLORATORY/line_choices_183/`, `12_EXPLORATORY/player_choices_183/slate.py`, `12_EXPLORATORY/nhl_182/`, `12_EXPLORATORY/nba_181/`. In git.
- `deploy/cron.board_engines`, `scripts/run_board_engines.py`. Repo read. Raw NBA box files: `exp_output/NBA_EVENTS/raw/` in the main folder or an older worktree on this Mac.

Known limits: already on in `step_env`: `PM_NBA_WHO_PLAYS`, `PM_NBA_SEASON_SHIFTS`, `PM_NHL_TEAM_FORM`, and football's three. Approved and waiting for room: `PM_NHL_PLAYER_DRAWS`, `PM_NHL_PLAYER_USAGE`. Out of this bundle: `PM_NBA_PROPS_V2` (another runner), `PM_NFL_SEASON_STAKES` (its table is being rebuilt), `PM_SAME_GAME_DRAWS` (cuts order stakes). `PM_NBA_PACE_FOLLOW` does nothing unless `PM_NBA_TOTAL_V2` and `PM_NBA_WHO_PLAYS` are on. The server prices the NBA without an injury report, so `PM_NBA_WHO_PLAYS` has not been used on any live game; `PM_NBA_NO_REPORT_PRICE` is for exactly that case. Memory is measured on a Mac only: the window runs the server dry runs. GG-2201 (hockey and baseball players follow the game too much), GG-2202 and GG-2203 stay open and are not fixed here. `nfl_own_centre` is not proven: it is logged as a second price, never the price. The old tree keeps logging for the frozen tests. `running_inventory.py` is a list, not proof that anything runs: the window's server read decides.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9, M10; RESULT_W183_1.md; RESULT_W183_2.md; RESULT_W182_7.md; RESULT_W182_4 and RESULT_W182_6 in `12_EXPLORATORY/`; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). One table: every switch that is off with a passed result, what it changes, what it needs on first, what it could double-count with, what it costs in memory. Say for each: in, or out with the reason. Three pairs first: season shifts' form with `PM_NBA_TOTAL_V2` (both move the total); `PM_NBA_NO_REPORT_PRICE` with `PM_NBA_TOTAL_V2`; `PM_NHL_ENDGAME` with hockey player pairs, which are refused until measured on its draws.
2. Together (~50 min). Last season's held-out games: none on, all on, and the named pairs. Do not prove again what has a filed result. Score each switch only on what it moves: NBA margin and total and NBA and football player stats (squared error), hockey goal spreads and totals (log loss). A line a switch cannot move is written "unchanged", not a pass. One declared bundle a sport.
3. Old beside new (~40 min). A second produce and challenge pass writes the new price to its own root, stamped with its switches; the first pass is untouched, byte for byte. The choices (`PM_ONE_MACHINE`, `PM_ONE_MACHINE_PLAYERS`) read the second. Report seconds against the runner's 900-second limit: football alone took 574 to 704 on a Mac.
4. The switch file (~20 min). New `deploy/board_switches_184.env`, one bundle a sport, each line with its result file. `run_board_engines.py` reads it for the second pass only, behind a new switch `PM_BOARD_SECOND_PRICE`, OFF; a test proves the runner reads it. One line turns it all back.
5. The server's room (~20 min). Peak memory on the Mac for the full bundle a sport with `PM_BOARD_LOW_MEM` on; prepare box keys `bundle_nba_dry`, `bundle_nfl_dry`, `bundle_nhl_dry` with a 300 MB cap for the window.
6. One real game a sport (~25 min). Every line, player and choice, before and after, and which switch moved it.

The bar: in each sport the bundle beats none on, on at least one thing it moves, and is worse on none; the server's own runner writes both prices in a dry run; the old rows are byte-identical; and one game a sport lists every price and choice that changed. A sport that misses the bar ships the best smaller bundle and says so. If time runs short: cut hockey to the endgame alone.

Output: RESULT_W184_2.md, SPEC, the switch table, the bundle file, the dry-run keys, three games before and after, tests for "off is identical" and "every price names its switches".

Handoff (/session-end): the bundle a sport, miss before and after, clashes, choices that changed, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.3 — ACROSS: A CHEAPER WAY IN

```
W184.3 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-3-resting", cd into it, then: python3 scripts/session_start.py W184.3
SUBJECT: When waiting at a better price beats paying the ask, NBA props
BACKLOG: S-22
BET TEST: routing
PURPOSE: EXECUTION E2 (NBA props judged; game lines and the other sports borrow and are marked, never judged). Taking the ask costs 1.7 to 4.7 cents and the typical best arm is 1.4 cents short after that cost. So the cost is the difference between bet and no bet. Our own two results on waiting disagree: on NBA props a bid one cent inside, four hours out, made +1.6c a fill (0.2 to 3.1) over 862 games; 183.6 found 30-minute bids add .04 to .06c. They used different offers (one cent inside against joining the best price), waits and start hours. Settle it.
EXPERT: the head of market making at an electronic trading firm; would reject a fill counted when the price only touched, and an average that hides that the unfilled orders were the good ones.
IF IT WORKS: "no bet at the ask" becomes "rest a bid at this price, this long before the game" in the kinds of bet where it pays, and the choices can pick it. If it does not pay, waiting is closed as tested (parked for R&D) with the number of games a two-cent gain would have needed.
DECIDES DIFFERENTLY: the 12 NBA prop cells now at no bet because of cost; shown on one slate: which would rest a bid, where, and at what price.
TRAVELS: down to every arm that dies on cost · across: a kind with few games starts from its neighbour's · back up: each fill and miss updates the resting lesson of its kind
ASSETS: cost_in_choice, line_choices_shared, player_parlay_choices_183, order_permit
TRUTH: NBA prop settlements checked against box scores: 3 of 16,178 differ, all rebounds one apart (window, `truth_props.py`)
Power: the unit is the order, not the fill. All orders: +0.31c each, error 0.14; unders +0.80c, error 0.28; overs -0.18c, error 0.12 (auditor, from 182.1's file). That can show a gain of about 0.4c an order on all and 0.8c on unders. The whole season has been read, so this is a planned test on seen data: a pass goes to shadow, and only new games confirm it.
METHODS: M3 (execution), M4, M5 (orders we did not send), M10. Work as the leading expert in market microstructure.
Inputs:
- `12_EXPLORATORY/nba_props_tree_182/analyze.py` (`resting`), `build.py`, `quotes.json.gz`, `RESULT_W182_1.md`. In git. The one-minute prices: `exp_output/NBA_PROPS_W182_1/` in the Mac's main folder; if missing, only the one-hour wait from four hours out is scored, and the report says so.
- Prices and fills only, never `net` or `take_net`: `12_EXPLORATORY/posted_price/posts.parquet`, `12_EXPLORATORY/entry_policy/intents_scored.csv`, `12_EXPLORATORY/fills_back_183/RESULT_W183_6.md`, `src/prediction_market_bot/decision_trees/lessons/execution.jsonl`. In git.
- `src/prediction_market_bot/decision_trees/arm_costs/`, `placement_branch.py`, `src/prediction_market_bot/quant/money.py` (`fee_rate`, maker side). Repo read.

Known limits: the +1.6c was not planned in advance, sits on 2025-26 only, and the unfilled orders would have earned 3.9c: the fills are the worse ones. Under bets made +2.4c on 33% fills, over bets lost 3.0c on 6%: the side was seen after the fact. A trade through the price is already the worst place in line. NFL, NHL and game lines have no last-season fills with results here (W172.2: about 12,000 fills needed for one cent). Demo fills are not real fills and are never mixed in. H-EXEC-4's fill outcomes stay sealed: whether and when an order filled, never what it won. Fees come from `money.py` `fee_rate`; `kalshi_fees_w92.json` is dated and is not a source.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M5; RESULT_W182_1.md section 6; RESULT_W183_6.md; RESULT_W172_2 and RESULT_W173_4 where they exist; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~25 min). The two results side by side: price offered, hours out, wait, what counts as a fill, games. Rerun 182.1's number first and write whether it reproduces. Then declare the grid: a few waits, a few offers, a few start hours.
2. A fill that can be believed (~35 min). Filled only if a trade prints through the price, best and worst place in line both reported, the maker fee charged, the price move after the fill kept.
3. Judge once (~45 min). Whole games held out by date. Worth of an ORDER, not of a fill: fill chance times net, so an order that never fills is worth nothing. By kind of bet, side and price range, against taking the ask and against no bet.
4. What we do not get (~20 min). What the unfilled orders would have made, and whether taking the ask late rescues any of it after its cost.
5. Into the choice (~35 min). New `lessons/resting.jsonl` in the shared format (`*.jsonl` is ignored by git: `git add -f` that one file); behind a new switch `PM_RESTING_ARM`, OFF, a choice may answer "rest at this price" where the worst-place number is above zero. Off is byte-identical.
6. One slate (~20 min). Every market: its answer at the ask, and its answer when it may wait.

The bar: the worth of an order at worst place in line has a 90% lower bound above zero in at least one kind of NBA prop, after correcting for the kinds tried, and in both halves of the season on its own sign; and the older two numbers are explained by offer, wait and start hour or one is withdrawn. If time runs short: cut step 4's late rescue.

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
PURPOSE: DEPTH D1 (NBA). Eighty percent of our NBA player miss comes from what he does per minute, and our rate per minute is his season so far, with nothing about his last week. The shared game keeps its own older player means, and that is what the board's player cells, team totals and parlays read; the better player price (`PM_NBA_PROPS_V2`, OFF) reaches none of them (GG-2203). The window's pilot: about half of that miss is whether shots went in, which nobody can price. The other half is how many he takes, and that is where the work is.
EXPERT: the lead analyst of an NBA front office; would reject a hot-hand story told with makes, and a matchup effect found on ten games.
IF IT WORKS: points, assists and rebounds price off the shots and touches he should get tonight, and every parlay with him in it follows. If a source adds nothing, it is closed with its number, and that goes for PAM and Muse's files too.
DECIDES DIFFERENTLY: the 13 NBA player cells at T1 to T3 and every NBA parlay leg; shown on one real game, each player before and after.
TRAVELS: down to every NBA player, team-total and parlay price · across: the same split (tries, then makes) is written so football targets and hockey shots can use it · back up: each miss is filed as tries or makes, so we stop chasing luck
ASSETS: nba_player_price, nba_star_out_shares, nba_players_follow_game, nba_players_follow_pace
PILOT: last five games' shot volume at weight .30, squared miss on points 34.300 against 34.574, change -0.274 (se 0.049), against a plain season average with real minutes; against OUR rate on 2025-26, expected minutes, 51.126 to 50.953, -0.173 (se 0.139), not clear `12_EXPLORATORY/connection_184/pilot_rate.py`
CHAIN: load M2 > diagnose M2 > build M2 > calibrate M1 > judge M10
TRUTH: player points summed checked against team scores: 0 of 15,552 differ (window, `truth_games.py`)
METHODS: M1, M2 (player layers), M4, M10. Work as the leading expert in basketball player projection.
Inputs:
- `src/prediction_market_bot/nba_engine/props_v2.py` (`rate`, `usage`, `star_increment`), `follow_game.py`. Repo read.
- Box and play-by-play files 2021-22 to 2025-26: `exp_output/NBA_EVENTS/raw/` in an older worktree on this Mac (`w177-land-all` or the main folder); if missing, the session says so and uses the public files the loader in `12_EXPLORATORY/one_game_183/tables.py` expects.
- `12_EXPLORATORY/nba_props_tree_182/RESULT_W182_1.md` (where we miss), `12_EXPLORATORY/pam_nba_engine/`, `12_EXPLORATORY/nba_props_role/`, `12_EXPLORATORY/nba_lineups/`, `12_EXPLORATORY/muse_consumer_map/`. In git.

Known limits: GG-2192 (open until the window closes it): players follow the game's points since 12-25; do not add that effect again. GG-2203: the game and the player price keep two sets of minutes; use the player price's. The first pilot used a plain season average; the second (`12_EXPLORATORY/connection_184/pilot_rate_ours.py`) used ours and was not clear. Recent tries on threes were not clear in 182.1 either. Shot matchups already failed (Wave 182). Threes: accuracy is 58% of the miss. Playoff rows carry a large part of the gap and sit in one block of dates. Muse's archive is read only through files already in this repository: never clone it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W182_1.md sections 2 and 4; RESULT_W183_1.md; the W180.1 result for `props_v2`; `12_EXPLORATORY/connection_184/PILOTS.md`.

1. Expert sheet and SPEC (~20 min). Points, rebounds, assists, threes: split each miss into minutes, tries per minute, and makes. Say what share could ever be priced. That number is the ceiling, and the report leads with it.
2. Recent form in tries (~40 min). Last five and ten games' shot volume, assist chances where we have them, rebound chances; each pulled toward the season by its own games. Fit on 2021-24, read 2024-26, against `props_v2`'s own shrunk rate. If recent form is not clear of zero there, close it with its number and go to step 3; if step 3 adds nothing either, stop, write it up, and still do step 5 with the better player means we already own. Makes are never given recent form unless the data insists.
3. Tonight (~45 min). One at a time on top of step 2: opponent (tries allowed to his role), teammates in and out beyond the star rule, PAM's role, rest. Keep what still helps with the others in; list what did not.
4. The files nobody reads (~20 min). Muse's NBA tracking files in this repository: which could feed step 3, which are too thin, which have no use. One line each.
5. Reach the board (~45 min), new switch `PM_NBA_TRIES`, OFF. The player means `props_v2` already does better (points, rebounds, assists, and its minutes) plus whatever steps 2 and 3 kept go into the shared game's roster, before `follow_game`, and into the prop price: both places. Off is byte-identical. Test it as the model change it is: the game's margin and total must not get worse, and pace is not counted twice. If the shared game cannot take it, the handoff says "not finished: reaches one switched-off price".
6. Against the market (~20 min). On 182.1's quotes: our distance to Kalshi before and after, tight quotes apart. Reported, not the verdict. One real game, every player before and after.

The bar: on the reading seasons the shared game's own player means miss by less on points and on at least one of rebounds or assists, interval clear of zero, with our expected minutes; no stat, margin or total gets worse; and one real game shows the player cells and a parlay moving. If time runs short: cut step 4, then rest from step 3.

Output: RESULT_W184_4.md, SPEC, the ceiling table, new `shot_volume.py` with tests, the switch (OFF), one game before and after.

Handoff (/session-end): the ceiling, what was kept and what was not, error before and after by stat, distance to Kalshi, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W184.5 — ACROSS: PARLAYS, PRICED FROM THEIR LEGS, BOTH SIDES

```
W184.5 - BREADTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w184-5-parlays", cd into it, then: python3 scripts/session_start.py W184.5
SUBJECT: One parlay ticket priced both ways, and why real tickets disagree with our links
BACKLOG: S-25
BET TEST: routing
PURPOSE: BREADTH B4 (NBA judged; NFL and NHL links checked on results only). Our parlay price said 26% on tickets that hit 37% of the time. The legs' market prices looked far better, but on different tickets: long ones that hit 2.6%. No ticket has ever been priced both ways. And on tickets people bought, two linked legs from one game hit together 4.2c (1.5 to 6.9) more often than our linked price says, while on last season's games the same links fit (W181.6). One of those is telling us about the game and the other about who buys. Pot of gold needs both answers: when a longshot is worth buying, and when a ticket is worth selling.
EXPERT: the head of same-game parlay pricing at a sportsbook; would reject a joint price tested only on ten-leg tickets, and links fitted on the tickets people chose to buy.
IF IT WORKS: each ticket is priced from its legs with links that hold on whole seasons, and buy, sell or pass follows for either side. If the legs' prices are no better on the same tickets, 183.3's switch stays off and the reason is written.
DECIDES DIFFERENTLY: the NBA parlay cell and its pot-of-gold arm, football and hockey through the shared links: which tickets we would buy, sell or pass, before and after; shown on one night.
TRAVELS: down to every parlay cell and the pot-of-gold arm · across: one way to build a ticket for three sports, links shared where a sport has few games · back up: each settled ticket says whether the legs or the links were wrong
ASSETS: parlay_pairs, parlay_log, player_parlay_choices_183, nba_players_follow_game
TRUTH: NBA prop legs checked against box scores: 3 of 16,178 differ (window, `truth_props.py`)
Power: 2,277 linked pairs gave an interval 5.4c wide; short tickets built from last season's legs give thousands, but nights are the unit. State what 2 and 3 legs can each see before scoring.
METHODS: M1, M4 (pooling), M6 (correlated outcomes), M10. Work as the leading expert in correlated-event pricing.
Inputs:
- `12_EXPLORATORY/player_choices_183/parlay_gap.py`, `parlay_gap.json`, `RESULT_W183_3.md`; `12_EXPLORATORY/pot_of_gold/`. In git.
- `src/prediction_market_bot/board_draws/pairs.py` (`LINKS`, `matrix`), `price.py`, `store.py`; `scripts/run_parlay_log.py`, `scripts/combo_rfq_demo.py`. Repo read.
- Last season's legs with prices and results: `12_EXPLORATORY/nba_props_tree_182/quotes.json.gz`, `12_EXPLORATORY/line_choices_183/rows.csv.gz`, `12_EXPLORATORY/sgp_correlation/w114_joint_rows.csv.gz` (59,014 leg pairs with our joint price and the result; an older engine's own lines, not Kalshi's), `12_EXPLORATORY/sgp_correlation/w114_joint_combo3.csv.gz`. In git.

Known limits: the 125 tickets kept no leg list, so they cannot be priced again; 112 of them were a fixed demo 45/55. Public tickets are 8 legs or more. A link measured on tickets people bought may only say which pairs people like to buy: the size must come from last season's games, and the tickets only check it. Two teammates' points: 7.1c gap, and our link recovers none of it. The simulated game's football receiver pairs are far too strong (GG-2189); the measured links in `pairs.py` are not. `price()` answers "unproven" for three NBA legs: that changes only if three legs pass here. Football has no past season of prop quotes with results. GG-2174: no official injury reports for January to April 2026, so who was out is thin there. `run_parlay_log.py` says its own fee for tickets is NOT verified for combos: use it, and say so. Nothing is fitted on games from 11-01 on.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M4, M6; RESULT_W183_3.md; the W181 parlay-pairs result; W110's same-game correlation; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). What a fair ticket price is, what a buyer pays over it, and the three ways ours can be wrong: a leg, a link, or the way they are multiplied.
2. The same tickets, both ways (~45 min). Build 2 and 3 leg tickets from last season's NBA props and lines (same game and across games, chosen by a fixed rule, not by result), priced 15 to 60 cents. Each priced three ways: multiplied market legs, market legs with links, our own simulated game. Miss of each on the same tickets.
3. The links (~40 min). First explain why W181.6's measured link for two teammates' points is near zero while tickets show 7c: the legs' own prices, which sides people choose, or the same players repeated. Refit only if last season's own quoted legs show the gap. The public tickets are read once and explained, never fitted to.
4. Both sides (~25 min). With the better price: what buying and selling each kind returned after fees against prices tickets really traded at. Longshots apart: that is the pot-of-gold arm, scored, not assumed.
5. Keep the legs (~20 min). From now on every ticket we price or quote saves its legs, each leg's market price, both ticket prices and the result, in `run_parlay_log.py`, behind its existing install. Memory measured.
6. Into the choice (~20 min). The better price behind a new switch `PM_PARLAY_LINKS_V2`, OFF; one night of tickets: buy, sell or pass, before and after.

The bar: on the same held-out tickets, the chosen price misses by less than our simulated-game price and less than plain multiplying, by night, for 2 legs, and 3 legs reported beside it; and the 4.2c on public tickets has a named cause. If time runs short: cut football and hockey from step 3.

Output: RESULT_W184_5.md, SPEC, the same-ticket table, the links before and after, buy and sell results with longshots apart, the log with its legs, one night.

Handoff (/session-end): miss of the three prices on the same tickets, what was wrong with the links, buy and sell by kind, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

## ✅ Wave 183, closed 2026-12-26 (landed as #961; every switch off; **no decision changed**)

| Block | Came back | Re-run by the window |
|---|---|---|
| 183.1 Down | NBA points and rebounds, football rushing, passing yards and passing touchdowns more accurate held out | file read only |
| 183.2 Game lines | 33 cells have shared choices; 0 of 200 answer to our price; NBA and football all "no bet" | picks counted, yes |
| 183.3 Props, parlays | 24 cells have choices, none picks a bet; parlays priced from the legs' market prices are close, ours was 11 cents low | file read only |
| 183.4 Results | 4,787 rows settled. First server run crashed, fixed by the window, then 104 lessons from 9 games | run on the server, yes |
| 183.5 One budget | Bar missed: worse on bad nights than today | file read only |
| 183.6 Costs | 1,011 cost and fill lessons; nothing live reads them | loads, yes |

**What it means:** the pipes fit. At the typical choice the best arm loses about 1.4 cents after costs, so better joining alone moves nothing: price and cost of entry are next.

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

