# Active queue — the only prompt file to read

> **Wave 181 is out (SW-12, 2026-12-25): six blocks below, 181.1-181.6. Wave 180 is landed (#937). Waiting on Earl: the switch list in "Needs your decision".**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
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

| Part of the project | Now (12-25, after Wave 180) | What SW-12 does with it | Last wave that moved it |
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

## ▶ NOW — WAVE 181 · SW-12 · eight blocks, 181.1-181.8 (181.7 and 181.8 added 12-25 on Earl's 11:14 PT ask)

> Operator, 12-25 02:51 PT: "hopefully you actually make a perfect wave next."

**What this wave is.** Three sports in season get their biggest known miss fixed, and three things that sit between a better price and a bet get built. Half models, half the machine around them.

**Where our prices come from today (every running path opened, 12-25), and how far off they are.**

| Sport | Game price | Player price |
|---|---|---|
| NBA | EXP-038 (a plain team model) and the engine v1 to v3 (frozen tests); the board engine. Its better price (who plays, form, stakes) is switched on since 12-25, **but no game has used it yet: both daily runs come before the first injury report, and without one the code falls back to the old price** (server read 14:46Z, 5 of 5 games). When it is used: 3.78 points from Kalshi, 3.47 with player worth (weight 0), both measured with the injury report an hour before tip; the morning board is not measured | EXP-047 and three versions of it (frozen); the new price is built and off: 12.4c to 10.0c from Kalshi |
| NFL | EXP-037 and its quarterback version: margin misses by 13.07. The board copies the market's line. New rating 12.73, off; the closing line 12.41 | the board simulation; better usage model and margins built and off |
| NHL | EXP-036 (frozen, T1 to T3) and the board engine: .354 goals from Kalshi, winners level | goals level with Kalshi, points 3.4c away; no player row is written yet |
| MLB | frozen for the 2027 test; a second price is built. Idle until March | same simulation; hitters about 1 point too high |

| Block | Subject | The miss or the hole, measured | What the bot can do after |
|---|---|---|---|
| 181.1 | NBA, February to April | the better price is on and never used (0 of 5 games today); the gap to Kalshi is 2.6 points in December and 4.9 in April; four hours before tip 176 of 579 prop quotes got no price in a replay | price the second half of the season, and every prop it is shown |
| 181.2 | NFL quarterbacks | in games where another passer started we miss by 14.84 and the close by 13.90; otherwise level; passing yards never improved | move the line, the game and the props together when the passer changes |
| 181.3 | NHL players and shape | stars too low (McDavid 9c on average over his points quotes), rookies unknown, two legs cannot be priced together | the sport closest to Kalshi is priced for players and pairs |
| 181.4 | Compound splits | Earl's vision since day one; the combination was never tested against its own single facts | the tree gets its second layer from facts that held up, or we know they do not |
| 181.5 | The last hour before the start | the new board never looks after 6:30 AM; 17 of its cells cannot log | every market is priced again 4 to 8 hours out and in the last hour, on the memory we have |
| 181.6 | Parlays, two to four legs | 1,606 same-game parlays in our sample; the top pair (two touchdown scorers) has no measured price | one price for the parlays people buy |
| 181.7 | The news, every sport | 0 of 5 NBA and 0 of 11 hockey games had any injury news on the server on 12-25; with lineups wired in by hand, 4 of 4 NBA games moved, one by 4.9 points | every price knows who plays, with a time on it and an alarm |
| 181.8 | MLB before the lineup is posted | the price reads the lineup that was played, so it cannot price a future game; hitters about 1 point too high | a morning baseball price, ready for March |

**What it moves:** DEPTH engines (181.1 to 181.3), DEPTH factors and the tree (181.4), BREADTH and RUNNING (181.5), pot of gold (181.6). **What it leaves out, on purpose:** new order paths (no leaf has earned one), in-game bets (EL-07; the server has no memory for them in game hours yet), any test of betting our price against Kalshi: on 896 NBA games our disagreements were worth 7 cents on the dollar, not different from nothing (t 0.45).
**Pushback:** (1) 181.4 is the riskiest: earlier matchup ideas failed. Those tested one fact family at a time (16,762 and 18,409 player games) or cut small samples of bets. This one asks whether facts TOGETHER say more than the same facts one by one. A clean no stops us building branches; it closes only effects as large as the block can see. (2) If a terminal is short, skip 181.6: the props under those parlays are still improving. (3) 181.5 adds nothing to the server by itself; it hands the window a tested runner and its memory cost.
**Connector:** the window: the switch list, 181.2's number into the server's weekly file, 181.5's run times after the memory read.
**Directives:** D-01, D-04, D-06, D-07, D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-04 (compound splits, SHRUNK, 181.4), EL-06 (PAM in every sport, SHRUNK, 181.4), EL-09 (parlays, SHRUNK, 181.6), EL-10 (pipes feeding each other, SHRUNK, 181.4, 181.5), EL-11 (181.1 to 181.3). Not moved: EL-03, EL-05, EL-07, EL-08 (the Syndicate32 teardown is mine and not started).
**Audit:** read-only audit agent, 12-25, all six blocks and the main numbers, two passes. Found and fixed: three blocks could have moved live prices on merge (new rule above, new switches); the reason given for 181.4 was false (earlier tries were not small) and its rebuild was larger than written; 181.2's bar could not be reached on 147 games; a replay number was called live; the last-hour claim ignored the old models; parlay files belonged to a running job. Reproduced: the NBA gap by month, 3.78 and 3.47, t 0.45, .6796 and .6819, 12.4c to 10.0c, the main parlay counts. 181.7 and 181.8 (added 12-25 11:14 PT): one pass, a dozen corrections: football's reader and the goalie probe already existed, the alarm could not have fired in time, the schedule would have gone live on merge, Kalshi's rule for a hitter who sits was wrong. Not checked: the caches on the Mac, the server, build times.
**Already ours:** used: Wave 180's models and tables, the board's saved draws and its one decision path, `run_nba_late_reprice.py`, the W161 and W166 parlay work, 13,877 public parlays, the PAM files, October's quarterback features. Not used, on purpose: `leaf_map.json` as proof of anything (173.7), the reason score (177.2), selling long parlays (171.2), demo quotes as prices (169.1).

**Pillars:** DEPTH (181.1, 181.2, 181.3, 181.4) · BREADTH (181.5, 181.6). No PLUMBING block.

**Dependencies:** none. Every block starts now and needs nothing from another.

**Rules for all eight.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed with its number. Everything ships OFF or logging only: no install, no order, Kelly 0. A pre-registration is a DRAFT.
**Nothing live moves when you merge.** A file that a running job reads (code, weights or data) changes only behind a new switch, default OFF, with a test that OFF is byte-identical. Five blocks touch such files: 181.1, 181.2, 181.3, 181.5, 181.7.
**A number about our own system names the path it was measured on.** Re-measure the block's lead number first. If it does not reproduce, say so in the first line of the result and work from what you found.
**Two rulers for a price.** (1) Results: the pass rule. (2) Kalshi's last pre-game price: reported beside it, before and after, never the verdict and never an input. Fit on earlier dates, grade on later ones.
**Work fast without cutting corners:** SPEC first, then independent pulls and fits as parallel processes, one process writing each file; 50 games before 5,000; saved files before any pull. Wave 180's worktrees may still be on this Mac with their caches: read them, never write in them.

**Seals.** No final score, settled result or market outcome of a game on or after 2026-11-01 is used to fit, choose or judge anything. Prices from after that date may be used as the sharp ruler. This season's box scores may be read as INPUTS to a live function. Frozen tests, their order logs, EXP-037, EXP-044c, EXP-045, EXP-047 and its versions, EXP-NBAPROPS-002, H-DEPTH-PAM-5's table, EXP-MLBENGINE-SPLIT-2027, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`: your own rows only, beside the closest existing row. `box_sources.py` and `producers.py`: 181.1 the NBA part, 181.2 the NFL part, 181.3 the NHL part. Commit every file your tests read (`git check-ignore -v <file>`). If you change a shared function, run its other callers, not their mocks. A gap number is taken live from the log at the moment you write it. `tests/test_generate_project_state.py` may time out on this Mac (GG-2186): not yours.

| Block | Owns |
|---|---|
| 181.1 | `src/prediction_market_bot/nba_engine/player_credit.py`, `props_v2.py`, `prop_minutes.py`, `season_shifts.py`, `season_stakes.py`, `team_form.py`, `src/prediction_market_bot/pregame_shadow/nba_engine_props_v2_forecaster.py`, `scripts/run_nba_engine_props_shadow.py` (the v2 section), `data/reference/nba_player_credit_2025_26.json`, `nba_props_v2_2025_26.json`, `src/prediction_market_bot/nba_engine/who_plays.py` (add only), `src/prediction_market_bot/decision_trees/logging_switches.py` (one key) and the key list in `tests/test_w142_2_nba_pam_inputs.py`, new `12_EXPLORATORY/nba_181/`. Not `season_shift_weights.json`: it is live, the window edits it |
| 181.2 | `src/prediction_market_bot/nfl_engine/game_rating.py`, `draws_adapter.py`, `v3_players.py`, `player_usage.py`, `data/reference/nfl_game_ratings.json`, new `src/prediction_market_bot/nfl_engine/passer.py`, new `12_EXPLORATORY/nfl_passer_181/` |
| 181.3 | `src/prediction_market_bot/nhl_engine/player_usage_nhl.py`, `player_layer_v1.py`, `board_draws_v1.py`, `goals.py`, `src/prediction_market_bot/board_draws/price.py` (`refused_together` and its one call in `price_joint`), `tests/test_w175_2_nhl_player_combo_guard.py`, new `12_EXPLORATORY/nhl_181/` |
| 181.4 | new `src/prediction_market_bot/decision_trees/compound.py`, new `12_EXPLORATORY/compound_181/` |
| 181.5 | `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `scripts/run_nba_late_reprice.py`, `src/prediction_market_bot/board_draws/challenger.py`, new `scripts/run_board_near_start.py`, new `12_EXPLORATORY/near_start_181/` |
| 181.6 | `scripts/run_pot_of_gold.py`, new `src/prediction_market_bot/board_draws/pairs.py`, new `12_EXPLORATORY/parlay_181/` |
| 181.7 | `src/prediction_market_bot/archive_intake/snapshots.py`, `src/prediction_market_bot/nhl_engine/who_plays_nhl.py`, `src/prediction_market_bot/nba_engine/availability.py`, `.github/workflows/muse_live_refresh.yml`, `scripts/muse_check.py`, `scripts/muse_freshness.py`, `scripts/muse_snapshot_vendor.py`, `tests/test_w160_6_muse_live.py`, new `12_EXPLORATORY/news_181/` |
| 181.8 | new `src/prediction_market_bot/mlb_engine/expected_lineup.py`, new `src/prediction_market_bot/mlb_engine/pa_rates_v2.py`, `scripts/run_mlb_challenger_2027.py`, new `12_EXPLORATORY/mlb_181/` |

---

### W181.1 — NBA: FEBRUARY TO APRIL, AND EVERY PROP WE ARE SHOWN

```
W181.1 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-1-nba", cd into it, then: python3 scripts/session_start.py W181.1
SUBJECT: NBA price, second half of the season
BET TEST: none
PURPOSE: DEPTH D4 (NBA). Our NBA game price is 2.6 points from Kalshi's in December and 4.9 in April. From February teams rest starters, shut players down and stop trying, and that is five weeks away. And on the server the better price is switched on but has not priced one game: with no injury report yet, `box_sources.py` (`_who_plays` returns None) drops form and stakes too. The new player price is our best model, and in a replay of 50 games four hours before tip the live code could not price 176 of 579 quotes. Fix both before February.
EXPERT: the person who prices NBA games in March at a professional betting group; would reject a model that treats a March game like a November one, and a price that is missing whenever the report is late.
IF IT WORKS: the game price holds its December accuracy through April, and every prop quote gets a price or a written reason. If the late-season piece does not help results: it stays out, the table of what Kalshi moves on is the result, and the live fixes still ship.
METHODS: M2 (minutes, player worth, late-season behaviour), M3 (gap to the market), M10 (walk forward), M12 (live equals offline). Work as the leading expert in NBA ratings.
Inputs:
- `12_EXPLORATORY/nba_180/` (`RESULT_W180_1.md`, `team_games.csv.gz`: 4,855 games with our price and Kalshi's for 896, `team.py`, `props.py`, `parity.py`, `PARITY.json`). In git.
- `12_EXPLORATORY/wave181_leads/LEADS.md` (gap by month, size of disagreement). In git.
- `12_EXPLORATORY/nba_joined_run/README.md` (from February the engine stops recognising the teams), `12_EXPLORATORY/nba_season_shifts/JOINT_FIT.md`. In git.
- `12_EXPLORATORY/nba_props_179/quotes.json.gz` (1,464 Kalshi prop quotes, 2025-26). In git.
- NBA event store: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021` (about 10 minutes); look for a copy in the main project or the w180-1 worktree first. Start it in minute one.

Known limits: form, stakes and back-to-back already pass (179.1) and are on; player worth pointed the right way in all four seasons and is not proven (-0.54 [-1.13, +0.04]). A crude "bottom eight" flag was real lately and did not hold (JOINT_FIT.md). 2025-26 has been read many times: it cannot prove anything alone. Betting our disagreements is closed for now (t 0.45 on 896 games): do not test a bet. The frozen props streams are not touched.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M3, M10, M12; RESULT_W180_1.md; `nba_joined_run/README.md`.

1. Expert sheet and SPEC (~15 min). Reproduce the gap by month from `team_games.csv.gz`.
1b. A price before the report (~25 min, first code of the block). In `box_sources.py` and `who_plays.py`: with no report, price from the season's rotation with nobody ruled out, form, stakes and back-to-back applied, and the row says NO_REPORT_YET. New switch `PM_NBA_NO_REPORT_PRICE` (new), OFF, byte-identical when off. Judge that morning price on 2022-23 to 2024-25 against the old one: if it is worse, say so and keep the fallback. A test with an empty report folder must fail on today's code.
2. What does Kalshi know in March? (~25 min). For the 300 biggest gaps: who sat, who came back, minutes against his season average, days since the team was eliminated or locked in, trades. Rank the causes by how many of the points each one carries. Is it known before the game, and where?
3. Late-season minutes (~35 min). One piece in the shared minutes function: starters' minutes and chance of sitting by month, standing, lead and back-to-back, learned from earlier seasons and shrunk hard. It moves the team price through player worth and the props through minutes.
4. Judge once (~25 min). Leave one season out over 2022-23 to 2025-26, all games and games from February on: squared margin error with form, stakes, back-to-back, player worth and the new piece refitted together, against what runs today, 95% by date. Print the smallest gain you can see first. Then distance to Kalshi by month. Report what the new late-season piece adds on its own: most of the detectable gain is player worth's (the window's estimate: 0.75 squared points is the smallest visible on all games, 1.25 on those from February).
5. Every quote gets a price (~35 min). The 176 in `PARITY.json`: 120 had no report, lineup or tip yet (use the season rotation and say so on the row), 20 were names that did not match, 3 were listed out; 33 are an old ticker format that ended in January and stay out of the count. Name matching, trades and play probability live in `who_plays.py`, which is live: add beside it, change nothing it returns today. Players traded are not listed for the new team until a box shows them: fix that too. Then isolate why the live player side drifts from the offline one (up to 8c).
6. Wire (~10 min). `PM_NBA_SEASON_SHIFTS` is ON on the server: the new minutes piece gets its own switch `PM_NBA_LATE_SEASON` (new), OFF, and the refitted weights are printed in the result for the window to apply. Props stay behind `PM_NBA_PROPS_V2`.

The bar: the refitted price beats today's on results with the interval clear, or games from February on do; at least 95% of the 546 quotes in today's ticker format get a price in the replay; live within 2c of offline on 95% of them.
If time runs short: cut step 3 and refit only what exists; never step 1b or step 5. Threes wait for a later wave.

Output: RESULT_W181_1.md, SPEC, the table of causes, the refitted weights, the live fixes with tests.

Handoff (/session-end): gap to Kalshi by month before and after, quotes priced before and after, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.2 — FOOTBALL: THE QUARTERBACK, EVERYWHERE HE MATTERS

```
W181.2 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-2-nfl-passer", cd into it, then: python3 scripts/session_start.py W181.2
SUBJECT: NFL quarterback
BET TEST: none
PURPOSE: DEPTH D4 (NFL). With the same quarterbacks as last week our football rating is level with the closing line (12.07 against 11.96). In the 147 games where either team started a different passer than in its last game, we miss by 14.84 and the close by 13.90. We name the wrong starter 12% of the time. Passing yards are the one player number Waves 179 and 180 did not improve. It is one man in three places: who starts, what he is worth, what he throws. The playoffs are about three weeks away.
EXPERT: the person who sets quarterback adjustments at a sharp bookmaker; would reject a backup priced as an average passer, a returning starter missed because he sat last week, and a passer who moves the spread and not his receivers.
IF IT WORKS: a quarterback change moves our spread, the simulated game, his yards and his receivers together, before the playoffs. If a piece does not help results: it stays out, and the ten changes we got most wrong are written up with what the market saw.
METHODS: M2 (shrinkage with the right prior; volume, then rate), M1, M6 (one simulation), M10. Work as the leading expert in quarterback valuation.
Inputs:
- `12_EXPLORATORY/nfl_rating_180/` (`RESULT_W180_2.md`, `judge_games.csv`: 678 games, `qb_table.md`, `close_knows.md`, `build.py`, `analyze.py`). In git.
- `12_EXPLORATORY/nfl_sim_180/` (`RESULT_W180_3.md`: what the quarterback rebuild needs; `judge_players.py`, `build_table.py`) and `12_EXPLORATORY/nfl_player_179/` (`study.py`, `yardstick_rows.csv.gz`). In git.
- `src/prediction_market_bot/c1_signal_ingestion/nfl_qb_features.py` (EXP-037's projected starter; import only). Repo read.
- nflverse, github.com/nflverse/nflverse-data/releases/download/: `pbp/play_by_play_<year>.csv.gz` 2016 to 2026, `injuries/injuries_<year>.csv`, `snap_counts/snap_counts_<year>.csv`, `depth_charts/`, `players/`. About 250 MB. Save outside git.

Known limits: the 147 games are marked by who really started, after the fact; only some were known the day before: split them and report the known ones on their own. 147 games can only show a very large gain (the whole gap to the close is 27 squared points; the smallest visible is of that order). 2024 to October 2026 was already judged once in 180.2: say so. The market's line is never an input to the rating. W85 closed adding our factors on top of the market's price. In the board's draws a quarterback and his receiver move together too much (.41 to .50, against .36 in life; measured in 180.3 on `draws_adapter`'s draws). Passer changes are partly a news race: count how many were known the day before. EXP-037, EXP-045 and EXP-NFLINPLAY-004 are frozen.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6, M10; RESULT_W180_2.md; RESULT_W180_3.md.

1. Expert sheet and SPEC (~15 min). Reproduce 14.84 against 13.90 and 12.07 against 11.96 from `judge_games.csv`.
2. Who starts (~30 min). Chance of starting for each passer: report status, practice days, last week, depth chart, a starter coming back, a team with nothing to play for. Graded on 2024 to October 2026 against today's rule (12.2% wrong).
3. What he is worth (~35 min). Own value by dropback, with a prior by draft round, age and experience; a backup's prior is what backups really did. The team without its starter also changes how it plays: runs, sacks, tempo.
4. What he throws (~40 min). Attempts from the game's shape, his yards an attempt, sacks and scrambles, opponent, shared out to his receivers so the link comes out near .36.
5. Judge once (~25 min). Fit to 2021, choose on 2022 and 2023, judge 2024 to October 2026. Margin on games with a change, and on all games, against 180.2's rating, 95% by week. Passing yards, attempts and receiving yards against today's simulated game. Distance to the close beside it.
6. Our own game (~20 min). Price the simulated game twice: centred on the market as now, and centred on OUR margin and total. Print both per market for the coming slate, so we can see where we truly differ. Written to the block's own sheet: no ledger field (`challenger.py` belongs to 181.5), no centre changes.
7. Wire (~10 min). `passer.py`, behind `PM_NFL_GAME_RATING` and `PM_NFL_PLAYER_USAGE`. Rebuild the ratings file for the next week. One command does the weekly rebuild. Print the coming slate.

The bar, two halves reported separately. Rating: the starter named wrong clearly less often than 12.2%, and margin error over all games no worse; the 147 are reported, not a pass. Player: passing yards clearly better in the simulated game with receiving yards no worse.
If time runs short: cut step 6.

Output: RESULT_W181_2.md, SPEC, the starter table, the passer sheet, `passer.py` with tests, the slate.

Handoff (/session-end): the miss with and without a change before and after, starters named right before and after, passing yards before and after, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.3 — HOCKEY: FINISH THE SPORT WE ARE CLOSEST ON

```
W181.3 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-3-nhl", cd into it, then: python3 scripts/session_start.py W181.3
SUBJECT: NHL players and the shape of the game
BET TEST: none
PURPOSE: DEPTH D4 (NHL). Hockey is where we stand level with Kalshi: winners (.6796 against .6819) and goalscorers. Points are still 3.4c away, and the misses are of a few kinds: the biggest stars are too low (McDavid 9c low on average over his points quotes), rookies and call-ups are priced as nobody, and a new power-play role takes games to show. And two hockey legs cannot be priced together because goals and teammates move the wrong way in our draws (GG-2155).
EXPERT: the head of hockey pricing at a professional betting group; would reject McDavid shrunk to the average centre, a rookie with no prior, and home and away goals that rise together.
IF IT WORKS: hockey points come level with Kalshi like goals did, and pairs of hockey legs can be priced: `price.py`'s `refused_together` refuses them today, and you lift it only for the pairs that pass, and only when the draws carry the new shape's model id. If stars or rookies do not improve results: they stay as they are, and the shape fix ships alone.
METHODS: M2 (shrinkage that lets the best stand out; priors for new players), M6 (joint shape), M1, M10. Work as the leading expert in hockey projection.
Inputs:
- `12_EXPLORATORY/nhl_player_180/` (`RESULT_W180_5.md`, `YARDSTICK.md`, `build.py`, `inputs.py`, `fit.py`, `evaluate.py`, `ruler.py`, `score.py`). In git; its header says how to re-run it.
- `12_EXPLORATORY/joint_structure/atlas_nhl.py`, `fit_nhl.py`, `result_atlas_nhl_all_base.json` and GG-2155 in the gap log. In git.
- `src/prediction_market_bot/nhl_engine/` (`goals.py`, `board_draws_v1.py`, `player_usage_nhl.py`, `player_layer_v1.py`). Repo read.
- The NHL store and shift files 180.5 used (its worktree or `build.py`'s header); draft position, birth date and position from the public NHL API, 0.5 s between calls.

Known limits: linemates added nothing (180.5): do not repeat. 2025-26 has been read twice. No free source of tonight's lines is held: use the last games' shifts, and say how stale that is. The store on the Mac has about five games after 11-01: count what the server's live inputs hold before blaming the model for November. Results before 11-01 only. The game model itself (form, absences) is on since 12-25 and is not refitted here; `goals.py` changes keep every team's goal average exactly.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6, M10; RESULT_W180_5.md; GG-2155.

1. Expert sheet and SPEC (~15 min). Reproduce the star shortfall (first line forwards .771 expected against .871 in `YARDSTICK.md`; that is the layer BEFORE 180.5, so measure it first on what ships, `role_alone`) and the points lean.
2. Stars (~30 min). Shrink by how much a player has proven, several seasons weighted by age, not one strength for everyone. Check the top 30, the middle and the bottom each on their own.
3. New players (~25 min). A prior from draft position, age and position for anyone under 40 games; a call-up's likely minutes. How many quotes does this touch?
4. Role changes (~20 min). How fast should a new power-play or first-line role count? Fit it on shifts: one game, two, five.
5. The shape (~40 min). Home and away goals slightly against each other, periods linked the way they are, teammates' points together: match the measured links on a season held out, every single price unchanged. This closes GG-2155 or says why not.
6. Judge once (~20 min). Goals, assists, points, two or more points: log loss on 2025-26 and October 2026 against 180.5's version, 90% by game, corrected together. Then distance to Kalshi, and the five biggest misses.
7. Wire (~10 min). Players behind `PM_NHL_PLAYER_USAGE`. The shape behind its own switch `PM_NHL_SHAPE_V2` (new), OFF: the live board calls `goals.simulate` every day. New model id for each. Peak memory of a full slate: the server allows 300 MB, and the facts step may use 200.

The bar: points and two or more points clearly better, goals no worse; or the links inside their measured range on the held-out season with every single price unchanged. Report the two separately.
If time runs short: cut step 4.

Output: RESULT_W181_3.md, SPEC, the star and rookie tables, the shape fix with tests, one slate sheet.

Handoff (/session-end): points gap to Kalshi before and after, stars before and after, which pairs can now be priced, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.4 — COMPOUND SPLITS: DOES THE COMBINATION TELL US SOMETHING?

```
W181.4 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-4-compound", cd into it, then: python3 scripts/session_start.py W181.4
SUBJECT: Compound splits, all sports
BET TEST: routing - it decides which facts may become branches of the tree; no price is bet
PURPOSE: DEPTH D5 (applied) and EL-04. Earl has asked since November for branches that feed each other: this kind of player, against this kind of defence, with that teammate out, on this much rest. Earlier tries tested one fact family at a time, or cut small samples of bets into leaves. Nobody has asked whether the combination says more than its own single facts. Ask it where there is the most data: what our new player prices got wrong, player game by player game.
EXPERT: the head of quantitative research at a multi-sport syndicate, who has tested thousands of interactions; would reject a leaf read without its neighbours, an interaction claimed when the two facts alone explain it, and a pattern found and judged on the same season.
IF IT WORKS: a short list of combinations that held up in a season kept out of the fit, as a correction to the player price and as splits the tree may use. If nothing holds up: matchup facts stay inside the price as single facts, no more branches are built from them, and that is written into the doctrine draft for Earl to rule on.
METHODS: M4 (many combinations, honest correction), M2 (residuals of a projection), M1, M10 (held-out season). Work as the leading expert in interaction effects and hierarchical models.
Inputs:
- NBA: 54,949 player-game rows: `12_EXPLORATORY/nba_180/props.py` and `walk.py` (needs the NBA event store: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021`, about 10 minutes, or the w180-1 worktree's copy).
- NHL: 51,697 skater-game rows, all from the judged seasons: `12_EXPLORATORY/nhl_player_180/evaluate.py` and `score.py`. Its fitting seasons would have to be simulated first.
- MLB: 43,718 hitter rows for 2026, more for 2024 and 2025: `12_EXPLORATORY/mlb_180/run_players.py` and `score.py` (the w180-4 output folder first).
- NFL: `12_EXPLORATORY/nfl_player_179/yardstick_rows.csv.gz`, 24,882 rows. In git. Order: NFL first, then NBA, then hockey or baseball if their saved output is still on this Mac. Two sports are enough.
- Player types: `src/prediction_market_bot/decision_trees/pam_splits.py`, `props_context_data.py` and the files they read. Repo read.

Known limits: shot zones against tonight's defence added nothing to points (177.6, 16,762 player games); player type and referees earned nothing on props (179.2); type against defensive anchor is a frozen test (H-DEPTH-PAM-5): do not read its rows. The most likely answer is small or nothing: say so in the SPEC. Every last season here was read by an earlier wave: held out of the fit, not unseen. How it is judged decides whether it can answer (`12_EXPLORATORY/wave181_leads/power_compound.py`): scored on over or under at one line, a real 1c effect is found 16% (NFL) to 28% (NBA) of the time; scored on the stat itself, 64% to 94%. Those assume the pattern's shape is known, so a learned one needs more: run the same check on your own rows first. A type label must be the one known before that game. Muse's file for compound splits is empty in our registry (`MUSE_CONSUMERS.toml`): the facts come from our own stores.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M4, M10; the H-DEPTH-PAM rows of `HYPOTHESIS_DOCTRINE.md`; RESULT_W179_2.md.

1. Expert sheet and SPEC (~20 min). Fix the fact list (at most 12 a sport, all known before the start), the seasons for fitting, choosing and judging, and the size of effect worth having in cents.
2. The table (~40 min). One row a player game: our newest price's expected value, what happened, the facts. Start with NFL.
3. Three models on what is left over (~40 min). Nothing; the facts one at a time; the facts in combination (small trees of depth 2 to 4, strongly shrunk). The question is only the third against the second.
4. Judge once, on the last season (~20 min; NFL: 2025 and 2026 before November). Judge on the stat itself: in the held-out season, does the player's miss (what happened minus the price's expected value, in its own standard deviations) rise with the correction the combinations predict, over and above the single facts? Slope clear of zero, 95% by game, corrected over the sports. Log loss at real line heights is reported beside it, not the judge. Shuffle the facts among players of the same night as the check that the method finds nothing when nothing is there.
5. Name them (~20 min). For what passed: the combinations, their size in cents, how many quotes a night they touch, and whether they hold in each earlier season. Write each as a sentence Earl can read.
6. Wire (~15 min). `compound.py`: facts in, correction and its reason out, for what passed only, OFF. If nothing passed, no module: the result is the deliverable.

The bar: the combinations' own slope is clear of zero in the held-out season in at least one sport, and the shuffled check finds nothing. A clean "no" also closes the block, for effects as large as the smallest one you printed before judging, and for nothing smaller.
If a sport's rows take more than 30 minutes to rebuild: leave it out and say so.

Output: RESULT_W181_4.md, SPEC, the table of combinations, the shuffle check, `compound.py` if earned.

Handoff (/session-end): rows by sport, single facts against combinations, what passed in plain words, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.5 — THE LAST HOURS BEFORE THE START

```
W181.5 - BREADTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-5-near-start", cd into it, then: python3 scripts/session_start.py W181.5
SUBJECT: Board pricing at T2 and T3
BET TEST: routing - every row stays NO_BET; it only makes the later bands and the momentum arm visible
PURPOSE: BREADTH B1H and B3, RUNNING. The board is priced twice a day, at 11 PM and 6:30 AM Pacific. The old frozen models look every ten minutes up to the start; the new board, the one with the better prices, never looks after the morning. 17 of its cells can never log and evening games never get T2. A full run is too heavy for game hours. But the games are already simulated and saved: a later look needs new quotes and the saved file, not a new simulation.
EXPERT: the person who runs live operations for a trading desk on small machines; would reject a second copy of the pricing path, a job that starts when the machine is full, and a late price that ignores the news it was run for.
IF IT WORKS: every priced market gets a second and third look (4 to 8 hours out, then the last hour) with the move since the morning on the row, inside the server's memory. If it does not fit: the result is the exact memory it needs, and which sport and band do fit.
METHODS: M9 (a 1 GB server), M12 (one row end to end; what happens when it fails), M3 (what changes near the start). Work as the leading expert in small-footprint trading operations.
Inputs:
- `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `src/prediction_market_bot/board_draws/` (`store.py`: saved draws; `challenger.py`; `quotes.py`; `anchor.py`), `src/prediction_market_bot/pregame_shadow/bands.py` (T2 is 4 to 8 hours, T3 is 15 to 60 minutes). Repo read.
- `scripts/run_nba_late_reprice.py` (re-simulates one NBA game on news; built, off) and `12_EXPLORATORY/whole_board_180/RESULT_W180_6.md` (run times, memory). In git.
- `deploy/cron.conf` and `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml`: what already runs from 16Z to 04Z. Repo read.
- Kalshi public listings for one slate: at most 60 calls.

Known limits: measured on the server 12-24: quotes 42 MB peak, a produce step 165 to 239 MB, the challenge step about 135 MB. The memory gate is 280 MB free, and game hours are the tight ones. No new heavy process; nothing is installed in this block. One pricing path: call the existing challenger, do not copy it. The challenger can already read an earlier price (`previous_mids`, 180.6), but it keeps no time and reads only the last 12,000 rows, so a busy Sunday can lose the morning price. The quote reader pulls a whole series, not one game. Saved draws are kept 3 days. The parts of `run_board_engines.py` that turn on approved prices (`PM_NBA_WHO_PLAYS`, `PM_NBA_SEASON_SHIFTS`, `PM_NHL_TEAM_FORM`) stay on.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M9, M12; RESULT_W180_6.md; the docstrings of the three scripts above.

1. Expert sheet and SPEC (~15 min). For one real week of starts in each sport: which games would get T2 and T3 at which minutes, and what else runs then.
2. The light look (~50 min). `run_board_near_start.py`: every so many minutes a tiny check (standard library, under 30 MB) asks "does a game enter a band now that has no row in it?". Only then: one quote pass for the sport, shared by all its games starting together, then the existing challenger on their saved draws, one game at a time. It exits when memory is short and says so in the log.
3. News since the simulation (~25 min). A row says how old its draws are and what changed since (report, inactives, goalie, lineup). NBA with news goes to the existing late reprice (built, paused): the new runner calls it. The new runner is the one schedule line you propose; it holds `/tmp/board_engines.lock`, and that script's own paused lines stay paused; other sports mark the row STALE_NEWS. A stale price is never shown as fresh.
4. Momentum (~20 min). On every T2 and T3 row: the move since the earlier quote, over what time and at what spread. Write each game's latest quotes and their time to one small file per game and read that, never the whole ledger.
5. Smaller (~25 min). Where do the challenger's 135 MB go? Try loading one game's draws and one sport's rules only. Target under 100 MB. Rows must be identical before and after.
6. Replay a night (~20 min). On saved draws and saved quotes: run the whole evening in order, with two failures thrown in (a missing file, a full machine). Count rows by cell and band.
7. Hand over (~10 min). The exact schedule line, its memory and time per firing, the registry entry as PAUSED, the cells it would turn on, and an install task that refuses when the memory gate is red.

The bar: in the replay every game gets a T2 row and a T3 row or a written reason; peak under 200 MB in all and nothing left behind on failure; identical rows from the shared path.
If the challenger cannot be made smaller in its time: keep it, and limit the light look to one sport at a time.

Output: RESULT_W181_5.md, SPEC, the runner with tests, the replay table, the schedule proposal, the install task (not run).

Handoff (/session-end): cells reachable before and after, peak memory by step, what it does when memory is short, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.6 — PARLAYS: THE PRICE OF LEGS THAT MOVE TOGETHER

```
W181.6 - BREADTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-6-parlays", cd into it, then: python3 scripts/session_start.py W181.6
SUBJECT: Parlay price, two to four legs
BET TEST: none
PURPOSE: BREADTH B4 and EL-09 ("beating buddy off his phone placing parlays, that's the first step"). In our sample of 4,341 real parlays of two to four legs, 1,606 sit in one game, where legs move together and multiplying is wrong. The pair people buy most is two touchdown scorers, and we have no measured link for it. Corrections for other pairs were built in Waves 161 and 166 and nothing reads them.
EXPERT: the head of same-game parlay pricing at a retail sportsbook; would reject multiplying legs that share a game, and a fancy link on top of legs whose own prices are wrong.
IF IT WORKS: the bot has one tested price for the pairs people really buy, says "refused" for the rest, and we know how much extra a buyer pays by type of parlay. If our link is no better than multiplying for a pair: that pair is refused, not guessed.
METHODS: M6 (joint pricing), M1 (scoring a joint), M7 (what retail buys), M12. Work as the leading expert in correlated-outcome pricing.
Inputs:
- `12_EXPLORATORY/pot_of_gold/w169_1_public_combos.jsonl.gz`: 13,877 real parlays with legs and traded price, 11-07 to 12-20. Prices only: their results (field `y`) are after the seal, do not read them. `w171_2_pull.py` (`candles`): Kalshi's own leg prices at the minute of the trade. In git.
- `12_EXPLORATORY/joint_structure/` (`RESULT_W161_4.md`, `atlas_nba.py`, `atlas_nfl.py`), `12_EXPLORATORY/nfl_joint_structure/` (`RESULT_W166_2.md`, `atlas.py`). In git.
- `scripts/run_pot_of_gold.py` (the one runner; paused), `src/prediction_market_bot/board_draws/price.py`, `legs.py`, `src/prediction_market_bot/nba_engine/joint.py`. Import only: a running parlay log uses them.
- nflverse play-by-play 2021 to 2025 (touchdowns, yards by player) from github.com/nflverse/nflverse-data/releases/download/pbp/. NBA box scores from the NBA event store (command in 181.1's Inputs).

Known limits: closed: selling parlays of 8 or more legs (171.2); demo quotes as prices (169.1: always 0.45). `scripts/nba_combo_shadow.py`, `nfl_combo_shadow.py` and `nfl_multigame_combo_shadow.py` write frozen tests: read only. Judging: the links in life, leave one season out, NBA 2022-23 to 2024-25 and NFL 2021 to 2025. Our own draws: the NFL player layer was fitted on 2019 to 2024, so show 2025 on its own and say Wave 166 chose its correction on it. PROT contracts (`legs.py`, line 158): a player who plays the first half but not the second settles at the fair price from before the game, unless he already has it; use Kalshi's own PROT leg price with the plain pair's link, marked approximate. Yardage legs failed their gate in the old NFL parlay layer: use Kalshi's own leg prices as the singles, so only the link is ours. Hockey pairs wait for GG-2155 (181.3): refuse them. Separate games are close to independent (161.4: about 0.7c on NBA totals): use its number, do not re-measure.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M6, M7, M12; RESULT_W161_4.md; RESULT_W166_2.md; the docstring of `run_pot_of_gold.py`.

1. Expert sheet and SPEC (~15 min). Reproduce the count of pairs: touchdown with touchdown 471, its PROT version 228, receiving yards with touchdown 151, NBA points with points 126.
2. The links in life (~40 min). For the twenty most bought pairs, by same team or opponents: how often both happened against the product of the two, at the line heights people buy, shrunk toward the pair's family, with its error in cents. Touchdown pairs first.
3. Our draws against life (~25 min). The same pairs in our simulated games, base and corrected version. One table: base, corrected, measured link, or refused, with the number that decides it. NBA draws: use W161.4's saved 2025-26 results, no rebuild; pairs it did not measure are marked "draws not measured".
4. Judge once (~30 min). Held-out seasons: two-leg parlays from the twenty pairs, then three and four legs built from accepted pairs. "Ours" is the link table from step 2, against multiplying, 90% by game. Use each leg's real frequency, so a wrong single does not hide in it.
5. What the buyer pays (~30 min). Pull Kalshi's leg prices for the same-game parlays whose legs all parse, without hockey (1,125; about 10 minutes; keep 0.33 s between calls): price paid against our joint price and against the product, by legs, sport and type. Net of Kalshi's fee. Description, not a bet, and no result is read. PROT parlays are a second table, only if time remains; `pairs.py` strips the PROT suffix itself, `legs.py` is not edited.
6. Wire (~20 min). `pairs.py`: one table, one function, read by `run_pot_of_gold.py`. That runner anchors on game lines only today: read each leg's own quote from the archive, and refuse the parlay when a leg has none. Product, ours, price asked and pair status go inside the row's existing `rule` block (the row's fields are pinned by a test and belong to 181.5). Which of the 11 unbuilt parlay cells are ready, and what each lacks.

The bar: on accepted pairs ours has lower error than multiplying, pooled, with the interval clear; each of the twenty pairs has a status and a number.
If the NBA store takes too long: do the NFL pairs first, they are 1,137 of the 1,606.

Output: RESULT_W181_6.md, SPEC, the pair table, what buyers overpay, `pairs.py` with tests, the cell list.

Handoff (/session-end): pairs priced before and after, error against multiplying, what buyers overpay by type, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.7 — THE NEWS: FROM ANNOUNCED TO PRICED, IN EVERY SPORT

```
W181.7 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-7-news", cd into it, then: python3 scripts/session_start.py W181.7
SUBJECT: Who plays tonight, delivered to the price
BET TEST: none
PURPOSE: DEPTH D1 (personnel) and RUNNING R1. Waves 177 to 180 built prices that move when a player is out. On 12-25 the window read what the server really used: no NBA game had an injury report (0 of 5; the league's site refuses our server), and no hockey game had an injury row (0 of 11). Muse saved NBA lineups at 16:32Z and again at 18:59Z (commit times in its archive); our copy job is set for 23:52Z and often runs hours late, after the games. The window copied them by hand at 19:15Z and wired them to the late NBA price: 4 of 4 games moved, Oklahoma City at Minnesota by 4.9 points. That reader now runs every 15 minutes; only the copy still depends on a hand. Do it properly, for every sport, so it never depends on a hand.
EXPERT: the person who runs the injury desk at a sharp bookmaker; would reject a price with no time stamp on its news, a feed called live because a file exists, and one source with no alarm behind it.
IF IT WORKS: for every game we can say what was announced, when it reached the server and which price used it, and a silent feed raises an alarm the same day. If a sport has no source we are allowed to use: the table says so, its price is marked "no news source", and Earl gets one plain choice.
METHODS: M12 (follow one item end to end), M10 (known at the time), M9 (light on the server). Work as the leading expert in sports news operations.
Inputs:
- `src/prediction_market_bot/archive_intake/snapshots.py` (every feed, its readers and switches), `.github/workflows/muse_live_refresh.yml`, `scripts/muse_check.py`, `scripts/muse_freshness.py`. Repo read.
- `qualitative_data/archive_vendor/snapshots/live/` (NBA lineups and referees, NFL inactives, practice and roles, NHL goalies), 11-11 to 12-25. In git.
- Readers: `src/prediction_market_bot/nba_engine/availability.py`, `src/prediction_market_bot/nhl_engine/who_plays_nhl.py` (`injury_rows`), `src/prediction_market_bot/nfl_engine/player_layer.py` (`inactives_as_of`), `scripts/run_nba_late_reprice.py`. Repo read.
- `02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml` and DOCTRINE 8: what we may read and what refuses us. GG-1030 and GG-2174 in the gap logs. In git.
- The free public NHL API (`api-web.nhle.com`, already used by the hockey store) and nflverse injuries (already captured on the server by `scripts/nfl_injury_snapshot.py`).

Known limits: **a site that refuses the server is never routed around.** The league's injury PDFs come through a GitHub relay for a timing study only: no model may read them. Never clone or write to the private archive `eignacio1/sports-intel-archive`; the workflow reads it with its own secret. GitHub starts scheduled jobs late, by one to eight hours on the days we looked. Muse has a weekly budget and Earl sends its orders: you may list what to ask for, not ask. `who_plays.py` and the NBA part of `box_sources.py` are 181.1's; `run_board_engines.py` and the last-hour runner are 181.5's; the starting quarterback is 181.2's. Do not repeat what news is worth to a price (177.1 measured it). No install.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M9, M10, M12; the family table in `snapshots.py`; DOCTRINE 8.

1. Expert sheet and SPEC (~15 min).
2. The chain, measured (~35 min). One table, a row per sport and kind of news (injuries, lineups, goalie, inactives, quarterback, scratches): announced when, at the source when, in our repo when, on the server when, read by which price, switch on or off. Times from file stamps and commit times for the last 14 days. Mark the first broken link in each row.
3. Hockey (~30 min). `injury_rows` in `who_plays_nhl.py` has never had a row: Muse has never delivered an `injuries` file (put it first on the Muse list). The public NHL API lists `scratches` in each game's `right-rail`: filled on a finished game, empty the day before. No games until 12-26 23:00Z, so you cannot see when it fills: build the rows from it on ten finished games, marked "publication time unknown", behind a new switch `PM_NHL_SCRATCHES` (new), OFF, because that file is live through team form. The window measures the timing on 12-26. Goalies are already covered by `scripts/nhl_goalie_source_probe.py`: use it, do not rebuild it.
4. Football (~20 min). Already built: `nfl_availability` in `box_sources.py`, behind `PM_NFL_AVAILABILITY`, OFF. Inactives come out about 90 minutes before kickoff, after both daily runs. Replay two game days with the switch on, count matched and unmatched names, and say what reads the practice report (nothing does today). `box_sources.py` is 181.2's: read only.
5. Getting it there in time (~35 min). The copy job must land a file within 30 minutes of Muse writing it, on game days, without a hand. Compare: more frequent schedule, a chain where each run starts the next, or the server asking. Choose by measured lateness and cost, and keep it at no cost. The server never reads the private archive and never holds a secret. Leave the new schedule commented out in the file: a workflow goes live on merge, and the window turns it on.
6. The alarm (~20 min). Extend `scripts/muse_freshness.py` (today it alarms at 36 hours): one line per sport and day with the newest news item, its age against the first start, and the prices that used it. RED when a game day has games and no news two hours before the first start. The daily health check runs once, at 17Z, so propose an hourly line for this one, PAUSED. A test with an empty folder must go RED.
7. Hand over (~10 min). The list of switches with their readers, what to ask Muse for (at most five lines), and the one choice for Earl if a sport has no permitted source.

The bar: the table is complete with a measured time in every cell or "no source"; one real or replayed game day per sport goes from announcement to a stamped price through the normal path; the alarm fires on an empty day.
If time runs short: cut step 4.

Output: RESULT_W181_7.md in new `12_EXPLORATORY/news_181/`, SPEC, the chain table, the hockey reader, the copy job change, the alarm with tests, the Muse list.

Handoff (/session-end): feeds that reach a price before and after, minutes from announced to priced by sport, what has no source, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W181.8 — BASEBALL: TOMORROW'S LINEUP, AND HOW OFTEN HE HITS

```
W181.8 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w181-8-mlb", cd into it, then: python3 scripts/session_start.py W181.8
SUBJECT: MLB price before the lineup is posted
BET TEST: none
PURPOSE: DEPTH D4 (MLB). The baseball price is built and frozen, and it cannot price a single future game: it reads the lineup that was played. Morning is when most baseball markets are open and no lineup exists. And after Wave 180 fixed the trips to the plate, hitters are still about 1 point of chance too high, no better than a plain level shift, because the chance of a hit or a strikeout each time up is off. Both are needed before March and neither needs a live game.
EXPERT: the head of baseball projection at a professional betting group; would reject last night's lineup used as tomorrow's, a left-handed platoon bat priced as a full-time player, and a strikeout rate that ignores the pitcher in front of him.
IF IT WORKS: in the morning the bot has a likely lineup and starter for each game, a price that knows how unsure that is, and hitters priced better than a level shift; when the real lineup comes, the same code re-prices. If the rates do not beat the level shift: the shift ships in the price, simply and openly, and the lineup part still goes in.
METHODS: M2 (volume before rate; shrinkage), M1 (calibration by line), M6 (hitters add up to the team), M10 (nothing from the day itself). Work as the leading expert in baseball projection.
Inputs:
- `12_EXPLORATORY/mlb_180/` (`RESULT_W180_4.md`, `SPEC.md`, `run_players.py`, `score.py`, `judge.py`, `trips_2026.csv`, `frozen/`). In git.
- `src/prediction_market_bot/mlb_engine/` (`challenger_2027.py`, `player_trips.py`, `pa_model.py`, `sim.py`, `lineup_aware.py`, `store.py`). Repo read. `scripts/run_mlb_challenger_2027.py`. Repo read.
- The event store on this Mac at `~/mlb_store`, and 180.4's simulated games if its folder is still there. A full re-simulation is estimated at about 40 minutes in the background: start it early.
- `12_EXPLORATORY/mlb_engine/RESULT_W160_3.md` (the first hitter calibration). In git.

Known limits: EXP-MLBENGINE-SPLIT-2027 pins the engine files: import, never edit. The challenger's 2027 file is frozen by hash but its test is only a DRAFT: a better version is a NEW file and version beside it. 2026 has been judged twice: fit on 2024 and 2025, judge 2026 once, and say it is a third look. The league's Stats API refused the server on date ranges and answered single dates: the routes for March exist (`fetch_lineups` in `mlb_ingestion.py` and `fetch_game_starters`): name them in the March list, do not test them from the server. `challenger_2027.py` is import only. The live hits cell (T4M-PROJ) is not touched. Ballparks, home field and trips are done: do not refit them.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6, M10; RESULT_W180_4.md.

1. Expert sheet and SPEC (~15 min). Reproduce the 2026 table: hit 1+ .011 too high, strikeout 1+ .016 too high, equal to a level shift.
2. Tomorrow's pitcher (~20 min). Who starts, from the rotation and days of rest, with a chance attached; how long he goes. Graded against who did.
3. Tomorrow's lineup (~40 min). From earlier games only: each player's chance to start and his likely spot, by the hand of tomorrow's starter, rest, day game after a night game, and recent use. Graded on 2026: starters named right, spots within one, against "same nine as last time".
4. The rates (~45 min). `pa_model.py` already shrinks hitter and pitcher and splits by hand. What is new: the second and third time through the order, the league's level this month (earlier days only) instead of last year's, and refitted shrinkage. One declared version.
5. Judge once (~25 min). 2026: the five hitter lines against 180.4's version AND against the level shift, corrected together, by game. Then the morning price (likely lineup) against the final price (real lineup): how much accuracy does waiting buy, on games and on hitters?
6. Price it as unsure (~15 min). The morning price averages over likely lineups; a hitter is priced given that he starts and bats, because Kalshi settles the hits contract at fair market price when he does not (its KXMLBHIT notice; the other series were not checked: read them).
7. Wire (~10 min). New `src/prediction_market_bot/mlb_engine/expected_lineup.py` and `pa_rates_v2.py`, a new challenger version beside the frozen one, one 2026 slate priced as of that morning, and the March list brought up to date.

The bar, reported separately: the expected lineup beats "same nine as last time"; the rates beat the level shift on hits and strikeouts in 2026 with the interval clear; a slate prices using nothing from that day.
If time runs short: cut step 6.

Output: RESULT_W181_8.md in new `12_EXPLORATORY/mlb_181/`, SPEC, the lineup and starter tables, the rate table, both modules with tests, the slate.

Handoff (/session-end): starters named right, hitter bias before and after against the level shift, what a morning price loses, what is left for March, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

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

