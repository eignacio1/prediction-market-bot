# Active queue — the only prompt file to read

> **Wave 178 is out (SW-12, 2026-12-24): six blocks below, 178.1-178.6. Wave 177 is landed (#916). NFL in-play is on Kalshi's feed since 12-24 16:47Z (#909). Waiting on Earl: nothing before the landing.**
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

| Part of the project | Now (12-24, after Wave 178) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 80 of 180 cells logging; NFL in-play back on Kalshi's feed 12-24 (#909), four last-quarter cells added; NBA in-play recorder ready (177.5) | the NBA recorder waits for Earl by name; 178.6 marks games not to price | #909 |
| **DEPTH** engines, factors | NBA form + stakes + value pass together (-2.22) on top of who-plays; from February 14.94 points of miss against Kalshi's 14.17 | 179.1 finishes it; 179.3 hockey, 179.4 football, 179.5 baseball | 178.1 |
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

## ▶ NOW — WAVE 179 · SW-12 · six blocks, 179.1-179.6 (operator 12-24 18:02 PT: "Give me 6 blocks for the next wave -- make sure you design AND deploy it with high fidelity.")

> Operator, 12-24 18:02 PT: "deploying multiple terminal windows to take care of a task that could've been optimized by putting into 1 or 2 terminals (and would've helped bc some of these tasks would inform each other within the terminals context window) -- it's not just bad strategic design, it's bad tactical deployment."

**What changed in how this wave is cut.** Wave 178 gave one subject, the NBA team price, to four terminals. Three of them aimed at the same leftover error, none could see the others, and the answer only appeared when the window added them up. From here **one terminal owns one subject from the data to the switch**, and what it learns in its first hour decides its second. No block shares a subject with another.

**What Wave 178 found, joined (`12_EXPLORATORY/nba_season_shifts/JOINT_FIT.md`).**
- Form, stakes and player value together cut the NBA margin error on seasons they never saw: -2.22 [-3.84, -0.69]. The rule was written before the wave. It passes.
- Totals moved far more: -15.5 [-20.6, -10.6]. Our totals had a season-long lean and the form line removes it.
- On 2025-26, February to April: our miss goes from 15.29 points to 14.94. Kalshi's is 14.17. About a third of the gap closed there; two thirds left.
- Nothing is on yet. The pieces have weights of 0, and the server's total sits 1.9 points under the one we tested.
- Hockey: recent form helps the margin (+0.48 [+0.30, +0.67] per unit). It was reported in a side note and nobody followed it. Our hockey edge over a flat guess also shrinks every season, .0326 to .0088, cause unknown.

- **179.1** NBA game price: finish it, and re-run the bets on it.
- **179.2** NBA players: from minutes to a placed demo order.
- **179.3** Hockey: the whole price, and why it fades.
- **179.4** Football: Week 18, the playoffs, and the shape around the line.
- **179.5** Baseball: ready for March, with the recipe that worked.
- **179.6** Buddy off his phone: be the one he bets against.

**Whole-project view, rows moved:** DEPTH engines (179.1, 179.3, 179.4, 179.5), DEPTH PAM and filters (179.2), EXECUTION (179.2, 179.6), RUNNING (179.1 and 179.2 end switch-ready), MLB (179.5, first work since 173.3).

**Pushback:** (1) The better NBA price is still behind Kalshi. 179.1 is allowed to find that no bet opens; that is a routing answer, not a reason to stop. (2) 179.6 follows three earlier house-side tests that were undecided or lost. It earns a block because none of them used our own price to decide when NOT to quote, and it stops at its first gate if that adds nothing. (3) Baseball in December is for the calendar: 173.3 showed the engine adds nothing to Kalshi's price today, and March is too late to find out why. (4) Left out: the Syndicate32 teardown (EL-08), still UNTOUCHED; it needs public pages read, not a terminal, and the window does it.
**Connector:** none needed. Each block ends in its own sport's path, so no landing step has to add pieces together.
**Directives:** D-01, D-04, D-06, D-07, D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-09 ("buddy off his phone", 179.6), EL-10 (SHRUNK: pipes feeding each other; 179.2 runs PAM and matchup filters into a props row for the first time), EL-06 (PAM, 179.2), EL-11 (179.1, 179.3, 179.4). Not moved: EL-08 (UNTOUCHED, with the window), EL-04, EL-05 (his timing).
**Audit:** read-only audit agent, 12-24 19:00 PT, before sending: shape right, five FIX and one step REJECTED; every fix is in. The ones that mattered: the football block's largest step repeated two finished tests (our line against the closing line, W77.2 and W85) and is now a test of the shape around the line; the football board cannot price a playoff game today; the props fix sits in a file the block did not own and could have changed a frozen test's picks; 86 of the 421 basketball judge games have no joined price; the house-side block counted on twice the fills it will get.
**Already ours:** used: `season_table.csv.gz`, the W178 modules (`team_form.py`, `season_stakes.py`, `player_value.py`, `season_shifts.py`, `who_plays_nhl.py`, `season_stakes_nfl.py`), the NBA tree refit's saved quotes, the hockey yardstick and priced games, `nfl_schedule.csv`, the baseball store and 2026 quotes, the who-pays and posted-price replays. Not used, on purpose: `leaf_map.json` (173.7), the reason score (177.2), live NHL overs (174.4).

**Pillars:** DEPTH (179.1, 179.3, 179.4, 179.5) · EXECUTION (179.2, 179.6). No PLUMBING block.

**Dependencies:** none. Every block starts now and needs nothing from another. If Muse's past betting lines arrive in `backfill/`, nobody waits for them; the window uses them later.

**Rules for all six.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line in the block, not a git command. Expert sheet before code. One declared version is judged, every other version tried is listed with its number. Everything ships OFF: no install, no switch on, no order, Kelly 0. A pre-registration is a DRAFT.
**Work fast without cutting corners:** write the SPEC, then run independent pulls and fits as parallel processes, one process writing each file; test on 50 games before running 5,000; use the saved files before pulling anything.
**When a gate says stop, the block does not end early.** Each block names what it does with the time instead.

**Seals.** No final score, settled result or market outcome of a game on or after 2026-11-01 is used to fit, choose or judge anything. This season's box scores may be read as INPUTS to a live function, as the engines read them now. Frozen tests, their order logs, EXP-044c, EXP-MLBENGINE-SPLIT-2027, `live_v3.py` and `leaf_map.json` are not edited.

**Data.** NBA store: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021` (about 10 minutes, 250 MB); look for the copy in the main project's `exp_output/` first. Kalshi calls: only where a block states them.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`: your own rows only, beside the closest existing row, never at the end of a list; leave "Last reviewed" lines alone. `box_sources.py` and `producers.py`: 179.1 edits the NBA class and function, 179.3 the NHL ones, 179.4 the NFL ones, nothing outside them. Commit every file your tests read (`git check-ignore -v <file>`): 178.5's sample was ignored by git and broke the landing. A cron line that waits on a lock writes a SKIP_LOCKED line, copied from `deploy/cron.engine_vs_kalshi_nightly`. `market_type_registry.py`: nobody edits it.

| Block | Owns |
|---|---|
| 179.1 | `src/prediction_market_bot/nba_engine/season_shifts.py`, `team_form.py`, `season_stakes.py`, `player_value.py`, `engine_v4_pam.py`, `data/reference/season_shift_weights.json`, `scripts/run_nba_late_reprice.py`, `scripts/engine_vs_kalshi_nightly.py`, the NBA part of `box_sources.py` and `producers.py`, new `12_EXPLORATORY/nba_price_179/` |
| 179.2 | `src/prediction_market_bot/decision_trees/shadow_route.py`, `props_move.py`, `props_context.py`, `props_context_data.py`, `props_arm_orders.py`, `filter_supply.py`, `tests/test_props_candidate_end_to_end.py`, `scripts/run_nba_engine_props_shadow.py`, `src/prediction_market_bot/pregame_shadow/nba_engine_props_forecaster.py`, `deploy/cron.props_arm_orders`, new `12_EXPLORATORY/nba_props_179/` |
| 179.3 | `src/prediction_market_bot/nhl_engine/who_plays_nhl.py`, `board_draws_v1.py`, new `src/prediction_market_bot/nhl_engine/team_form_nhl.py`, the NHL part of `box_sources.py` and `producers.py`, new `12_EXPLORATORY/nhl_price_179/` |
| 179.4 | `src/prediction_market_bot/nfl_engine/season_stakes_nfl.py`, new `src/prediction_market_bot/nfl_engine/shape_v4.py`, `src/prediction_market_bot/nfl_engine/providers.py`, `forward_test.py` (season filter only), `scripts/nfl_build_snapshots.py`, `scripts/nfl_combo_shadow.py` (season filter only), `src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv`, the NFL part of `box_sources.py` and `producers.py`, new `12_EXPLORATORY/nfl_price_179/` |
| 179.5 | new `src/prediction_market_bot/mlb_engine/team_form_mlb.py`, new `12_EXPLORATORY/mlb_price_179/` |
| 179.6 | new `src/prediction_market_bot/decision_trees/house_quote.py`, new `12_EXPLORATORY/house_side_179/` |

---

### W179.1 — THE NBA GAME PRICE, FINISHED

```
W179.1 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-1-nba-price", cd into it, then: python3 scripts/session_start.py W179.1
PURPOSE: DEPTH D4. Wave 178 left the NBA price in four pieces that pass together and are all switched off. Make them one price, make the server compute the same number we tested, find what is left of the gap to Kalshi, and re-run the betting tree on the better price.
EXPERT: the head of NBA pricing at a sportsbook, the week before a new model goes live; would reject two versions of one number, and a weight fitted on a different column than the server feeds it.
IF IT WORKS: the bot prices every NBA side, spread, total and team total from one joined number, on the server, the day the window turns it on, and the tree has been re-asked which bets that price opens. If a part fails: that part stays at weight 0, the rest ships, and the result says how many points of the gap to Kalshi each part is worth.
METHODS: M10 (one number offline and live), M2 (joint weights, shrinkage), M1 (leaf bounds), M9 (memory). Work as the leading expert in taking a rating model live.
Inputs:
- `12_EXPLORATORY/nba_season_shifts/JOINT_FIT.md` and `joint_fit.py`: the window's fit and its rule. In git.
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz` (4,855 games) and `shift.csv.gz` in `nba_team_form/`, `nba_season_stakes/`, `nba_player_value/`. In git.
- `12_EXPLORATORY/nba_season_shifts/RESULT_W178_4.md`, `parity.py`, `replay_ten_nights.py`, `build_residuals.py`; `data/reference/nba_residuals_2026_27.csv`. In git.
- `12_EXPLORATORY/tree_refit_nba/`: `SPEC.md`, `lib.py`, `run.py`, `rows_w173_1.csv.gz` (saved quotes and outcomes). In git, no pull.
- NBA event store (header), and the W177.1 cache `parity.py` takes as its second argument (`honest.pkl`, not in git): look in the main project first, else build it with `12_EXPLORATORY/nba_who_plays/reproduce.py <NBA_EVENTS> <cache>`. Start it in minute one, in the background.

Known limits: margin and total need DIFFERENT weights (form .85 on the margin, about 1.0 on the total) and the code has one per piece. `season_stakes.APPLY` is False, so its shift is 0 live even with a weight. `player_value.shift` needs `inputs["who_out"]`. Form is fitted on the table's leftover error, which already holds absences; the server's residual file has a morning column (before who-plays) and a news column. Feeding the morning column counts absences twice.
2025-26 has been looked at many times: print it, never judge on it. W173.1 armed no leaf because our price never entered it; that is what step 5 changes.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9, M10; JOINT_FIT.md; RESULT_W178_4.md; RESULT_W173_1.md.

1. Expert sheet and SPEC (~15 min). Reproduce JOINT_FIT.md exactly before changing anything.
2. One number (~35 min). Find why the server's total is 1.9 points under the table's (parity.py: 100 games). Change one input at a time until it closes; fix the cause, not with a constant. Pick the residual column by which one matches the table's definition, and show the difference on 50 games.
3. Weights (~25 min). Separate margin and total weights in `season_shift_weights.json`, fitted jointly by the header rule of W178 (leave one season out, judged on 2022-23 to 2024-25). Judge the totals sum too. A piece whose joint weight is indistinguishable from 0 is written as 0. Set what `season_stakes` and `who_out` need so that live equals offline to 0.05 points on 50 games of 2025-26.
4. What is left (~25 min). On the 896 games with Kalshi's margin: split the remaining gap by month, by who was out, by back-to-back, by team, after the join. Name the single biggest remaining piece with its size in points. If one can be built in the time left, build and judge it by the same rule; if not, write what it needs.
5. The bets (~35 min). Same rows, grid, costs and dates as W173.1. Add one feature: joined price minus Kalshi's price, in bins fixed in the SPEC. One primary: net per contract of the routed tree on the 335 judge games from 2026-03-01 to 04-12 that join `season_table` on date, away and home (parse them from `game`; the 86 later games are playoffs with no joined price). One look, detectable effect printed first. Recompute W173.1's always-one-arm rows on the same 335. Label it "second use of these judge games".
6. Ready to switch on (~15 min). Memory: write the peak of both jobs on this Mac (they print `peak_mb`; the window reads Linux with the two box tasks that exist). The ordered switch list for the window, five lines or fewer.

The bar: live equals offline to 0.05 points on margin and total for 50 games; the joint rule passes for the version shipped.
If step 2 cannot close the total gap in its time: ship the margin, leave totals at weight 0, say which input is still different, go on to step 4.

Output: RESULT_W179_1.md, SPEC, weights file, tests, the gap table, the tree result, the switch list.

Handoff (/session-end): points of gap closed and left, bets the new price opens (a number, zero included), what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W179.2 — NBA PLAYERS: FROM MINUTES TO A PLACED ORDER

```
W179.2 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-2-nba-players", cd into it, then: python3 scripts/session_start.py W179.2
PURPOSE: EXECUTION E1, DEPTH D5(b). The NBA player-prop stream placed zero orders from December 4 to 24 because of a wrong label (GG-2175), and the matchup, referee and PAM filters have never reached one of its rows. Walk one prop from who plays tonight to a placed demo order, fix every place it leaks, and prove the filters on past games before any of them can decide.
EXPERT: the lead of a player-props desk; would reject a points price that ignores tonight's minutes, a filter that only ever returns "unknown", and an order job that starts after the game does.
IF IT WORKS: every NBA prop row the bot writes carries tonight's minutes, the matchup, the referee and the player type, the tree can split on them, and the demo job places its orders before tip instead of missing on-the-hour games. If the filters add nothing held out: they stay on the row as reasons, no arm uses them, and the stream runs on minutes and price movement alone.
METHODS: M12 (follow one row end to end; missing is not zero), M2 (minutes first, then rate), M4 (several filters at once), M10. Work as the leading expert in player-prop pricing.
Inputs:
- GG-2175 in `03_DECISIONS/GOVERNANCE_GAP_LOG.md`, `tests/test_props_candidate_end_to_end.py`, `src/prediction_market_bot/decision_trees/props_move.py`. Repo read.
- `shadow_route.py`, `props_context.py`, `props_context_data.py`, `nba_pam_inputs.py`, `filters/` in `src/prediction_market_bot/decision_trees/`. Repo read.
- `src/prediction_market_bot/nba_engine/who_plays.py` and `player_means.py` (minutes and means); read, 179.1 owns the team side.
- `12_EXPLORATORY/nba_who_plays/`, the shot-matchup result of W177.6, `12_EXPLORATORY/20261013_nba_games_availability/` (injury reports before tip, four seasons). In git.
- Past prop quotes: `12_EXPLORATORY/props_parlays/data/collected_nba.jsonl.gz` holds 40 games of October and November 2026 (use only those before 2026-11-01); nothing from 2025-26. For 2025-26, a pull: public Kalshi, finished games before 2026-11-01, at most 3,000 calls at 5 per second (about 10 minutes).
- NBA event store (header).

Known limits: the box's box scores have no free throws. PAM means gave no gain on winners; here the question is props, not winners. W177.6: matchup helps rebounds slightly (-.013), not points or threes. The label fix is one day old and no order has been seen yet: the window reads the first ones on 12-25. EXP-NBAPROPS-002 is frozen: its rules, stakes, caps, arm, side and leaf may not change. `candidate_fields` hands `filters` to the `nba_props` candidate, and a kept split could override its arm, so that candidate gets `filters=None`, with a test that its picks are identical before and after. New filters go on the row beside it, OFF.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M4, M10, M12; GG-2175; the W177.6 and W177.1 results.

1. Expert sheet and SPEC (~15 min).
2. Follow one prop (~30 min). Take one saved slate and print the same player through every step: roster, minutes, mean, distribution, price, candidate, each filter's answer, tree, order. Table: step, value, file and line, OK or LOST. Every LOST is this block's work list. `NBAENG` filters are the first one; expect more.
3. Fix the leaks (~40 min). The label is refused in `filter_supply.py` (`for_row`, `depth_for_row`, `_default_pam_inputs`): one label map, not three patches. The end-to-end test grows to assert that each filter returns a real value on the saved slate, with counts for "unknown" and why.
4. Do the filters earn a split? (~50 min). Past seasons, judged on the last one: does knowing (a) tonight's minutes given who is out, (b) the opponent's shot and rebound profile, (c) the player type, (d) the crew, improve the log score of points, rebounds, assists and threes over the engine's price without it? Four filters, one primary score each, corrected together (M4). This is the heart of the block: give it the time the other steps save. Then, where past quotes exist, whether the side it prefers paid after costs, with the detectable effect first.
5. The order job (~10 min). It runs at :47 and misses 561 of the 778 games left this season, because it starts too late for tips on the hour. Move `deploy/cron.props_arm_orders` to :42, after checking the :39 row job has finished by then. Check the path still refuses an order after tip. Installing needs Earl by name; write the exact key.
6. Switch list (~10 min): what the window turns on, in order, and the row that proves each step worked.

The bar: on the saved slate every filter returns a value for at least 80% of props or the reason is counted; the end-to-end test covers minutes to order; step 4 has a number for all four filters.
If a filter cannot be fed from data the box has: name the missing input and its source, leave it off, spend the time on the next one.

Output: RESULT_W179_2.md, SPEC, the one-prop table, fixes with tests, the filter scores, the cron line, the switch list.

Handoff (/session-end): leaks found and closed, which filters earned a split, games per week the new minute saves, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W179.3 — HOCKEY: THE WHOLE PRICE, AND WHY IT FADES

```
W179.3 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-3-nhl-price", cd into it, then: python3 scripts/session_start.py W179.3
PURPOSE: DEPTH D4 (NHL). Our hockey price beat a flat guess by .0326 in 2022-23 and by .0088 in 2025-26. If that slide continues the engine is worth nothing by spring. Find the cause, use the two leads Wave 178 left (form on the margin, absences on the total), and finish with one hockey price scored against Kalshi's.
EXPERT: the head of hockey analytics at a betting syndicate; would reject a goalie worth less than a third-line winger, and "the league got harder" as a cause without a test.
IF IT WORKS: hockey winners, puck lines and totals are priced with current form and who is out, on the server, behind one switch, and we know why the older version was fading. If the slide is the league itself (more even teams, not our model): the result shows it with the best possible model of each season, the engine keeps its price, and hockey effort goes to totals, where absences did pass.
METHODS: M2 (goals likelihood beside the winner test), M10 (vintages), M3 (gap to the market, not to a flat guess), M1. Work as the leading expert in hockey game models.
Inputs:
- `12_EXPLORATORY/nhl_who_plays/`: `RESULT_W178_5.md`, `MONTHS.md`, `yardstick.csv.gz` (5,248 games with expected goals), `yardstick.py`, `skater_value.py`, `run.py`. In git.
- `12_EXPLORATORY/archive_nhl_xg/priced_games_2025_26.csv.gz` and `12_EXPLORATORY/tree_refit_nhl/` (Kalshi's prices, 2025-26). In git, no pull.
- NHL event store, for the refits in steps 2 and 4: the main project's `exp_output/NHL_EVENTS`. Do not fetch it again (four seasons take over an hour at its rate). If it is not there, do (a), (c), (d), step 3 and step 5 from `yardstick.csv.gz` and say the refit is missing.
- `src/prediction_market_bot/nhl_engine/` (`model.py`, `goals.py`, `frozen.py`, `inputs.py`, `who_plays_nhl.py` and its own draws file). Repo read. Hockey's own `board_draws_v1.py`, not baseball's file of the same name.
- `src/prediction_market_bot/nba_engine/team_form.py` as the worked example. Repo read; do not import it.

Known limits: a flat home rate is an easier or harder yardstick depending on how even the league is, so part of the slide may be arithmetic: test that first. The form lead was seen on all four seasons, so it needs a leave-one-season-out fit to count. W178.5's absences used weight 1.8, which makes a few skaters worth more than a goalie: cap skaters at the goalie's range or explain. "Out" in the test means missed the last game and this one; a live injury list is different. The Muse hockey injury files (Dec 26 to 28) are three days: a format check, not a test.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M3, M10; RESULT_W178_5.md.

1. Expert sheet and SPEC (~15 min).
2. Why it fades (~40 min). Four suspects, each with a number: (a) the league is more even, so any model gains less (a lead: the spread of our own expected margins falls every season, .62, .53, .48, .45): refit the best in-season model per year and compare its ceiling; (b) the frozen coefficients are aging: refit on the two seasons before each year; (c) an input broke or changed (goalie source, expected goals, new teams, overtime rule): distributions by season; (d) the market also shrank its spread: compare with Kalshi in 2025-26. Say how much of the .024 each one explains.
3. Form (~30 min). Last-25 leftover goals per team, then one improved version (shooting and save luck trusted less). Pass rule: margin squared error, leave one season out over the four seasons, pooled 95% interval below zero (dates resampled together, 4,000 draws, seed 20261224) and at least 3 of 4 seasons.
4. Join (~30 min). Form, absences and the fix from step 2 in one fit with one weight each for margin and total. Judge the sum by step 3's rule on margin, and on total log loss. Report the winner log loss and the goals likelihood, and print the detectable size.
5. Against Kalshi (~20 min). 2025-26 priced games: our error and Kalshi's before and after, by month, by family. Which family is closest? That one is where hockey bets are looked for next. No profit claim.
6. Wire it (~25 min). `team_form_nhl.py` with the same live signature as the NBA one; the `who_out` hook from RESULT_W178_5.md in the NHL part of `box_sources.py`; one switch, OFF, byte-identical when off; what the box must hold for it, and a box task that reads that.

The bar: step 2 assigns at least three quarters of the slide to named causes; the declared joint version is judged once.
If form fails held out: do not search for another form. Put the time into step 2's largest cause and refit that.

Output: RESULT_W179_3.md, SPEC, the four-suspect table, `team_form_nhl.py`, tests, the Kalshi comparison, the switch.

Handoff (/session-end): why it faded in one sentence, the gap to Kalshi before and after, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W179.4 — FOOTBALL: WEEK 18, THE PLAYOFFS, AND THE SHAPE AROUND THE LINE

```
W179.4 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-4-nfl-price", cd into it, then: python3 scripts/session_start.py W179.4
PURPOSE: DEPTH D4 (NFL), running before it is needed. Week 18 is January 10 and the playoffs follow a week later. The resting-starters work is built and wired to nothing, the football board cannot price a playoff game today (its schedule file stops at Week 18), and everything it prices off the main line, from team totals to alternate spreads to blowouts, rests on a shape nobody has scored by situation.
EXPERT: an NFL originator who sets openers; would reject a playoff price that fails on the first Saturday, and one bell curve for a 3-point game and a 14-point game.
IF IT WORKS: Week 18 player props use the minutes starters will really get, every playoff game is priced from the first one, and alternate spreads, team totals and parlay legs are priced from a shape that fits the situation. If the shape is already right: it is left alone, the result shows the numbers that prove it, and football work moves to player props.
METHODS: M1 (scoring a whole distribution), M6 (one shape prices every line and leg), M4 (four situations), M12 (dates, playoffs). Work as the leading expert in NFL derivative pricing.
Inputs:
- `12_EXPLORATORY/nfl_season_stakes/`: `RESULT_W178_6.md` (both hooks are written there), `tables.py`, `line.py`, `stakes_2026.json`. In git.
- `src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv` (closing spread and total, 2022 to 2026; no results). In git. Final scores come from the event store, only for games before 2026-11-01.
- `src/prediction_market_bot/nfl_engine/` (`board_v3.py`, `providers.py`, `draws_adapter.py`, `season_stakes_nfl.py`) and `src/prediction_market_bot/board_draws/` (`box_sources.py`, `producers.py`). Repo read.
- NFL event store built by the repo's own nflverse module (public GitHub files; under 10 minutes). Look in the main project's `exp_output/` first.

Known limits: do NOT test our line against the closing line: W77.2 (1,612 games) and W85 (blend weight 0) did, and `board_v3.py` centres every game on the market's spread and total by design. `spread_line` positive means the home team is favoured. `box_sources.py` was never run on the box from the football side by its author, and GG-2176 (the NBA lineup reader in the same file) belongs to another block. The Week 18 table must be run again on Monday 12-28 when Week 16's results are final; the window does that, so make it one command. In W178.6 the sportsbook already moved 7 to 8 points for a locked team: props are the target there, not the spread. Playoffs: 13 games a year, so a playoff effect cannot be fitted from our seasons; use long public history or leave the price alone. Neutral field in the Super Bowl. EXP-NFLINPLAY-004 is live: do not touch its files.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M4, M6, M12; RESULT_W178_6.md; `12_EXPLORATORY/nfl_engine/market_tests/results.md`.

1. Expert sheet and SPEC (~15 min).
2. Week 18 (~25 min). Apply both hooks behind `PM_NFL_SEASON_STAKES`, OFF, byte-identical when off. Show a slate priced both ways for the teams `stakes_2026.json` calls locked or alive, and the ten props that move most.
3. Playoffs (~35 min). Known faults: `NflProviders.game` raises `nfl_game_not_in_schedule` because `nfl_schedule.csv` ends at Week 18; REG-only filters in `nfl_build_snapshots.py`, `forward_test.py` and `nfl_combo_shadow.py` (`tip_for` is already patched). Decide how playoff games enter the schedule file as they are set. Then run every football path on a playoff date from January 2026 and on the coming one: schedule filter, tips file, board, props, last-quarter rows, injuries, tickers. Anything that keeps only "REG" games is a fault: list and fix the ones in your files, take a GG number for the rest. Then the price: does overtime, rest or home field need changing? Use the longest free history in the store.
4. Is the shape right? (~50 min). Take the closing line as the centre, 2016 to October 2026. Score the board's whole distribution against what happened: margin spread, the key numbers (3, 6, 7, 10, 14), team totals, chance of a blowout, and how the favourite's points move with the underdog's. Overall, then in four situations named in the SPEC (for example: spread of 10 or more, total under 40, backup quarterback, wind). Leave one season out, one primary score per situation, corrected together.
5. Fix the one that fails worst (~20 min). `shape_v4.py`: given the line, the total and the situation, return the adjusted spread and correlation, with the reason in words. Pure, tested, OFF, called by nothing. Show what it does to ten alternate spreads and team totals on one slate. If nothing fails, write that and give the time to step 3.
6. Switch list (~10 min): dates for the window: Monday's table, Week 18 on, the first playoff slate check.

The bar: a playoff slate prices end to end in a test; step 4 has a score for the overall shape and a verdict on each of the four situations.
If the full board is too slow for ten seasons: draw 60 games a season with a fixed seed, say what that can see, and carry on.

Output: RESULT_W179_4.md, SPEC, hooks, playoff fixes, the shape table, `shape_v4.py` if earned, tests, the dated list.

Handoff (/session-end): what would have broken in the playoffs, whether the shape holds, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W179.5 — BASEBALL: READY FOR MARCH

```
W179.5 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-5-mlb-price", cd into it, then: python3 scripts/session_start.py W179.5
PURPOSE: DEPTH D4 (MLB). Against Kalshi's 2026 prices the baseball engine added nothing (W173.3), and it leaned under on totals: over 41.5% against 49.3% real. The season opens in March. Find what the engine is missing, using the recipe that worked in basketball: a yardstick table, where the gap opens, one moving rating, one joint fit.
EXPERT: the head of baseball projections at a professional betting group; would reject a starter rated on last month's ERA, a bullpen treated as one average arm, and fixing a lean with a constant.
IF IT WORKS: in March the engine prices games with current team form, the real starter and the state of the bullpen, and the lean is gone at its cause. If the gap to Kalshi does not move: baseball opens 2027 starting from the market's price with our simulation used only for shape (run lines, team totals, parlays), and the result says which factor came closest.
METHODS: M2 (ratings, shrinkage), M10 (yardstick first, vintages), M3 (gap to the market), M1 (calibration). Work as the leading expert in baseball run models.
Inputs:
- `12_EXPLORATORY/tree_refit_mlb/`: `RESULT_W173_3.md`, `SPEC.md`, `quotes.csv.gz` (16,757 Kalshi quotes, 2026), `run.py`. In git.
- `src/prediction_market_bot/mlb_engine/` (`sim.py`, `pa_model.py`, `model.py`, `bullpen.py`, `lineup_aware.py`, `pit.py`, `store.py`, `fetch.py`). Repo read.
- `12_EXPLORATORY/mlb_engine/`: `DATA_LAYER_DESIGN.md`, `RESULT_W126_3.md`, `RESULT_W129_3_C.md`, `RESULT_W160_3.md`: what was already tried. In git.
- The baseball event store, built with the module's own fetch code from the source it already uses. Read its docstring for size and rate; if seasons 2023 to 2026 would take over 40 minutes, take 2024 to 2026: the engine trains on 2024 and 2025.
- `src/prediction_market_bot/nba_engine/team_form.py` and `12_EXPLORATORY/nba_joined_run/season_table.py` as worked examples. Repo read; do not import.

Known limits: EXP-MLBENGINE-SPLIT-2027 is frozen, with its first game in 2027; do not touch it or any engine file its pre-registration names: new work goes in new files. The judge half of the 2026 quotes has been used once: a second use is labelled and is not proof. The whole 2026 season ended before the seal date, so its results may be used. Lineups were known to the engine before the price had them at 6 h and 24 h; compare at the last quote only. RESULT_W160_3.md already found nothing in bullpen fatigue or park: do not rebuild either; only which relievers are available tonight is untested.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M3, M10; RESULT_W173_3.md; the three earlier results.

1. Expert sheet and SPEC (~20 min), with a list of what earlier blocks tried and its number, so nothing is repeated.
2. The yardstick (~35 min). One table: every game the store can price point-in-time, expected runs per side, real runs, starters, bullpen use in the last three days, park, weather if held, Kalshi's last winner and total where we have it. This file is a deliverable in its own right.
3. The lean (~25 min). Where do the missing runs go: first five innings or later, starters or bullpen, extra innings, home-run rate, park, ball? One cause with a size, then fix it in a new layer.
4. Where the gap opens (~20 min). Our error minus Kalshi's by month, starter's recent change in strikeouts or speed, key relievers available or not, lineup missing regulars, total size. Same method as `12_EXPLORATORY/nba_joined_run/gap_anatomy.py`.
5. Build two (~40 min). A moving team rating (offence, defence, luck on balls in play trusted less) and the one factor step 4 ranks first. Fit leaving one season out; if only two seasons fit in the time, fit on one and judge on the other, both ways. One joint fit, the sum judged on run-margin and total squared error, 95% interval by date below zero.
6. The March list (~10 min): what must be on the server by 2027-03-18, in order, each with its reader and its memory.

The bar: the yardstick reproduces W173.3's Brier scores for the engine (total .2479, winner .2429; these are bias-corrected with `fit_frozen.json`, judge games after 07-15, last quote) to .001 before anything is changed; the lean has a cause with a number.
If the store cannot be built here: do steps 3 and 4 on the games already in `quotes.csv.gz`, say what is missing, and write step 6 in full.

Output: RESULT_W179_5.md, SPEC, `season_table_mlb.csv.gz`, `team_form_mlb.py`, tests, the gap table, the March list.

Handoff (/session-end): the cause of the lean, how much of the gap to Kalshi the two pieces close, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W179.6 — BUDDY OFF HIS PHONE

```
W179.6 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w179-6-house-side", cd into it, then: python3 scripts/session_start.py W179.6
PURPOSE: EXECUTION E2, EL-09: "beating buddy off his phone placing parlays, that's the first step". We know who overpays (small bettors on hockey overs and longshots, most of all in the hours before the game), and that offering a price costs about 2c less than taking one. We have never put them together with our own price deciding when not to offer. Do that, for the one bet he likes on game lines and for his same-game parlay.
EXPERT: the person who runs the retail book at a market maker; would reject counting every offer as filled, a quote with no reason to refuse, and an average that hides the one night that loses everything.
IF IT WORKS: the bot gets a new arm, "be the house": before the game it offers the side the crowd overpays for, only where our price agrees it is overpriced, and steps away when news breaks. A demo test of it goes to Earl. If our price does not improve the offers: the house arm is parked with its number, and the result says which retail bet, if any, still pays a plain offer.
METHODS: M3 (fills, queue bounds, being picked off), M6 (parlay pricing), M7 (who overpays and why), M4 (few cells, one primary). Work as the leading expert in making markets for small bettors.
Power: 1,000 games, two strikes, three offer times: W172.2's worst-place fill rate of 7.5% gives about 450 fills, half of them in the judge games. Expect an unguarded offer near 0c (W172.2 lost 6.8c on hockey totals in its judge half). 80% power sees about 8c on guarded offers alone, so the primary is guarded minus unguarded on the same games, where the game's luck cancels. The +13.8c in W172.1 is what small bettors lost to everyone; an offer cannot choose them.
Inputs:
- `12_EXPLORATORY/who_pays/` (`RESULT_W172_1.md`, `cells.csv`, `score.py`), `12_EXPLORATORY/posted_price/` (`RESULT_W172_2.md`, `score.py`: the fill model with first and last in line; its saved posts are in git), `12_EXPLORATORY/nhl_overs_maker/` (`RESULT_W174_4.md`), `12_EXPLORATORY/scorer_rest/` (`RESULT_W175_4.md`). In git.
- `12_EXPLORATORY/nhl_who_plays/yardstick.csv.gz`: our price for past hockey games, the guard. In git.
- Kalshi public trades and quotes for finished games before 2026-11-01, hockey 2025-26 only, not used by the four studies above (1,094 games are free): at most 6,000 calls at 5 per second (about 20 minutes). Pull once, in the background, one writer.
- `12_EXPLORATORY/sgp_correlation/`, `12_EXPLORATORY/props_parlays/`, `src/prediction_market_bot/nba_engine/sgp_price.py`, `combo_price.py`, `scripts/nba_combo_shadow.py`, `scripts/combo_rfq_demo.py`. Repo read.

Known limits: already closed or undecided, do not repeat: live hockey overs (174.4), scorer bids (175.4), offers with no price behind them (172.2), taking No on overs (173.2), selling long combos (171.2: under a tenth of a cent). An offer cannot choose who takes it. Prints do not show our place in line: give the first-in-line and last-in-line number for everything, and judge on last. Strike suffixes mean different things by season (GG-2084): N paid at N+1 in 2025-26. The combo log has no memory bound (GG-2081), its fee multiplier is unverified, and the older simulator leaves some draws tied (GG-2083): use `sgp_price.py` for prices, the log only as a list of what was asked. Hockey totals carry no maker fee; check the fee for each family used.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4, M6, M7; the four results above.

1. Expert sheet and SPEC (~25 min), committed before the pull. Fix: hockey totals only, the two strikes nearest the main line, three offer times between 6 hours and 10 minutes before the game, the guard (offer only when our fair price is at least X below the offer, X from old games), the step-away rule on a price jump, $5 at risk a game.
2. Pull (~20 min, in the background) while step 3 runs.
3. His parlay (~35 min). From what the repo holds: how is a same-game parlay priced to him against our correlated price? Rank the leg pairs retail bettors like (star scores and team wins, over and over) by the difference between the price he gets and the price with the true correlation. State the sample. Say what the running shadow log would have to show to settle it, and write one box task that reads that number for the window.
4. The gate (~20 min). On the first half of the games: do guarded offers fill, and is what fills better than unguarded? If the guard changes nothing (difference inside plus or minus 1c and its interval spans zero), stop the game-line half, write it down, and give the rest of the time to step 3.
5. Judge (~30 min). Second half of the games, once: guarded minus unguarded, last in line, cents per contract and dollars a night, 90% by game; then guarded alone. Then the worst night, and the result without the best three games.
6. Build only what passed (~20 min). `house_quote.py`: inputs, offer or refusal, reason in words. Pure, tested, OFF, called by nothing. If it passed, a DRAFT pre-registration for a demo test with its power.

The bar: one judged number for the guard with both queue bounds; one ranked table of parlay pairs with the sample stated.

Output: RESULT_W179_6.md, SPEC, the pull, the parlay table, `house_quote.py` if earned, the box task, the DRAFT if earned.

Handoff (/session-end): does our price make a better house, dollars a night and the worst night, which parlay pair overpays most, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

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

> **Ruled 2026-12-23 09:12 PT: "Yes count hockey."** H-POOLED-1 Amendment 1, written before any look (GG-2169). Look 1 READ 2026-12-23 (due since 12-22 10:00Z once hockey counted, Amendment 1): -0.0435 net per contract [-0.0866, -0.0014], 118 games, z -1.70 against 4.23, not crossed, UNDECIDED, the test continues; Look 2 at 235 games (`looks/LOOK_1.json`).

> **Ruled 2026-12-23 10:00 PT: "Yes proceed with recommendations."** NBA and NHL map demo orders stopped (`PM_MAP_ORDERS_OFF=nhl,nba`); H-EXEC-4 parked, undecided.

> **Ruled 2026-12-23 11:05 PT: "Yes proceed with the install."** `board_engines_install`: the 07:05Z and 14:30Z lines, judged on free memory in the hours they run; 11:00Z is held until 175.3. Rows only, no orders, Kelly 0. **Installed 20:19Z** (box readback), after the leftover `.env.bak_w153_5` was compared (11 of 11 settings match) and deleted on his 12:00 PT approval; it had kept the health check RED and refused the install at 19:16Z. First run 12-24 07:05Z: rows not yet seen.

**Nothing open.** Ruled 2026-12-22 14:25 PT (operator: "Proceed with recommendations for those tactical matters that require operating decisions"), as recommended:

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

