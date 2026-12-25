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

| Part of the project | Now (12-25, after Wave 179) | What SW-12 does with it | Last wave that moved it |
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

## ▶ NOW — WAVE 180 · SW-12 · six blocks, 180.1-180.6 (operator 12-24 21:37 PT: "you're going to give me 6 blocks for 180 as well")

> Operator, 12-24 18:58 PT: "do we even have enough research on our pricing models to justify testing it on the market ... I feel like you keep strategically designing things backwards"

**The order.** Models first. The six subjects are the six prices the bot makes, ranked by what Wave 179 measured. No block tests a bet.

| Block | Subject | Where it stands today | Why it is here |
|---|---|---|---|
| 180.1 | NBA game price | 3.78 points from Kalshi | when we disagree, Kalshi is right about 90% of the way; a new lead closes another 0.3 |
| 180.2 | NBA player price | three versions, none with a full read of tonight's minutes | tonight's minutes were the biggest prop gain we have measured |
| 180.3 | MLB player price | hits, total bases and strikeouts 3 points of chance too high | every hitter line is off the same way, the likely cause was named on 12-16 and never tested |
| 180.4 | NHL player price | points 1.05c under Kalshi and 1.9c under results | same recipe that worked on football players; season runs to June |
| 180.5 | NFL simulated game | a 3-point win comes up 9.5% of the time, it happens 14.8% | every alternate spread and player number comes out of this simulation |
| 180.6 | MLB game price | 0.44 runs (margin), 0.96 (total) from Kalshi | home field and ballpark are missing; must be frozen before March |

**What Wave 179 taught, across sports.** The largest thing left in all three team prices is the same: the same team, missed the same way, night after night. The window tested the lead on the NBA before writing this (`12_EXPLORATORY/nba_player_credit/LEAD.md`): give each game's leftover to the PLAYERS who were on the floor, then add up the players expected tonight. Distance to Kalshi 3.83 to 3.52. More than half of that comes from a better team rating of the same kind (3.64); the players add the rest. On results it is a lead, not proof.
**Hockey's team price is not in this wave.** On winners, 179.3's version scores as close to results as Kalshi does (log loss .6796 against .6819, difference not beyond chance). It is the first price that has earned a betting test, and that test starts with switching it on to log, which needs Earl.

**Whole-project view, rows moved:** DEPTH engines (all six), RUNNING (180.1, 180.2, 180.4 end switch-ready), MLB for March (180.3, 180.6).
**Pushback:** (1) 180.5 is the weakest on timing: the regular season has two weeks left. It is here because playoffs use it and the fault is large; it is the one to skip if a terminal is short. (2) 180.3 and 180.6 have no game until March; they are here because the 2027 test has to be frozen before then. (3) Left out: football team ratings (the closing line is the centre by design, W77.2 and W85), every betting test, and the house side (EL-09).
**Connector:** none needed; each block ends in its own sport's path. The window's own list after this wave is the switch list from 179.1, 179.2 and 179.3, which needs Earl's yes.
**Directives:** D-01, D-04, D-06, D-07, D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-06 (PAM and the player layer, 180.1, 180.2), EL-11 (the engines, all six), EL-05 (the deep player tier, 180.2, 180.4). Not moved: EL-01 (conviction picks come back when a price earns them), EL-08 (UNTOUCHED, with the window), EL-09 (waits for a price).
**Audit:** read-only audit agent, 12-25 00:15 PT, before sending: one block REJECTED, five FIX, all in. It rejected a hockey team-strength block whose premise was false in the code (the rating already carries last season; adding it again gave +.001) and named a weaker model nobody was fixing, baseball hitters, now 180.3. It showed that more than half of the window's basketball lead is a better team rating, not players; that 'no price uses tonight's absences' was wrong; that editing `v3_params.json` would have renamed a live test; and that 180.5 and 180.6 were too big, so a step came out of each.
**Already ours:** used: every table and module Wave 179 committed, the hockey prop quotes (451 games), the basketball prop quotes (127 games), the baseball store. Not used, on purpose: `leaf_map.json` (173.7), player type and referee crew on props (179.2: no gain), the hockey starter swap (179.3: no gain on results), shares by role in football (179.6: lost to proportional), hockey team strength (last season is already in the rating; adding it again gave +.001).

**Pillars:** DEPTH (all six). No PLUMBING block.

**Dependencies:** none. Every block starts now and needs nothing from another.

**Rules for all six.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed with its number. Everything ships OFF: no install, no switch on, no order, Kelly 0. A pre-registration is a DRAFT.
**The two rulers.** (1) Results: the pass rule. (2) Kalshi's last pre-game price: the sharp ruler, reported beside it, before and after. Fit on earlier dates, grade on later ones. Kalshi's price is never an input. Matching Kalshi is the floor, never called an edge.
**Work fast without cutting corners:** SPEC first, then independent pulls and fits as parallel processes, one process writing each file; 50 games before 5,000; saved files before any pull.

**Seals.** No final score, settled result or market outcome of a game on or after 2026-11-01 is used to fit, choose or judge anything. Prices from after that date may be used as the sharp ruler, never joined to results. This season's box scores may be read as INPUTS to a live function. Frozen tests, their order logs, EXP-044c, EXP-NBAPROPS-002, EXP-MLBENGINE-SPLIT-2027, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`: your own rows only, beside the closest existing row. `box_sources.py` and `producers.py`: 180.1 edits the NBA team part, 180.4 the NHL part, 180.5 the NFL part. Commit every file your tests read (`git check-ignore -v <file>`). A gap number is taken live from the log at the moment you write it. `tests/test_generate_project_state.py` may time out on this Mac (GG-2186): not yours.

| Block | Owns |
|---|---|
| 180.1 | `src/prediction_market_bot/nba_engine/season_shifts.py`, `team_form.py`, `season_stakes.py`, `data/reference/season_shift_weights.json`, new `src/prediction_market_bot/nba_engine/player_credit.py` (new), `12_EXPLORATORY/nba_player_credit/` |
| 180.2 | `src/prediction_market_bot/nba_engine/prop_minutes.py`, new `src/prediction_market_bot/nba_engine/props_v2.py`, `scripts/run_nba_engine_props_shadow.py`, new `src/prediction_market_bot/pregame_shadow/nba_engine_props_v2_forecaster.py`, new `12_EXPLORATORY/nba_props_180/` |
| 180.3 | new `src/prediction_market_bot/mlb_engine/player_trips.py`, new `12_EXPLORATORY/mlb_players_180/` |
| 180.4 | `src/prediction_market_bot/nhl_engine/player_layer_v1.py`, new `src/prediction_market_bot/nhl_engine/player_usage_nhl.py`, new `12_EXPLORATORY/nhl_player_180/` |
| 180.5 | `src/prediction_market_bot/nfl_engine/board_v3.py`, new `src/prediction_market_bot/nfl_engine/v4_params.json`, `v3_players.py`, `player_usage.py`, `shape_v4.py`, `draws_adapter.py`, new `12_EXPLORATORY/nfl_sim_180/` |
| 180.6 | `src/prediction_market_bot/mlb_engine/team_form_mlb.py`, new `src/prediction_market_bot/mlb_engine/challenger_2027.py`, new `scripts/run_mlb_challenger_2027.py`, one DRAFT pre-registration in `05_RESEARCH_EXPERIMENTS/`, new `12_EXPLORATORY/mlb_price_180/` |

---

### W180.1 — NBA GAME PRICE: HOW GOOD IS THIS TEAM TONIGHT

```
W180.1 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-1-nba-strength", cd into it, then: python3 scripts/session_start.py W180.1
SUBJECT: NBA game price
BET TEST: none
PURPOSE: DEPTH D4 (NBA). Our price keeps missing the same teams: too high on Washington, Sacramento, Memphis and Brooklyn, too low on Denver, Cleveland and Indiana. When Kalshi disagrees with us on a team, the result lands about 90% of the way to Kalshi's side. Our rating belongs to the team name; it should belong to the players who will be on the floor.
EXPERT: the person who maintains the power ratings at a basketball betting syndicate; would reject a rating that does not move the day a star is traded, and one that needs 25 games to notice.
IF IT WORKS: the price follows the roster: a trade, a shutdown or a return moves it the same day, and the distance to Kalshi drops from 3.78 points to about 3.5. If it fails held out: the shipped version of 179.1 stays, and the result says how much of the team miss is players and how much is something else.
METHODS: M2 (ridge ratings, shrinkage, credit to players), M10 (walk forward, vintages), M3 (gap to the market), M9 (light on the server). Work as the leading expert in plus-minus ratings.
Inputs:
- `12_EXPLORATORY/nba_player_credit/LEAD.md` and `lead.py`: the window's first version and its numbers. In git.
- `12_EXPLORATORY/nba_price_179/` (`RESULT_W179_1.md`, `gap.py`, `after.py`, `weights.py`, `parity50.py`) and `12_EXPLORATORY/nba_joined_run/season_table.csv.gz`. In git.
- NBA event store: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021` (about 10 minutes, 250 MB); look for an existing copy in the main project or a w179 worktree first.
- `src/prediction_market_bot/nba_engine/who_plays.py`: tonight's expected minutes. Repo read.

Known limits: the lead's settings were tried six ways on the same games, so its -0.54 [-1.12, +.01] is a lead, not a result: declare one version first. The same ridge on TEAM names instead of players gives -0.32 and 3.64, so players earn only what they add beyond that (3.52). W92.3 (`12_EXPLORATORY/nba_lineups/results_W92_3.md`) found rotation ratings added nothing beyond last season's carry. 178.3's box-score player value added nothing (weight 0): do not use it as the prior without a new reason. The engine already carries some player information, so credit only the engine's LEFTOVER. The lead used each team's last five games as tonight's rotation; the live version must use `who_plays`. 2025-26 results have been looked at many times.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M3, M9, M10; LEAD.md; RESULT_W179_1.md.

1. Expert sheet and SPEC (~15 min), declaring the one version to be judged. Reproduce LEAD.md first.
2. Build it right (~50 min). Leftover margin per game shared over the players by minutes, ridge toward zero, walking forward by date. Decide by reason, then fix: how last season carries, how old games fade, how rookies and traded players start, offence and defence apart so totals gain too, and whether garbage-time minutes count.
3. Tonight's rotation (~25 min). From `who_plays`, with players now on another roster removed the same day. Test the price on ten real trades and ten long absences: print before, after, and what Kalshi did.
4. Judge once (~20 min). Refit form, stakes, back-to-back and player credit together. Margin squared error, leave one season out, judged on 2022-23 to 2024-25, 95% interval by date below zero against the 179.1 version. Print the detectable size first (about 0.8). Run the same ridge on team names and report both: ship the better one, and call it players only if players beat teams. If the interval touches zero but the ruler improves, write "not proven, closer to Kalshi", weight 0, and do not try more versions. Then the ruler: distance to Kalshi, whole season and February to April. Same for totals, results only.
5. What is left (~20 min). Is the same-team miss gone? The last-5 correlation was .585. Rank the next five misses with sizes.
6. Wire it (~20 min). `player_credit.py` with the same signature as `team_form.shift`; ratings built off the box into one small dated file; read behind `PM_NBA_SEASON_SHIFTS` with its own weight, 0 if it fails; live equals offline on 50 games to 0.05 points; peak memory.

The bar: step 4's rule, and the trade test looks right to a basketball fan.
If step 4 fails: weight 0, and spend the time on step 5, split by trades, absences and coaching change.

Output: RESULT_W180_1.md, SPEC, `player_credit.py` with tests, the ratings file, the trade table.

Handoff (/session-end): distance to Kalshi before and after, the ten trades, five biggest misses, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W180.2 — NBA PLAYER PRICE: TONIGHT'S MINUTES IN THE PRICE

```
W180.2 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-2-nba-props", cd into it, then: python3 scripts/session_start.py W180.2
SUBJECT: NBA player price
BET TEST: none
PURPOSE: DEPTH D4 (NBA players). We have three prop prices: the plain one (season averages), C2 (moves a missing teammate's shots) and S (shrunk averages). None predicts tonight's minutes. 179.2 did, and against the plain price it was the largest gain we have measured on props (log loss -.012, all four stats), with opponent a small second. Whether it beats C2 and S has never been measured. Measure it, then build the one price that uses all of it.
EXPERT: the head of basketball player projections at a sportsbook; would reject a backup priced at 14 minutes on the night he starts, and one spread of outcomes for a steady starter and a streaky shooter.
IF IT WORKS: a second NBA prop price runs beside the frozen one with tonight's minutes, rate per minute, opponent and the right spread of outcomes, ready to log from the first night it is switched on. If it does not get closer to Kalshi's lines: the minutes stay on the row, and the result says whether the miss is in the average or in the spread.
METHODS: M2 (minutes, then rate, then opponent), M1 (score the whole distribution), M10 (known before tip), M3 (gap to the market). Work as the leading expert in NBA player projection.
Inputs:
- `12_EXPLORATORY/nba_props_179/` (`RESULT_W179_2.md`, `score.py`, `FIT.json`, `JUDGE.json`, `quotes.json.gz`: 1,464 Kalshi quotes in 2025-26). In git, no pull.
- `src/prediction_market_bot/nba_engine/prop_minutes.py`, `player_means.py`, `props.py`, `shrunk_means.py`, `attempts.py`. Repo read.
- `12_EXPLORATORY/nba_props_shape/RESULT_W167_5.md` (our averages were low), `12_EXPLORATORY/nba_props_shrunk/`, `12_EXPLORATORY/nba_props_path/RESULT_W176_4.md`. In git.
- NBA event store (command in 180.1's Inputs, about 10 minutes).

Known limits: `props.py` sits on a simulator that leaves some draws tied (GG-2083): price from the average and spread, not from its ties. EXP-NBAPROPS-002 and EXP-047-C2 are frozen: their prices, rows and picks may not move by one byte, so this is a new price beside them, with its own model id. `player_means.py` says its rule changes only by pre-registration: do not edit it. Do not edit `nba_engine_props_forecaster.py` either: C2 hashes its constants. In the runner add one section only. Player type and referee crew earned nothing (179.2). The money look in 179.2 was negative and is closed: do not repeat it. The box's 2026-27 store has no field-goal attempts, so anything that needs shots must say where it gets them or stay out.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M3, M10; RESULT_W179_2.md; RESULT_W167_5.md.

1. Expert sheet and SPEC (~15 min).
2. Where is today's price wrong? (~25 min). On 2025-26: our average against the real one and against the average Kalshi's lines imply, by stat, starter or bench, teammate out, and minutes swing. Split each miss into minutes, rate per minute, and spread.
3. The new average (~40 min). Tonight's minutes (179.2's rule, refit on 2022 to 2025), times a rate per minute that shrinks to the player's own history and moves with recent games, times opponent. What a teammate's absence adds beyond minutes comes from W176.4's measured shares; never count it twice.
4. The spread (~30 min). The chance of 25+ needs more than the average: let the width depend on minutes certainty and on the player. Compare with one fixed width per stat.
5. Judge once (~25 min). Fit on 2022-23 to 2024-25, judge 2025-26: log loss at real line heights, four stats, clustered by game, corrected together, against the plain price, C2 and S on the same rows; the pass is against the best of the three. Then the ruler: distance from our average to Kalshi's on the 1,464 quotes, before and after.
6. Wire it (~20 min). `props_v2.py` writes its price beside the old one on every row, new switch `PM_NBA_PROPS_V2` (new), OFF; old fields byte-identical (tested). Print one saved slate: ten players, old price, new price, Kalshi, and why in words.

The bar: at least three of four stats pass in step 5; the frozen prices are identical.
If step 4 adds nothing: ship the average alone with today's width.

Output: RESULT_W180_2.md, SPEC, the miss table, `props_v2.py` with tests, the ten-player sheet, the switch list.

Handoff (/session-end): distance to Kalshi before and after for each stat, minutes against rate against spread, five biggest misses, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W180.3 — BASEBALL PLAYER PRICE

```
W180.3 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-3-mlb-players", cd into it, then: python3 scripts/session_start.py W180.3
SUBJECT: MLB player price
BET TEST: none
PURPOSE: DEPTH D4 (MLB players). Our baseball simulation is too high on hitters across the board: hits by 3.0 points of chance, total bases by 3.0, strikeouts by 3.3, on 44,000 to 87,000 lines (W160.3). When both the good and the bad outcomes are too high, the likely fault is too many trips to the plate: nobody is ever pinch-hit for or pulled early. That was written down on December 16 and never tested. Props are most of the baseball board, and Opening Day is three months out.
EXPERT: the head of baseball player projections at a sportsbook; would reject a ninth hitter given the same four trips as the leadoff man, and a fix that shaves every price by the same amount.
IF IT WORKS: hits, total bases, home runs, runs batted in and strikeouts are priced from the trips a hitter will really get, and join the 2027 challenger before the season. If trips are not the cause: the result names what is, by ruling out each piece in turn, and the simplest correction that holds on the other season ships instead.
METHODS: M2 (trips first, then what he does with them), M1 (calibration by line height), M10 (known before first pitch), M6 (player totals add up to the team). Work as the leading expert in batter projection.
Inputs:
- `12_EXPLORATORY/mlb_engine/RESULT_W160_3.md` and `12_EXPLORATORY/mlb_engine/w160_3/` (the calibration table and its runner). In git.
- `src/prediction_market_bot/mlb_engine/` (`sim.py`, `pa_model.py`, `lineup_aware.py`, `pit.py`, `store.py`, and `team_form_mlb.py`: `simulate_chain` from 179.5). Repo read, import only.
- The baseball event store on this Mac at `~/mlb_store` (2024 to 2026, every plate appearance) and 179.5's simulation output in `~/mlb_store/w179_5_sim`. If it is not there, rebuild it with 179.5's `12_EXPLORATORY/mlb_price_179/run_sim.py` steps: about 40 minutes, in the background.
- `12_EXPLORATORY/mlb_price_179/RESULT_W179_5.md` and `season_table_mlb.csv.gz`. In git.

Known limits: EXP-MLBENGINE-SPLIT-2027 pins the engine files: import them, never edit them; all new code goes in new files. 180.6 owns the game price (parks, home field, team strength): do not model those here. 179.5's new base-running gives more runs and therefore more trips, which makes this fault LARGER, so measure on both versions. W160.3 found no park effect on hitters: closed. The live hits cell (T4M-PROJ) is another model and is not touched. Lineups in the store are as played: a scratched starter is not in the data, say so.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6, M10; RESULT_W160_3.md; RESULT_W179_5.md.

1. Expert sheet and SPEC (~15 min). Reproduce the hits, total bases and strikeout lines of W160.3's table on a 300-game sample.
2. Where does the extra come from? (~35 min). For each starter: trips simulated against real, by batting-order spot, home or away, score margin, position. Then rates per trip. Split each bias into trips, rate per trip, and spread, and rank them.
3. Trips that end (~40 min). Chance that a starter is replaced before each later trip, from spot in the order, inning, score, position, age and the opposing pitcher's hand; fitted on 2024 and 2025. The home side does not bat in the ninth when ahead: check the simulation knows it.
4. What he does with a trip (~30 min). Shrink a hitter's own rates by how much we have seen of him, let the last two months count more, and give the third time through against a starter its own rate, if the table in step 2 says the rate is part of the fault.
5. Judge once (~25 min). Fit on 2024 and 2025, judge 2026, all games: bias and log loss for hits 1+ and 2+, total bases 2+, home run 1+, strikeouts 1+, runs batted in 1+ if the store can score it; clustered by game, corrected together, against the engine as it is and against a plain level shift. Beat the level shift, or say it did not.
6. Wire it (~20 min). `src/prediction_market_bot/mlb_engine/player_trips.py` (new): from a lineup and a simulated game to player prices, pure, tested, OFF, called by nothing; the sum of hitters equals the team. Print one 2026 game: nine hitters, trips and chance of a hit, old and new, and why.

The bar: hits and total bases bias inside the sample's error in 2026, and log loss better than the level shift on at least three lines.
If step 2 says trips are right: go straight to step 4 and spend the time there.

Output: RESULT_W180_3.md, SPEC, the cause table, `player_trips.py` with tests, the game sheet.

Handoff (/session-end): bias before and after for each line, trips against rate against spread, five biggest misses, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W180.4 — HOCKEY PLAYER PRICE

```
W180.4 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-4-nhl-players", cd into it, then: python3 scripts/session_start.py W180.4
SUBJECT: NHL player price
BET TEST: none
PURPOSE: DEPTH D4 (NHL players). After W175.2's repairs our hockey points price still runs 1.05c under Kalshi and 1.9c under what happened (25.9% against 27.8%, October); goals are right. An older version was clearly behind Kalshi on both (log loss +.014 points, +.005 goals); nobody has re-measured since. The model knows ice time and shot volume but not who a player skates with, whether he is on the first power play this week, or whose shots he gets to assist. The same rebuild cut football players' error by about a tenth on Wave 179.
EXPERT: the lead of hockey player projections at a sportsbook; would reject a winger priced the same with a star centre as without him, and last month's power-play unit.
IF IT WORKS: goals, assists and points are priced from tonight's role, linemates and opponent, inside the same simulated game as the team price, ready to log. If a layer does not help: it stays out, and the result names what Kalshi knows about hockey players that we do not.
METHODS: M2 (ice time, then rate, shrink), M1 (whole distribution), M6 (linemates share points), M10 (known before puck drop). Work as the leading expert in hockey scoring projection.
Inputs:
- `src/prediction_market_bot/nhl_engine/player_layer_v1.py` (its docstring lists what it leaves out) and hockey's own draws file beside it. Repo read.
- `12_EXPLORATORY/nhl_props_live/RESULT_W175_2.md` and its scripts; `12_EXPLORATORY/nhl_props_shape/` (`RESULT_W164_4.md`, `score.py`, `out/collected_nhl_props.jsonl.gz`: Kalshi goals and points ladders for 451 games, 2026-10-15 to 12-18). In git, no pull.
- NHL event store: the main project's `exp_output/NHL_EVENTS` (shifts, play-by-play, box players). Do not fetch it again.
- `12_EXPLORATORY/nfl_player_179/RESULT_W179_6.md`: the recipe, and its warning that the simulation lost part of the gain. In git.

Known limits: only 116 of the 451 games are before 11-01, and W175.2 has used their results; the other 335 give distance to Kalshi only. No assist quotes exist. Real ice time did NOT close the points gap (it went from -1.05c to -1.31c), so ice time alone is not the answer. Outcomes on or after 2026-11-01 may not be joined to those quotes: use the ladders after that date only to measure distance to Kalshi's number, and outcomes only from earlier games and seasons. W175.2 already fixed overtime and who is dressed: start from its version with the switch on. Kalshi lists no shots market. Power-play units and lines are read from shifts of games already played; tonight's lines are not in the store, so "last game's unit" is the rule and say so. Two legs of one hockey game stay unpriceable (GG-2155).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M6, M10; RESULT_W175_2.md; RESULT_W179_6.md.

1. Expert sheet and SPEC (~15 min).
2. The yardstick, and why points run low (~45 min). One table, skater by game, 2022-23 to October 2026: what today's layer expects and what happened for ice time, power-play time, shots, goals, assists, points. Lean and error by role, line, power-play unit, star centre in or out. Then why points run low: start with assists per goal (the layer assumes 10% of goals have none), then who gets them.
3. Role now (~20 min). Ice time and power-play share that move quickly when a role changes; vacated minutes when a teammate is out.
4. Who with (~35 min). Assists and goals depend on linemates: a player's chance rate given the finishing and passing of the two forwards he plays with most, shrunk hard. Then the opponent: goals allowed is already in the team number, so only the split between power play and even strength may change here.
5. Judge once (~25 min). Fit on 2022-23 to 2024-25; judge 2025-26 and October 2026: log loss of 1+ goal, 1+ assist, 1+ point, 2+ points, clustered by game, corrected together, against today's layer. Judge the SIMULATED game's output, not only the table behind it. Then the ruler: distance from our chance to Kalshi's on the 451 games, before and after, and the lean in cents.
6. Wire it (~20 min). `player_usage_nhl.py` feeds rates to the layer behind a new switch `PM_NHL_PLAYER_USAGE` (new), OFF is byte-identical; team goals still equal the sum of the players'. Print one game: every skater, old, new, Kalshi, and why.

The bar: at least three of four in step 5, in the simulated output.
If linemates add nothing: ship role alone, and put the time into why points run low.

Output: RESULT_W180_4.md, SPEC, the yardstick table, `player_usage_nhl.py` with tests, the game sheet.

Handoff (/session-end): distance to Kalshi before and after for goals and points, five biggest misses, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W180.5 — THE FOOTBALL SIMULATION: SCORES AND PLAYERS TOGETHER

```
W180.5 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-5-nfl-sim", cd into it, then: python3 scripts/session_start.py W180.5
SUBJECT: NFL simulated game
BET TEST: none
PURPOSE: DEPTH D4 (NFL), GG-2185. Every football price except the main line comes out of one simulated game, and that game ends wrong: a 3-point margin comes up 9.5% of the time against 14.8% in life, 6 is short, 10 is too common, totals are too narrow. It also loses most of the better player model built in 179.6 on the way through. One simulation, one terminal.
EXPERT: the person who built a sportsbook's football simulator; would reject patching the final margin by hand when the last four minutes are played with no clock strategy.
IF IT WORKS: alternate spreads, team totals, player yards and parlay legs all come from a game that ends the way football games end, in time for the playoffs. If play-calling rules do not fix it: a tested correction on the final scores ships instead, and the older board keeps the alternate spreads until then.
METHODS: M1 (score single margins and the whole spread), M6 (one simulation prices everything), M10, M12 (playoffs). Work as the leading expert in play-by-play football simulation.
Inputs:
- `src/prediction_market_bot/nfl_engine/board_v3.py` (its docstring lists the gaps: no late-game clock management, no two-point tries, no two-minute logic), `board_v2.py` (closer on 3, 6 and 10), `shape_v4.py`, `v3_players.py`, `player_usage.py`, `draws_adapter.py`. Repo read.
- `12_EXPLORATORY/nfl_price_179/` (`RESULT_W179_4.md`, `SHAPE.md`, `shape_test.py`, `fit_s2.py`). In git.
- `12_EXPLORATORY/nfl_player_179/` (`RESULT_W179_6.md`, `sim_grade.py`, `sim_grade.json`, `yardstick_rows.csv.gz`, `study.py`). In git.
- nflverse play-by-play 2016 to 2026 from github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_<year>.csv.gz: 11 files, about 170 MB, 5 minutes. Save outside git.

Known limits: the centre stays the market's spread and total. Do not test our line against the close (W77.2, W85). v3's play parameters were fitted on 2013 to 2025, so only 2026 is clean: fit new pieces leaving one season out. `shape_v4.py` widens totals under 40 and is a patch: if the simulation is fixed, show whether it is still needed. EXP-NFLINPLAY-004 is live: do not touch its files. The challenger logs from v3 today and names itself by the bytes of `v3_params.json`: that file is not edited, OFF is byte-identical, ON carries a new model id.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M6, M10, M12; RESULT_W179_4.md; RESULT_W179_6.md; the docstring of `board_v3.py`.

1. Expert sheet and SPEC (~15 min).
2. Why not 3? (~25 min). Follow the score through real and simulated games: state with five minutes left, field goals to tie or lead, kneel-downs, fourth downs, two-point tries, overtime. Rank the causes by how much of the missing 5% each one carries.
3. Fix the ending (~55 min). Fit the top three causes from play-by-play (likely run or pass and pace by lead and time, kick or go, overtime played out by the current rule). Add them in order of size, new numbers in `v4_params.json`. Then, only for what is still off, a fitted correction on the final margins.
4. Carry the players through (~35 min). 179.6's gain on catches was -0.31 in its table and -0.09 in the game. Find where it is lost (team throws, catch rate, only eight players a team) and fix it. The quarterback rebuild is not in this block: list what it needs.
5. Judge once (~25 min). Leave one season out, 2016 to October 2026: chance of each margin from 1 to 14, whole spread of margin and total, team totals. Players: 179.6's `sim_grade.py`, 2025 and 2026 before November, four stats. Everything against today's v3.
6. Wire it (~10 min) behind one new switch `PM_NFL_SIM_V4` (new), OFF. Run time and peak memory for a full slate. One playoff game priced end to end with every line.

The bar: margins 3, 6 and 10 inside sampling error with the total spread no worse; receptions clearly better in the simulated game, other stats no worse.
If step 3 does not get there in its time: ship the fitted correction alone, leaving one season out, and go on to step 4.

Output: RESULT_W180_5.md, SPEC, the cause table, the new ending with tests, the player path fix, the playoff sheet.

Handoff (/session-end): chance of 3, 6, 7, 10 before and after against real, player error in the game before and after, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W180.6 — BASEBALL GAME PRICE: HOME FIELD, BALLPARK, AND A FROZEN CHALLENGER

```
W180.6 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w180-6-mlb-price", cd into it, then: python3 scripts/session_start.py W180.6
SUBJECT: MLB game price
BET TEST: none
PURPOSE: DEPTH D4 (MLB). 179.5 found why we ran under (runners moved by fixed rules) and halved part of the gap to Kalshi. Two plain things are still missing: the simulation gives the home team no advantage (50% against 53% real), and it treats Denver like Seattle. Finish the price, then write the challenger that runs from Opening Day beside the frozen test.
EXPERT: the head of baseball run modelling at a professional betting group; would reject a home edge added to the final score by hand, and a park factor from one season.
IF IT WORKS: Opening Day has a second baseball price, frozen and pre-registered, that knows the park, the home edge, the starter and the team, with its own log. If park or home field do not help results: they stay out, the level is held by a constant that says so, and the challenger ships without them.
METHODS: M2 (many-year factors, heavy shrinkage), M10 (vintages, frozen before the first game), M3 (gap to the market), M1. Work as the leading expert in baseball run environments.
Inputs:
- `12_EXPLORATORY/mlb_price_179/`: `RESULT_W179_5.md`, `SPEC.md`, `season_table_mlb.csv.gz` (7,288 games), `run_sim.py`, `build_table.py`, `analyze.py`, `ruler.py`. In git. Its simulation output is on this Mac at `~/mlb_store/w179_5_sim`, and the event store at `~/mlb_store`.
- `src/prediction_market_bot/mlb_engine/team_form_mlb.py` (`pa_transitions`, `simulate_chain`). Repo read.
- `12_EXPLORATORY/mlb_engine/RESULT_W160_3.md` (the old park test). In git.
- Final scores and parks for 2015 to 2023 through the schedule route in `scripts/fetch_mlb_game_history.py`, one call a month: about 70 calls at 1 per second, 2 minutes. If the source refuses, stop there and use 2024 to 2026.
- `05_RESEARCH_EXPERIMENTS/` baseball pre-registration EXP-MLBENGINE-SPLIT-2027, for the format and what it pins. Repo read.

Known limits: W160.3 found no park effect, on the old base-running and on player props; the measure here is different, so the window reopened it for game totals only (its call, logged 12-25; Earl can close it again). The window's own quick check with parks learned from 2024 and 2025 did NOT clear on 2026 results (-.03 squared runs, t -0.65), while Kalshi differs from us by +.88 runs in Colorado and -.44 in Seattle: two seasons are too few, use ten and shrink. The frozen test's engine files are not edited: the challenger imports, never changes. Hitters are 180.3's: leave a slot for them in the challenger, do not build them. 2026's Kalshi quotes have been used twice: a third use is description, not proof. Weather is not held.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M3, M10; RESULT_W179_5.md.

1. Expert sheet and SPEC (~15 min).
2. Home field (~25 min). Where does it come from: plate appearances, last at-bat, starters? Put it in the plate-appearance odds, fitted on earlier seasons, and check the home win rate, margin and total together.
3. Ballpark (~50 min). Ten years of runs by park, own team's strength removed, shrunk, with changes of park or dimensions handled (the Athletics, Tampa Bay). Test as runs, then split into home runs and other hits. Fit on seasons before the judged one.
4. Join and judge once (~30 min). Fit on 2025, judge 2026, and the reverse: margin plus total squared error against 179.5's declared version and against a level-only refit, 95% by date. Then the ruler: distance to Kalshi, before and after, by park.
5. The challenger (~35 min). `challenger_2027.py`: one function from a game to a price, coefficients in one frozen file with its hash, its own log name, and a runner script that nothing schedules. A DRAFT pre-registration with its power, primary measure and first look date. Update the March list.

The bar: home win rate inside sampling error in all three seasons; step 4 judged against the level-only refit, not only against the old engine; the challenger prices one 2026 slate end to end.
If the store is not at `~/mlb_store`: do steps 2 to 4 from `season_table_mlb.csv.gz` as run adjustments, and write step 5 in full.

Output: RESULT_W180_6.md, SPEC, park table, `challenger_2027.py` with tests, the DRAFT, the March list.

Handoff (/session-end): distance to Kalshi before and after, whether park helps results or only the ruler, what is left for March, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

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

> **Ruled 2026-12-25 02:06 PT: "And yes -- proceed with recommendations."** The window proposed, he approved. All fake money or logging only.
> 1. `props_arm_orders_install` (:47 to :42): approved. First try 10:09Z REFUSED by Hard Rule 14 (a football recorder was silent, GG-2187, fixed since). The window re-runs it when that alarm clears; it does not go around the guard.
> 2. **Better NBA price** (`PM_NBA_WHO_PLAYS`, `PM_NBA_SEASON_SHIFTS`): ON from the 14:30Z run. Memory peak 238 MB of 300. No orders follow it.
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

