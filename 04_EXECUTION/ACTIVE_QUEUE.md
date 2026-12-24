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

| Part of the project | Now (12-24, after Wave 177) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 80 of 180 cells logging; NFL in-play back on Kalshi's feed 12-24 (#909), four last-quarter cells added; NBA in-play recorder ready (177.5) | the NBA recorder waits for Earl by name; 178.6 marks games not to price | #909 |
| **DEPTH** engines, factors | who is playing closes 40% of the NBA gap to Kalshi (177.1); the rest opens in February | 178.1 form, 178.2 stakes, 178.3 player value; 178.5 hockey, 178.6 football | 177.1 |
| **DEPTH** PAM | no leaf on game lines or scorers; types carried no weight in the reason score (177.2). PAM and matchup filters never reach a props row (GG-2175) | the window wires the props rows | 177.2 |
| **DEPTH** Muse, qualitative | inactives, lineups and the NBA injury report have readers; hockey injuries have a contract, no reader | 178.5 reads them | 177.1 |
| **EXECUTION** | NBA and NHL map orders stopped 12-23; the NBA props stream never placed an order until its fault was fixed 12-24 (GG-2175; first chance 12-25); exits: hold (177.3); order permit and exit manager built, OFF | the window checks the first props orders and moves the job earlier | 177.3 |
| **PROOF** | game lines at the ask pay in no wide leaf (174.1); no map leaf passes luck (173.7) | no new test block in 175 | 174 |
| **RUNNING** | about 150 components off or not writing (box 12-23) | 178.4: who-plays, the late pass and a nightly score against Kalshi | #909 |
| **Risk and sizing** | Kelly 0; order permit, game limit and paper size built, OFF; the $1 floor on unproven picks is the loss (177.4) | nothing this wave | 177.4 |
| **MLB** | engine closed against 2026 prices; three 2027 questions drafted | sized in Wave 178-179, before March | 173.3 |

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

## ▶ NOW — WAVE 178 · SW-12 · six blocks, 178.1-178.6 (operator 12-24 09:59 PT: "please make sure you don't waste the next one ... send me 6 for the next wave")

> Operator, 12-24 09:59 PT: "177 is finished - you fucked up the last wave, please make sure you don't waste the next one. Confirm receipt then send me 6 for the next wave"

**What 178 is for: the engine recognises the teams it is pricing, all season.** One finding decides the wave, and it was tested before the wave was written.

**What the joined run found (12-24, `12_EXPLORATORY/nba_joined_run/README.md`).**
- Knowing who is playing (177.1) closes about 40% of the NBA engine's gap to Kalshi's price: winner Brier gap .0180 to .0108, spread .0242 to .0153.
- In December and January our price is about level with Kalshi's. From February it falls away: .0105, .0186, .0356 behind in February, March and April. Kalshi's margins spread out to 12.7 points by April; ours stay at 7.
- The reason is in the code. `ratings.add_ratings` weighs a game in October the same as one last week, and nothing knows a team has quit, sold its best players or locked its seed.
- Pilot on 2022-23 to 2024-25 (the gap itself was found on 2025-26): carrying forward how far a team has beaten the engine over its last 25 games (`l25`) lowers squared error by 1.37 [0.33, 2.47] on all 3,642 games, and in each season on the late ones (-1.86 [-3.81, +0.05], 1,380 games). It passes the wave's rule already: it is the floor, not the goal.
- It is December 24. February is five weeks away. That is the deadline this wave works to.

- **178.1** Team strength that moves with the season.
- **178.2** Know which teams have quit, and which have nothing left to play for.
- **178.3** A star counts as a star, not as minutes.
- **178.4** Join them and run them every night, scored against Kalshi.
- **178.5** The same for hockey.
- **178.6** The same for football, in time for the last week.

**Whole-project view, rows moved:** DEPTH engines (178.1, 178.2, 178.3, 178.5, 178.6), DEPTH Muse and qualitative (178.5: hockey injuries), RUNNING (178.4), PROOF (178.4: the nightly score). SW-12 goal 3 (one NBA path end to end), and its copy to two sports.

**Pushback:** (1) DOCTRINE §7 pauses engine work aimed only at beating the mid to Wave 180. This wave improves the engine, so say plainly why it is allowed: the engine is an input to every tree, every prop, parlay and in-game price is drawn from it, and from February to April it sits 5 to 12 points from Kalshi on four to nine teams a month. It leans on §7's exemption for engines that are tree inputs; Earl can object. No block is judged on profit and none may claim it. (2) The lead came from 2025-26, so 2025-26 cannot prove it. The three earlier seasons judge; 2025-26 is
shown beside them and labelled; February to April 2027 is the real test and 178.4 builds what will score it. (3) A better engine is still behind Kalshi in every month after January even with the pilot's fix (14.7 points of error against 14.0). Expect a smaller gap, not a winning bet. (4) Left out: MLB (sizing, Wave 179), the Syndicate32 teardown (EL-08, longest wait on Earl's list; first candidate for 179), bets that act on this (177.2's
score failed; there is nothing honest to route yet).
**Connector:** 178.4: one module adds 178.1, 178.2 and 178.3 to the board's means, so every line and prop moves together.
**Directives:** D-01, D-04, D-06, D-07, D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-10 (SHRUNK: pipes feeding each other; 178.4 joins three into one price), EL-11 (178.2, 178.3, 178.5: who is out, who has quit), EL-07 (every in-game price starts from this engine). Not moved: EL-08, EL-09, EL-04, EL-06, EL-05 (his timing).
**Audit:** read-only audit agent, 12-24 11:30 PT, before sending: finding and pilot reproduced; one SEND, five FIX, no REJECT; every fix is in. The ones that mattered: 178.1 could not have run live, because the server never kept what the engine expected of past games (178.4 now builds that file and it is part of the interface); the power line quoted the wrong games; I had overstated the gap on the worst teams; I said earlier seasons have no injury reports and they are in git; three pieces fitted to the same error would have been added up (one joint fit, judged as a sum, is fixed above); and no block said what changes in a bet (178.4 step 6).
**Already ours:** used: `season_table.csv.gz` (the yardstick), `who_plays.py` and its late pass (177.1), the injury reports in git, `ratings.py`, the NBA, NHL and NFL event stores, the NHL engine and its goalie inputs, `nfl_schedule.csv` (sportsbook lines 2022 to 2026), Muse's hockey and football files. Not used, on purpose: the reason score (177.2, failed), the floor price (177.5, no gain), PAM means (no gain on winners), `leaf_map.json`.

**Pillars:** DEPTH (178.1, 178.2, 178.3, 178.5, 178.6) · PROOF and RUNNING (178.4). No PLUMBING block.

**Dependencies:** none that make a block wait. The three NBA pieces never import each other; they meet in one file format:
- **`shift.csv.gz`** in each of 178.1, 178.2, 178.3's own folder: `game_id, shift_margin, shift_total`, points to ADD to `eng_margin` and `eng_total`, one row for every game of `season_table.csv.gz`, 0 when unknown. Each season's shifts use weights fitted on the other seasons (2025-26: on the three before it).
- **a live function** in the block's module: `shift(home, away, game_date, as_of, inputs) -> {"margin": x, "total": y, "why": "one plain sentence"}`, never raises, returns zeros with a reason when an input is missing. `inputs` is a dict 178.4 fills on the box:
  `games` and `player_rows` (`nba_engine_props_forecaster.parse_box`: scores; minutes, points, rebounds, assists, threes made per player), `attempts` (`nba_engine_props_c2_forecaster.parse_attempts`: shots and threes tried; **no free throws**), `prev_season` (`data/reference/nba_prev_season_2025_26.json`), and `residuals`: this season's games as `game_id, date, home, away, eng_margin, eng_total, margin, total`.
- **`residuals` is new and 178.4 owns it.** The box has never kept what the engine expected of a past game, so without this file 178.1 cannot run live. 178.4 builds it once for October 20 to today, off the box, commits it, and appends to it nightly. Everyone else reads a slice of `season_table.csv.gz` in the same columns.
- 178.4 builds against a stub of that signature.
- **Joining them is fixed now, not at the landing.** All three aim at the same leftover error, so adding them as they are would count one thing twice. The window fits one weight for each, together, leaving one season out, and judges the SUM with the same pass rule against `l25` alone. Only the sum is switched on.

**One pass rule for 178.1, 178.2 and 178.3 (fixed here, not by the block).** Squared error of `margin - (eng_margin + shift_margin)` against no shift, seasons 2022-23 to 2024-25 only, each season judged with weights from the others: the pooled change is below zero with its 95% interval (date-clustered bootstrap, 4,000 draws, seed 20261224) and below zero in at least two of the three seasons. 178.1 and 178.3 on all 3,642 games; 178.2 on games after a team's 50th. Totals the same way, reported, not required.
2025-26 is printed beside it with Kalshi's error and called "seen before". One declared version is judged; every other version tried is listed with its number (the pilot already compared about eight on these seasons: say so).
**What this can see.** All 3,642 games: standard error 0.52, so 80% power needs a drop of about 1.5 (178.1, 178.3); the pilot's is 1.4. 178.2 on 1,380 late games: standard error 0.98, and its flag separates the two teams in 29% of them, so it needs a true effect near 3 points a game; the crude flag showed +0.8, -1.6, -3.2. A smaller true gain can fail; say "too small to see", not "nothing there".

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Expert sheet before any code. Everything ships OFF: no install, no switch on, no order, Kelly 0. A pre-registration is a DRAFT.

**Seals.** One exception, as an INPUT only: `residuals` holds this season's scores, exactly as the engine's own ratings do now. No final score, settled result or market outcome of a game on or after 2026-11-01 is used to fit, choose or judge anything. This season's box scores may be read as INPUTS to a live function, as the engine reads them now. Frozen tests, their order logs, EXP-044c, `live_v3.py` and `leaf_map.json` are not edited.

**Data.** NBA: `python -m prediction_market_bot.c1_signal_ingestion.nba_event_store --root exp_output/NBA_EVENTS --min-season 2021` (public GitHub releases, about 10 minutes, 250 MB); look for the 177 copy in the main project's `exp_output/` first. Kalshi calls: none in this wave.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`: add your own rows only, never at the end of a list another block also appends to (put yours beside the closest existing row; two appends at the end stopped the last landing), and leave "Last reviewed" lines alone. `market_type_registry.py`, `ratings.py`, `engine_v4.py`: nobody edits them.

| Block | Owns |
|---|---|
| 178.1 | new `src/prediction_market_bot/nba_engine/team_form.py`, new `12_EXPLORATORY/nba_team_form/` |
| 178.2 | new `src/prediction_market_bot/nba_engine/season_stakes.py`, new `12_EXPLORATORY/nba_season_stakes/` |
| 178.3 | new `src/prediction_market_bot/nba_engine/player_value.py`, `src/prediction_market_bot/nba_engine/who_plays.py`, `scripts/run_nba_engine_props_shadow.py` (roster rule only), new `12_EXPLORATORY/nba_player_value/` |
| 178.4 | new `src/prediction_market_bot/nba_engine/season_shifts.py`, `src/prediction_market_bot/nba_engine/engine_v4_pam.py`, `src/prediction_market_bot/board_draws/box_sources.py` (all of it, for the whole wave), new `data/reference/nba_residuals_2026_27.csv`, `scripts/run_nba_late_reprice.py`, new `scripts/engine_vs_kalshi_nightly.py`, new `12_EXPLORATORY/nba_season_shifts/` |
| 178.5 | new `src/prediction_market_bot/nhl_engine/who_plays_nhl.py`, `src/prediction_market_bot/nhl_engine/board_draws_v1.py`, new `12_EXPLORATORY/nhl_who_plays/` |
| 178.6 | new `src/prediction_market_bot/nfl_engine/season_stakes_nfl.py`, new `12_EXPLORATORY/nfl_season_stakes/` |

---

### W178.1 — TEAM STRENGTH THAT MOVES WITH THE SEASON

```
W178.1 - DEPTH - MODEL: Sonnet - ~2.5 h
PURPOSE: DEPTH D4. Our rating of a team is its season average. By March that is a picture of a team that no longer exists: traded, hurt, better, worse. Build a rating that moves, on top of the engine, and prove it on seasons nobody used to find the problem.
EXPERT: the ratings lead at a sportsbook who re-rates 30 teams every morning; would reject a rating that chases three hot shooting nights, and one that needs a month to notice a trade.
IF IT WORKS: every NBA line and prop starts from where a team is now; the shift is one of three 178.4 adds to the board's means. If nothing beats the pilot's three-line version (`l25`): `l25` ships as it is, the engine still starts moving with the season, and the result says what the extra ideas were worth.
METHODS: M2 (shrinkage, updating a rating), M10 (reproduce the pilot before improving it), M3 (the difference is what matters, not the level). Work as the leading expert in in-season team ratings.
Inputs:
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz`: every regular-season game 2022-23 to 2025-26 with what the engine expected and what happened. This is the yardstick. In git.
- `12_EXPLORATORY/nba_joined_run/pilot.py`: the `l25` line is the version to beat (sum of the last 25 residuals over n + 25). Repo read.
- `src/prediction_market_bot/nba_engine/ratings.py` (`add_ratings`: season mean shrunk to last season by 20 games). Read, never edit.
- NBA event store: `possessions`, `team_box`, `shots` for shooting luck; `game_rosters` for trades.
- `src/prediction_market_bot/nba_engine/temporal_evolution.py` (`asof_ew`, `blend_weight_by_game`): reuse them. The auditor found no earlier NBA test of form or decay on the margin.

Known limits: `eng_margin` already contains injuries and matchups, so the residual is what is left after both. Early in a season the residual also carries a stale prior. Opponent strength is inside `eng_margin`; do not correct for it twice.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M3, M10; `12_EXPLORATORY/nba_joined_run/README.md`; the wave's pass rule.

1. Expert sheet and SPEC (~20 min): the declared update rule, the ideas it is allowed to try, in order, and the one version that will be judged.
2. Reproduce the pilot from the table (~10 min): -1.37 on 3,642 games, -1.86 on 1,380 late ones. If they do not come back, stop and say why.
3. Build (~60 min). A daily update of each team's offence and defence as a drifting quantity: today's estimate, how sure we are, how fast it drifts. Try, on two seasons at a time and judged on the third: (a) drift speed, constant or faster after the trade deadline; (b) splitting a surprise into three-point luck (what went in against what those shooters usually make) and the rest, and trusting the luck less (no free throws: the box does not have the attempts); (c) a jump in uncertainty when at least 15% of a team's minutes changes hands by trade.
4. Judge the declared version once with the wave's pass rule (~20 min). Then print, for 2025-26, the seven teams in the README and what the new rating said about each on 1 February, 1 March and 1 April beside Kalshi's.
5. Live function (~30 min): `team_form.shift(...)` as the wave defines it, from `inputs` (`residuals`, `attempts`, `player_rows`). It must rebuild its state from the season's games in under 5 seconds and 60 MB without pandas. Test: on 2025-26 it gives the same number as the offline path to 0.05 points on 50 random games.

The bar: the wave's pass rule, a larger drop than `l25`'s -1.37 (or `l25` ships), and the live function equals the offline one.

Output: RESULT_W178_1.md, SPEC, `team_form.py` with tests, `shift.csv.gz` (weights from other seasons only), the seven-team table.

Handoff (/session-end): the pass-rule line, how many days the rating takes to believe a 5-point change, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W178.2 — WHICH TEAMS HAVE QUIT

```
W178.2 - DEPTH - MODEL: Sonnet - ~2.5 h
PURPOSE: DEPTH D5(b), a factor class we have never had: what a team is playing for. In March and April Kalshi had Sacramento 8 points worse than we did, Washington 7, Memphis and Milwaukee 5 (Sacramento 12 in April). A team that wants to lose, or has nothing left to win, is not the team its season average describes.
EXPERT: the NBA trader who runs the last six weeks of the season; would reject "bad record" as the definition of quitting, and any flag that uses standings from after tip-off.
IF IT WORKS: from February the engine marks down teams that have shut down and teams resting before the playoffs, before the market is asked; it is one of three shifts 178.4 adds, and the reason is written on the row in words. If it fails: the engine gets no such shift, 178.1's moving rating carries what it can, and the result says which signal was seen in play but not in the score.
METHODS: M2 (small samples, shrink hard), M12 (known before tip or it does not count), M5 (one hypothesis, few variants). Work as the leading expert in late-season incentives.
Inputs:
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz` (yardstick) and `pilot.py` (`bad`: bottom eight and under .420 after 55 games; it moved the margin +0.8, -1.6, -3.2, -5.0 points by season and did not help held out). In git.
- NBA event store: `player_box` (who played, how long), `schedule`, `game_rosters`. Standings are built from results before each date.
- Injury reports before tip, all four seasons, in git: `12_EXPLORATORY/20261012_nba_points_minutes/inj/` (from 2022-10-18), `12_EXPLORATORY/20261013_nba_games_availability/` and its `inj2026/`; `load_inj` in `run_w93_1.py` reads them.

Known limits: about 8 teams a season, three seasons: roughly 25 cases and an effect that is growing, so earlier seasons understate today. That is the honest limit of this block; the SPEC says what size of effect 25 cases can show. `eng_margin` already knows who was listed out, so what is left is behaviour the injury report does not show: healthy veterans playing 20 minutes, or sitting out the fourth quarter. The draft: only rules known at the time may be used (lottery odds, play-in lines, first-round picks owed by protection where a free public source
says so; otherwise leave it out and name the gap).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M5, M12; `12_EXPLORATORY/nba_joined_run/README.md`; the wave's pass rule.

1. Expert sheet and SPEC (~25 min). Four states in words, each computable the morning of the game: PLAYING (something to win), SHUT DOWN (out of it and acting like it), SAFE (seed locked, resting), DESPERATE (play-in line within two games). Say which behaviour turns a bad team into a SHUT DOWN one.
2. Build the states (~50 min) for all four seasons, from standings (games back of tenth, games left, magic numbers) and from behaviour: share of minutes going to the team's best five by last season's and this season's minutes, over the last ten games against before the deadline; rookies' and two-way players' share.
3. Look with your own eyes (~10 min). Print every team that entered SHUT DOWN or SAFE, with the date, for 2023-24 and 2024-25. If the list would make an NBA fan laugh, fix the definition before any score is computed.
4. Fit and judge (~35 min). A margin and a total shift per state pair, shrunk toward zero, weights from the other seasons, the wave's pass rule on games after the 50th. The number that matters is the average miss on the games where a state applied, before and after, by season: is it still growing? "Too small to see" is a likely verdict and an honest one.
5. Live function (~30 min): `season_stakes.shift(...)` from `inputs`, with `why` in plain words ("Washington have shut down: best five down to 38% of the minutes, 14 games back"). Under 60 MB, no pandas. Test against the offline path. Then print tonight's state for all 30 teams, as the morning of 24 December: it is early, most should say PLAYING.

The bar: the wave's pass rule, and step 3's list reads right.

Output: RESULT_W178_2.md, SPEC, `season_stakes.py` with tests, `shift.csv.gz` (weights from other seasons only), the list from step 3, the 30-team table for today.

Handoff (/session-end): the pass-rule line, the effect by season, the date the first team is likely to flip this season, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W178.3 — A STAR COUNTS AS A STAR

```
W178.3 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D4 and GG-2181, GG-2180. 177.1 taught the engine who is out, and it takes off the same number of points for a star and a role player with equal minutes. When Kawhi Leonard sat, our price moved two points. Give each player a value, move the margin by the value that is missing, and stop pricing players for teams they have left.
EXPERT: the head of player ratings at an NBA team; would reject a plus-minus number from 400 minutes, and a value that uses the season it is judged on.
IF IT WORKS: an absence is worth what the player is worth, on the margin and the total, in the same draws as his teammates' props; the live props stop listing players who were traded. If it fails: minutes stay the measure, 177.1 stands as it is, and the result says how much of a star's value the minutes already carried.
METHODS: M2 (availability, shrinkage by sample), M10 (reproduce 177.1's line first), M12 (rating date before game date). Work as the leading expert in player impact ratings.
Inputs:
- `src/prediction_market_bot/nba_engine/who_plays.py` (177.1: `team_factors`, `rating`, `compose`), its result `12_EXPLORATORY/nba_who_plays/RESULT_W177_1.md` and `reproduce.py`. Repo read.
- `src/prediction_market_bot/c1_signal_ingestion/nba_lineups.py` (`build_stints`, `player_asof_ratings`): who was on the floor and the score, 2021 on. Repo read.
- `12_EXPLORATORY/nba_joined_run/season_table.csv.gz` (yardstick), and the injury reports before tip for ALL FOUR seasons, in git: `12_EXPLORATORY/20261012_nba_points_minutes/inj/` (from 2022-10-18) and `12_EXPLORATORY/20261013_nba_games_availability/` with `inj2026/`; `load_inj` (`run_w93_1.py`) reads them, coverage 95 to 99% (GG-2174, that half is closed).
- `scripts/run_nba_engine_props_shadow.py` and `src/prediction_market_bot/pregame_shadow/nba_engine_props_forecaster.py` (`parse_box`): the live props roster that keeps traded players (GG-2181).

Known limits: already tried, read it first: `12_EXPLORATORY/nba_lineups/results_W92_3.md` found an on/off lineup rating added nothing to the margin beyond last season's, and only availability moved it. The engine also carries a player rating (`who_plays.team_factors`, `lineup_net`) that ignores who is out. What is new here is value TIMES absence: do not rebuild the lineup rating. `eng_margin` already holds the minutes-based absence, so fit the value on what is left. Use the report as it stood 60 minutes before tip, never who played. On-court plus-minus is noisy: blend it with a box-score value and shrink by minutes.
GG-2182: the older report parser cuts some surnames; use 177.1's matcher. The late pass has a memory limit: 178.4 owns that file.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M10, M12; RESULT_W177_1.md; GG-2180, GG-2181, GG-2182; the wave's pass rule.

1. Expert sheet and SPEC (~20 min): the value in points per 100 possessions, how it is shrunk, what a replacement is worth.
2. Reproduce (~15 min) one line of 177.1 (spread Brier against today's engine, 1,130 games, -.0067) so the ground is firm.
3. Player values (~50 min) as of each game date: regularised plus-minus from stints of earlier seasons plus this season to date, blended with a box-score value. Print the top 20 and the ten biggest movers for 1 February 2026. An NBA fan should nod.
4. Shift (~35 min). Value missing tonight, less what the replacements bring, for margin; pace and scoring for the total. Weights from the other seasons; the wave's pass rule on all games. Then the number that matters to Earl: games where a top-40 player was out, error with and without the shift.
5. Wire (~40 min). `player_value.shift(...)` as the wave defines it, and a small committed values file (names, value, minutes, date) that the box can read; `who_plays.compose` passes the names out. Rerun 177.1's five games and add one column.
6. Rosters (~15 min). `who_plays.moved_on` already does this when `PM_NBA_WHO_PLAYS` is on; the older props path does not. Call it there, behind a new switch, default OFF, with a count of rows it would remove from the latest saved slate. Test with Harden and Davis (GG-2181).

The bar: the wave's pass rule; the five-game table with stars and role players priced apart.

Output: RESULT_W178_3.md, SPEC, `player_value.py`, the values file, tests, `shift.csv.gz` (weights from other seasons only), the five games, the roster switch.

Handoff (/session-end): the pass-rule line, the top-40 number, rows the roster rule removes, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W178.4 — ONE PRICE, EVERY NIGHT, SCORED AGAINST KALSHI

```
W178.4 - PROOF and RUNNING - MODEL: Sonnet - ~3.5 h
PURPOSE: PROOF P1, RUNNING R1. 177.1 is proven and switched off; three more pieces land with this wave. Build the one place they join, make it light enough for the server, and score it against Kalshi every night so February answers the question and nobody has to.
EXPERT: the engineer who runs a pricing desk's overnight jobs; would reject four switches that can disagree, a job that fits in memory only on a good night, and a scoreboard that can quietly miss a game.
IF IT WORKS: one switch prices the NBA board with who is playing, form, stakes and player value together, within one capture of the news, and a nightly line says how far we were from Kalshi and from the result, with and without each piece; the window turns it on. If it does not fit the server's memory: the board runs with the pieces at 07:05Z and 14:30Z only, the late pass waits, and the handoff gives the megabytes it is over by.
Power: 501 games February to April, spread Brier paired by game (sd .057, 2025-26): detects 0.71c, expected 0.90c (Brier times 100, who-plays alone, 177.1's measured gain). On the winner line it detects 0.94c and expects 0.72c: too few games this season, so the spread is the primary.
METHODS: M9 (small on the box), M12 (stamp every input, missing is not zero), M10 (off means byte-identical). Work as the leading expert in small, reliable pricing jobs.
Inputs:
- `src/prediction_market_bot/nba_engine/engine_v4_pam.py` (`means`), `src/prediction_market_bot/nba_engine/board_draws_nba.py`, `src/prediction_market_bot/board_draws/box_sources.py` (177.1's NBA half), `scripts/board_draws_produce.py`. Repo read.
- `scripts/run_nba_late_reprice.py` (177.1): about 99 MB on a Mac with the challenger step, over its 90 MB bar. `deploy/cron.nba_late_reprice` (paused, no install task yet).
- The shift signature in the wave's Dependencies; stub it. `12_EXPLORATORY/nba_joined_run/engine_vs_kalshi.py`: the same comparison offline.
- Challenger rows (`src/prediction_market_bot/board_draws/challenger.py`) and the price archive (`exp_output/PRICE_ARCHIVE`) on the box: price, mid, stamps.

Known limits: server memory is 400 MB free or more on 12-24 and was 185 on 12-23; the gate is 280 every hour. `board_draws_produce` peaked at 239 MB on 12-24. GG-2083 (tied draws: read prices from the board draws, which break ties) and GG-2176 (the shared lineup reader drops Muse's current rows: 177.5 worked round it, copy that) touch these files. `means` takes no team, date or store: compute shifts in `box_sources.py` and carry them on the row, as `who_plays` does. The server's engine uses frozen coefficients, the table's does not: step 2's parity check says how far apart they are. Settled results of this season are sealed for fitting and judging in this wave: the scoreboard is BUILT and tested on 2025-26, and its first live read is the window's. No row is added to a frozen test's ledger.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M9, M10, M12; RESULT_W177_1.md (switch order); GG-2172; `04_EXECUTION/WINDOW_RULES.md` on box reads.

1. Expert sheet and SPEC (~20 min): the order pieces are added, what happens when one is missing, the scoreboard's exact line.
2. The residuals (~35 min). `data/reference/nba_residuals_2026_27.csv` for October 20 to today, priced as of each morning with the coefficients the server uses; and the nightly append. Parity check: price 100 games of 2025-26 with the server's engine and print the difference from `eng_margin`; over 1 point on average, stop and tell the window.
3. The join (~45 min). `season_shifts.py`: a list of providers (form, stakes, value), each called with the wave's signature, each with a weight read from one new committed file `season_shift_weights.json` (all zeros until the window fits them), summed into the means `engine_v4_pam.means` returns. One new switch `PM_NBA_SEASON_SHIFTS`, default OFF; it needs `PM_NBA_WHO_PLAYS`. Off: byte-identical (test). On with weights at zero: identical prices, `why` written. A provider that fails adds zero and says so on the row.
4. Lighter late pass (~35 min). Under 90 MB with the challenger step, measured in a Linux container, not on the Mac. Write its new install, readback and uninstall tasks (`nba_late_reprice_install`), registry row paused.
5. The nightly score (~45 min). `engine_vs_kalshi_nightly.py`: for each game that tipped, our price and Kalshi's mid from the same minute, an hour before tip; for the winner, main spread and main total; plain engine, plus who plays, plus each shift. After settlement one line per game and one per night, append-only: Brier, points of error, games missing and why. Built to run on the server under 90 MB, read-only on everything else; cron file and tasks written, paused.
6. Prove it (~20 min). Run both over ten saved nights of 2025-26 and match `engine_vs_kalshi.py` in `12_EXPLORATORY/nba_joined_run/` to 0.001 on those games. Print the line Earl would read for one night. **Then the "so what":** with `l25` and who-plays on, count the lines and player props on those ten nights whose price moves 2c or more, and which tree arm changes because of it. If no arm changes, say so in the first line of the RESULT.
7. Draft the forward test (~10 min): February to April 2027, engine with the pieces against without, paired by game, points of error; games needed at 80% power and the date it reads. DRAFT only.

The bar: off is identical; both jobs under 90 MB on Linux; ten nights match; one readable nightly line.

Output: RESULT_W178_4.md, SPEC, `season_shifts.py`, the late pass, the nightly score, tests, three paused cron lines or fewer with their tasks, the pre-registration draft.

Handoff (/session-end): memory of each job on Linux, the exact order of switches and installs for the window, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W178.5 — HOCKEY: WHO IS PLAYING TONIGHT

```
W178.5 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D4 for the NHL. The hockey engine knows the goalie and nothing about the 18 skaters: our own test left "availability" blank on every row. Copy what worked in basketball: who is out, by value.
EXPERT: the hockey modeller at a sportsbook; would reject treating a fourth-liner and a number-one defenceman alike, and a skater effect bigger than the goalie's.
IF IT WORKS: with a new switch on, the hockey board's winner, puck line and total move when a top skater is out, and Muse's daily injury file has a reader that uses it. If it fails: the hockey board stays on goalie and team ratings, Muse is told which of its hockey jobs can stop, and the result gives the size of effect the data could have shown.
METHODS: M2 (shrinkage, availability), M10 (reproduce the current engine's number first), M12 (known before puck drop). Work as the leading expert in hockey player value.
Inputs:
- `src/prediction_market_bot/nhl_engine/` (`model_pit.py`, `goals.py`, `inputs.py`, `frozen.py`, `board_draws_v1.py`, `player_layer_v1.py`) and `src/prediction_market_bot/c1_signal_ingestion/nhl_event_store.py` with `nhl_point_in_time.py`. Repo read.
- `12_EXPLORATORY/nhl_depth/RESULT.md` (availability blank on every row), `12_EXPLORATORY/nhl_factors_w112/RESULTS.md` (deployment and top share), `src/prediction_market_bot/nhl_engine/temporal_evolution.py`. No skater-value test exists.
- Muse's hockey files, `qualitative_data/archive_vendor/snapshots/live/nhl/` when they arrive (injuries, from 12-26; lines 12-26 to 12-28), and the `nhl:injuries` contract, `src/prediction_market_bot/archive_intake/snapshots.py` lines 70 and 225 (team, player, status, reason, report_at_utc; no reader yet). They are not here today: build the reader on the contract and a hand-made sample.
- Shifts, ice time and goals by skater from the event store, 2021-22 on.

Known limits: no saved injury reports for past seasons, so use skaters who also missed the previous game as the clean set, as 178.3 does. A hockey game is about six goals: the effect is small and the noise is not; the SPEC states the smallest effect 1,300 games a season can show. The goalie file backfilled for 2025-26 must not be used; the 2026-27 file is good. The NHL allows 32 teams and Muse's source listed 30: a missing team is unknown, never healthy.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M10, M12; `12_EXPLORATORY/nhl_depth/RESULT.md`; `12_EXPLORATORY/nba_joined_run/README.md` for the pattern.

1. Expert sheet and SPEC (~25 min): skater value in goals per game, the clean set, the pass rule: log loss of winner and of total against today's engine, seasons judged with weights from the others, 95% interval by date, latest full season shown apart.
2. A yardstick (~40 min): one row per regular-season game, 2022-23 to 2025-26, with what today's engine expected (coefficients from other seasons) and what happened, saved small in git like the NBA one. Print the engine's error by month: does hockey also fall away after the deadline?
3. Skater value (~40 min): ice time and goals above expected with him on, shrunk hard. Print the top 20 and the ten most valuable defencemen; a hockey fan should nod.
4. Fit and judge once (~35 min): value missing. The form version (`l25` from the NBA pilot, copied as it is) gets one reported line, not a fit.
5. Wire (~40 min): `who_plays_nhl.py` reads the contract's injury rows, matches names and teams, and hands `board_draws_v1.py` a goals shift for each side behind the new switch `PM_NHL_WHO_PLAYS`, default OFF; the row carries who was out. `board_draws_v1.py` sees only what `box_sources.NhlBoxSource` passes it, and 178.4 owns that file: write the two-line hook in your handoff and test with the shift passed in by hand. GG-2155 (home and away goals move together the wrong way) is known and not yours.

The bar: the SPEC's pass rule; the reader turns a sample file into a shift with every unmatched name counted.

Output: RESULT_W178_5.md, SPEC, the yardstick, `who_plays_nhl.py` with tests, the month table.

Handoff (/session-end): the pass-rule lines, what Muse's hockey jobs are worth, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W178.6 — FOOTBALL: THE LAST WEEK IS A DIFFERENT GAME

```
W178.6 - DEPTH - MODEL: Sonnet - ~2.5 h
PURPOSE: DEPTH D5(b) for the NFL, with a date on it. The regular season ends January 10. Teams with a locked seed sit their quarterback; eliminated teams start the rookie. Our NFL price is anchored to the spread before that news, and its player props assume the starters play four quarters.
EXPERT: the NFL trader who prices Week 18; would reject a rule that treats every locked team alike, and a motivation story with no snap counts behind it.
IF IT WORKS: for Week 17 (December 31, January 3 and 4) and Week 18 (January 10) the board carries, per team, what it is playing for and the starters' expected share of snaps, and the props of a resting starter stop being priced as a full game; the same module serves every December from now on. If it fails: the board marks those games "do not price" for player props, which is itself a change from today.
METHODS: M2 (few games, shrink), M12 (known before kickoff), M5 (few variants). Work as the leading expert in late-season NFL pricing.
Inputs:
- nflverse through `src/prediction_market_bot/c1_signal_ingestion/nfl_event_store.py`: snap counts, rosters, schedules and results, 2016 on (public GitHub releases).
- `src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv`: sportsbook spread and total, 2022 to 2026. nflverse's schedule carries the lines for earlier seasons.
- `12_EXPLORATORY/tree_refit_nfl/nfl_rows.csv.gz`: Kalshi prices for 2025 games. `src/prediction_market_bot/nfl_engine/player_layer.py` (`SHARE_LAMBDA`), `src/prediction_market_bot/board_draws/box_sources.py` (`nfl_availability`). Repo read.
- Muse's `inactives`, `practice` and `roles` files, `qualitative_data/archive_vendor/snapshots/live/nfl/`.

Known limits: Week 17 is a separate, weaker case than Week 18: report them apart. One last week a season, about 16 games, perhaps 5 with a locked team: ten seasons give about 50 cases. That can show how many snaps a starter loses; it cannot show whether the spread is wrong by a point. Judge snaps, report spreads. The season went to 17 games in 2021: Week 17 was the last week before that. `nfl_availability` belongs to another path: do not edit `box_sources.py` (178.4 owns it this wave; GG-2176 in it is the NBA half's); hand the window the two-line hook.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M5, M12; `12_EXPLORATORY/nfl_props_live/` result; the wave's Seals.

1. Expert sheet and SPEC (~20 min): the states in words (LOCKED, ALIVE, OUT, PLAYING FOR THE BYE), computed from results before kickoff with the real tiebreakers where they matter, and the pass rule: error of a starter's snap share, his usual share against ours, last two weeks of 2016 to 2025, each season judged on the others.
2. States (~45 min) for every team in the last three weeks of each season. Print 2024 and 2025 and check them against what happened. Where a full tiebreak is needed and not built, the state is unknown and says so.
3. Snaps (~35 min). By state and position (quarterback, running back, receiver, tight end): the chance a starter sits, and his share when he plays. Shrink by position. Judge with the pass rule.
4. The line (~20 min). How far the sportsbook spread and total already moved for these games, and what was left. Descriptive; 50 cases.
5. Tonight's use (~40 min). `season_stakes_nfl.py`: (team, date, results so far) in, state, starters' expected snaps and one sentence out. Print the tables for Week 17 and Week 18 as things stand after December 21's games, marked to be rerun each Monday. Write the hook that scales a player's share in the NFL draws, with a test that a full-share player is unchanged.

The bar: the pass rule on snap share; the two weeks' tables read right to a football fan.

Output: RESULT_W178_6.md, SPEC, `season_stakes_nfl.py` with tests, the two tables, the hook for the window.

Handoff (/session-end): which players our props would misprice in Weeks 17 and 18, the hook's exact lines, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

---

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

1. **Main-line engine depth paused for Waves 171-180**, only for work whose sole goal is to beat the mid. Engines keep running, frozen tests keep running, PAM and factor splits continue. DOCTRINE §7.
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

