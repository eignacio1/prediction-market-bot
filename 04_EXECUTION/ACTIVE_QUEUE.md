# Active queue — the only prompt file to read

> **Wave 176 is out (SW-12, 2026-12-23): six blocks below, 176.1-176.6. Wave 175 is landed (#896, #899). No decision is waiting on Earl. Box memory NOT green.**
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

| Part of the project | Now (12-23, after Wave 175) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 77 of 180 cells logging (nine NHL player cells registered); NFL and NHL player props ready, waiting for box rows | 176.1 in-play rows in three sports; 176.2 halves and quarters | 175.1, 175.2 (built, not lit) |
| **DEPTH** engines, factors | no factor flips a game-line leaf (173.1, 173.2, 173.6) | paused against the mid before the game to Wave 180; 176.2 teaches the NBA engine the rest of the game | 175.2 |
| **DEPTH** PAM | no leaf on game lines or scorers | 176.3 five on the floor, in-game; 176.4 who takes the shots | 175.5 |
| **DEPTH** Muse, qualitative | inactives and lineups have a reader; injuries have a contract | 176.4 puts them on props rows | 175.5 |
| **EXECUTION** | NBA and NHL map orders stopped 12-23; the earned NFL leaf and the NBA props stream still order; scorer bid built, OFF | 176.5 answers the bid; 176.6 one permit for every order | 175.4 |
| **PROOF** | game lines at the ask pay in no wide leaf (174.1); no map leaf passes luck (173.7) | no new test block in 175 | 174 |
| **RUNNING** | 150 components off or not writing (box 12-23, before 175); NFL in-play blind since 12-04 | 176.1 gives it a source; props chain first runs 12-24 07:05Z | 175.3 |
| **Risk and sizing** | Kelly 0; no per-game limit in C4 (GG-192); props not in the risk model | 176.6 | 173.5 |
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

## ▶ NOW — WAVE 176 · SW-12 · six blocks, 176.1-176.6 (operator 12-23 13:50 PT: "Give me 6 to send for the next wave.")

> Operator, 12-23 13:53 PT: "Remember -- the entire project scope in mind ... Don't tunnel vision -- let the terminals tunnel vision their work NOT you. GOOD STRATEGIC DESIGN TAKES CARE OF TACTICAL ERRORS ALONG THE WAY."

**What 176 is for: open the in-game half of the project, and make what we built reach a bet.** The vision was always both halves ("How would bets get placed pre-game? How would bets get decided mid-game?", GRANULARITY_INDEX, 10-16). We built the first.
The T4 sub-bands for the second (LINEUP, FLOW, BOUNDARY) have sat BLOCKED since ADR-0029 for want of real-time data, W103.3 built the NBA and NHL in-game math and stopped at n = 0 against the market for want of clock times, and GG-2037 left NFL in-play blind.
**The source exists and it is the venue itself.** Read by the window 12-23 13:55-14:00 PT, public, no key: `/live_data/milestone/{id}` gives score, clock, down, distance, yard line and possession; `/live_data/milestone/{id}/game_stats` gives every play, with a usable wall clock for NBA (all of
2025-26, five dates sampled) and the five on the floor; NFL 2026 clocks looked right on some games and failed on one the auditor opened, so each game is tested before use; NHL plays carry strength and no wall clock. About $22M of the $25M a day on NBA winners trades after tip (W174.5).

How the six fit the decision (DOCTRINE §1a): **prepare** 176.1 the live state, 176.2 a price for the rest of the game, 176.3 what the five on the floor mean; **decide** 176.4 one NBA player-prop path through all seven layers, 176.6 one gate every order passes; **execute** 176.5 the longshot bid.

- **176.1** The live game in three sports: one reader, NFL in-play rows back with possession and down for the first time, and an NBA in-game recorder.
- **176.2** Price the rest of the game: the NBA engine from any score and clock, which also prices halves and quarters.
- **176.3** Who is on the floor: PAM and lineup splits as an in-game leaf. This is the operator's 11-10 example, built.
- **176.4** NBA player props end to end: who is out, who takes the shots, the arm, the settled row.
- **176.5** Pot of gold: longshots with a bid that pulls itself, judged with a measure sharp enough to answer now instead of in March.
- **176.6** One gate for every order: proven, measuring, or no order; and a limit per game.

**Whole-project view, rows moved:** BREADTH (176.1, 176.2), DEPTH engines (176.2), DEPTH PAM (176.3, 176.4), DEPTH Muse (176.4), EXECUTION (176.5), RUNNING (176.1), Risk and sizing (176.6; untouched since 173.5). SW-12 goals: 1 (176.3, 176.5), 2 (176.5), 3 (176.4), 4 (176.5, 176.6).

**Pushback:** Left out on purpose. MLB: idle, three 2027 questions are drafted, sizing them goes in Wave 178-179, before March. Cross-game parlays: the most money ($100M a day), but W171.2 found the price sits where the legs and their correlation put it; it returns
when we have a new angle, not a third pass. NHL depth: the event store has what it needs and 176.1 opens its live clock; NHL has no slate until 12-27. **What we already know about in-game, so nobody oversells this:** after a jump the price wins as often as it says and one side costs about 2c (W172.3), and doctrine asks an in-play arm for a measured speed advantage (ADR-0068). So 176.1 claims rows, not bets; 176.2 prices a break, where speed is not the question; 176.3 asks about something nobody announces. The NHL in-play recorder has
logged beside a price since 12-04: the window reads its count this week and scores it when it reaches 40 games and 300 rows a cell. What I would argue against myself: three of six blocks touch the NBA. That is chosen: it is the sport with the longest season
left (to June), the deepest PAM, and the largest in-game pool; NFL has under three weeks of regular season. The in-game engine pause (DOCTRINE §7) covers main lines before the game; halves and in-game prices are board we have never priced.
**Connector:** 176.3 (PAM and lineups to an in-game leaf), 176.4 (PAM, injury reports and Muse lineups to props rows).
**Directives:** D-01, D-04, D-06 (granularity that reaches a bet), D-07 (one engine, whole board), D-08, D-09, D-11 (pre-game first, then carried inward: this is the inward step), D-28, D-34 to D-37.
**Earl's list:** EL-03, EL-07 (176.1-176.3), EL-04 in part (176.3), EL-06 (176.3, 176.4), EL-10 (176.3, 176.4, 176.6). Not moved: EL-01, EL-02, EL-08, EL-11, EL-13.
**Audit:** read-only audit agent, 12-23 14:02 PT, before sending: shape right, no REJECT, all six FIX, every fix is in. The ones that mattered: 176.5 judged a fill at the last mid, which deletes the gain it is looking for; 176.4 wired the wrong writer and its sample was three times too small for its claim; 176.2 and 176.3 understated how much an in-game price swings (19c to Q3, 17c a window in Q4);
176.6 missed two order paths and one frozen test. One finding answered, not taken: a single shared call budget of 2 seconds (its refusals came while the window was pulling from the same address; Wave 173 ran four pulls at one a second from the Mac).
**Already ours:** used: the in-play NBA and NFL pricers (`inplay_nba.py`, `inplay_nfl.py`), the NBA event store builder, `nba_lineups.py`, `situation_splits.py`, the PAM stores, `usage_redistribution.py`, `props_context.py` (175.5), the injury-report parser, the scorer replay and stream (175.4), the evidence gate (174.1), `slate_exposure.py`
(173.5), the board draws contract. Not used, on purpose: the game-line leaf map, RFQ combos, the MLB engine, API-Sports for NFL in-play (score only; superseded by 176.1 if it works).

**Pillars:** BREADTH (176.1) · DEPTH (176.2, 176.3, 176.4) · EXECUTION (176.5, 176.6). No PLUMBING block.

**Dependencies:** none between blocks. Each pulls its own history. 176.2 and 176.3 read the live feed's finished games directly and do not wait for 176.1's reader.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Expert sheet before any code. Everything ships OFF: no install, no switch on, no order, Kelly 0. The window installs and flips on the operator's approvals. A pre-registration is a DRAFT.

**Seals.** No settled result, final score or box line of a game on or after 2026-11-01 is read by any block. Prices, quotes and feed SHAPE after that date may be read (176.1 needs them). Frozen tests, their order logs and `leaf_map.json` are not edited.

**Kalshi calls.** Four blocks pull at once from one address; four at one a second ran clean in Wave 173. Each: one call every 1.5 seconds; on a 429 wait 10 seconds and double it, up to 120. Caps: 176.2 1,500 · 176.3 1,400 · 176.4 1,800 · 176.5 1,300 · 176.1 light. Start the pull right after the SPEC and build while it runs. A block that gets fewer games scores what it has and prints the effect that number can see. cache raw pages under your own folder in the main project's `exp_output/` (never in git; the disk has about 23 GB free, keep under 2 GB), resumable.
Commit only the small joined table a reader needs to re-run your score.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, `theses.toml`, `DATA_SOURCES.toml`, the NBA seat file `nba.toml`: add your own rows only. `market_type_registry.py`: nobody edits it; new cells are a ready patch file.

| Block | Owns |
|---|---|
| 176.1 | new `src/prediction_market_bot/c1_signal_ingestion/kalshi_live.py`, `scripts/run_nfl_inplay_shadow.py`, new `scripts/run_nba_inplay_shadow.py`, new `12_EXPLORATORY/live_feed/` |
| 176.2 | new `src/prediction_market_bot/nba_engine/rest_of_game.py`, `src/prediction_market_bot/nba_engine/board_draws_nba.py`, `src/prediction_market_bot/quant/inplay_nba.py`, new `12_EXPLORATORY/nba_rest_of_game/` |
| 176.3 | new `src/prediction_market_bot/nba_engine/floor_state.py`, `src/prediction_market_bot/nba_engine/situation_splits.py`, new `12_EXPLORATORY/nba_floor/` |
| 176.4 | `src/prediction_market_bot/decision_trees/props_context.py`, new `src/prediction_market_bot/decision_trees/props_context_data.py`, the context hook in `src/prediction_market_bot/board_draws/challenger.py` and `scripts/run_nba_engine_props_shadow.py`, new `12_EXPLORATORY/nba_props_path/` |
| 176.5 | `src/prediction_market_bot/decision_trees/scorer_rest_orders.py`, `scripts/run_scorer_rest_orders.py`, `12_EXPLORATORY/scorer_rest/` |
| 176.6 | `src/prediction_market_bot/decision_trees/evidence_gate.py`, new `src/prediction_market_bot/decision_trees/order_permit.py`, `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`, one call site each in `arm_orders.py`, `props_arm_orders.py`, `props_shape_orders.py`, `engine_arm_orders.py`, `ride_orders.py`, new `12_EXPLORATORY/order_permit/` |

---

### W176.1 — THE LIVE GAME, THREE SPORTS

```
W176.1 - BREADTH - MODEL: Sonnet - ~3 h
PURPOSE: BREADTH B1H, RUNNING R1. NFL in-play has written nothing since 12-04 (GG-2037) and its four T4NFL-FLOW cells are a registered gap: "no permitted source". Kalshi publishes the state itself. Build one reader for NFL, NBA and NHL, put NFL in-play back on it with possession and down, and give NBA its first in-game recorder.
EXPERT: a real-time sports data engineer at an in-play trading desk; would reject a feed called live because it answers, with no measured delay, no stale test, and no proof that the score it shows is the score the price was reacting to.
IF IT WORKS: the window sets the NFL source to the new feed and NFL in-play cells write rows on the next slate, FLOW cells with a real input for the first time; NBA in-game rows start. Rows only: no in-play arm is claimed until the delay test shows the speed ADR-0068 asks for. If the feed is too slow or drops plays: the bot logs in-play rows as BLIND with the reason and API-Sports stays the fallback for the NFL last quarter.
METHODS: M14 (data contract, one normalised state), M12 (stale and blind are different states), M3 (delay against the quote), M9 (small on the box). Work as the leading expert in in-play feeds.
Inputs:
- Kalshi public API, no key: `/milestones?type=football_game|basketball_game|hockey_match`, `/live_data/milestone/{id}`, `/live_data/batch` (many games in one call), `/live_data/milestone/{id}/game_stats`. Read by the window 12-23. Base URL as in `scorer_rest_orders.py`.
- `scripts/run_nfl_inplay_shadow.py`, `src/prediction_market_bot/c1_signal_ingestion/nfl_live_feed.py` (`PlayState`), `src/prediction_market_bot/quant/inplay_nfl.py`: the recorder, the state it needs and the pricer. Repo read.
- `src/prediction_market_bot/quant/inplay_nba.py`: the NBA in-game price, frozen numbers from W103.3. Repo read. Import it, do not edit it.
- `05_RESEARCH_EXPERIMENTS/EXP048_NFL_INPLAY_ARITH_PREREGISTRATION_2026-11-25.md` and the EXP-NFLINPLAY-002 / 003 files. Repo read, frozen.

Known limits: GG-2037 is this block's target. GG-2080: the old installer appends a second cron line; the prepared replace-the-block patch in `12_EXPLORATORY/nfl_inplay_switch/patches/` is how a source change ships, so extend it, do not write a third. GG-2013: a registry status is not proof of running. `scripts/run_nfl_inplay_shadow.py` says of itself that the API-Sports timer unit is unverified (`PM_NFL_INPLAY_TIMER`): not used on this path. The `/milestones` status field lags; Kalshi's docs say to use live data for status. A 2025 NFL game and every NHL play carry no wall clock. NFL 2026 stamps are mixed (`first_seen`, `provider`): one finished game (IND at WAS, 10-04) is stamped inside 44 minutes. Test each game's clock before use (first to last play 2 to 5 hours, never backwards) and keep `wall_clock_source`. Measure delay only live, from our own fetch time. NFL plays sit inside drives: read the nested `plays`. Batch, event and field names differ by sport and by
provider (`statsperform`, `txodds`): fail closed on an unknown shape. The window drew HTTP 429 at 2.5 calls a second. `nfl_live_feed.py` is ESPN and blocked: do not call it, only reuse its `PlayState` and stale rule. Timeouts are in the plays, not in the live state.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M9, M12, M14; GG-2037 in full; ADR-0068; ADR-0029's T4 sub-band table; the EXP048 addendum W130.1.

1. Expert sheet and SPEC first (~20 min), before any code: the one state record all three sports share (game, period, seconds left, score, possession, situation, five on the floor or strength, provider, provider time, fetch time), what is stale, what is blind.
2. The reader (~45 min). `kalshi_live.py`: find today's games by ticker, read all live games in one batch call, plays only when a sport needs them. Pure parsers with saved real pages as fixtures for each sport and each provider. No User-Agent tricks, one retry, typed failures.
3. Is it right (~35 min). On 30 finished NFL games of September-October 2026 and 30 NBA games of 2025-26, compare the feed's score by period to nflverse / the NBA schedule results, count missing plays, and list every play type we cannot parse. On any game live while you work, take 20 minutes of state and quote together and
   measure the delay: play time, first seen by us, first price move. If no game is live, write the probe and say so.
4. NFL back on (~35 min). `PM_NFL_INPLAY_SOURCE=kalshi` in the recorder: ARITH rows Q1-Q4 with the drive term ON (possession and yard line), the T5 rows, and FLOW rows that carry a real flow input instead of the identity copy: state it in words, log it, claim nothing. The pre-game line comes from Kalshi's own last pre-game mids, not ESPN.
   ESPN and API-Sports paths stay byte-identical. Rows from this source are a new test, never pooled with EXP-NFLINPLAY-001 / 002 / 003: draft its addendum.
5. New NBA recorder (~30 min). `run_nba_inplay_shadow.py`: winner, spread and total rungs in play, one row a minute at most per rung: state, bid, ask, the in-game price, the five on the floor, delay. `PM_NBA_INPLAY` (new, default OFF, classified). Cron line file, registry row BUILT-OFF, memory measured. A ready patch adds the NBA cells under T4-FLOW, T4-LINEUP and
   T4-BOUNDARY as NOT_IMPLEMENTED, not applied.
6. Prove both end to end (~15 min) on a replayed saved game: every live minute is a row or a counted reason. Peak memory under 120 MB each.

The bar: one command replays a finished NFL game and a finished NBA game into in-play rows with state, quote, price and delay, and the feed's period scores match the independent source on at least 58 of 60 games.

Output: RESULT_W176_1.md, SPEC, reader with fixtures and tests, the NFL source, the NBA recorder, DATA_SOURCES entry, the addendum draft, the registry patch.

Handoff (/session-end): match rate, missing plays, delay by sport, peak memory, what the window must set and in what order for the 12-27 slate, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W176.2 — PRICE THE REST OF THE GAME

```
W176.2 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D4 (one engine prices the whole board). Every NBA family with a period in it is unpriced: `coverage()` returns periods=None, so half and quarter lines (NBA about $4.2M a day, NFL about $2.3M, summed from W174.5's ranking) have no price, and in play we price only winner, spread and total from a plain random walk. Teach the NBA engine to play a game from any
score and clock. At tip that prices halves and quarters; at half time it prices everything left.
EXPERT: a quant who prices in-running basketball at a syndicate; would reject one variance for every minute of the game, a half priced as 50% of the total, and any late price that ignores fouling and benches.
IF IT WORKS: the board draws carry periods, so first-half and quarter rungs get rows, and the T4-BOUNDARY band (half time and quarter breaks) has a price of its own. If it does not beat the plain walk: the walk stays the in-game price, halves are logged at the market price as no bet, and the segment table we measured feeds 176.3's leaves.
METHODS: M2 (possession model, minutes as a distribution), M1 (log loss, calibration by segment), M10 (held-out seasons), M7 (half-time as an information break). Work as the leading expert in in-running basketball pricing.
Inputs:
- The NBA event store: play-by-play, possessions, 2015-16 to 2025-26. Build what you need with `src/prediction_market_bot/c1_signal_ingestion/nba_event_store.py` (public GitHub releases, no key); it is not on this Mac today. Take pbp and possessions for 2022-23 on only.
- `12_EXPLORATORY/quant_w103_inplay/RESULT.md` and `src/prediction_market_bot/quant/inplay_nba.py`: the plain walk, fitted 2022-23 to 2024-25, scored on 1,229 games of 2025-26. Repo read.
- `src/prediction_market_bot/nba_engine/engine.py` and `src/prediction_market_bot/nba_engine/board_draws_nba.py`: the pre-game draws and the contract. Repo read.
- Kalshi history, no key: `/historical/markets?event_ticker=` and `/historical/markets/{ticker}/candlesticks` for KXNBA1HSPREAD, KXNBA1HTOTAL, KXNBAGAME, KXNBATOTAL, 2025-26 season (the window saw markets and candles for 2026-02-10), and `game_stats` for wall-clock times. About 8 calls a game, one rung a family, at most 1,500 calls (38 minutes).

Known limits: GG-2083: engine_v2 leaves about half its tied draws tied; `board_draws_nba.py` breaks the rest, so take tips from there and break ties with overtime in your own draws. W103.3 stopped at n = 0 against the market because play times were missing; `game_stats` has them for 2025-26. Its pre-game input was a team rating, not a line: use Kalshi's own last pre-game mids where they exist. Overtime counts in full-game lines and never in halves. First-half books were thin in early 2026 (some rungs traded 0): count
usable rungs before scoring. The event store ends at 2025-26. DOCTRINE §7 pauses engine work whose only goal is to beat the mid before the game on main lines; do not re-tune pre-game means here. 176.1 imports `inplay_nba.py`: existing functions stay byte-identical, add only. About 90% of NBA first-half volume is in-game (W174.5).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M7, M10; the W103.3 result; the board draws contract tests; ADR-0068.

1. Expert sheet and SPEC first (~20 min), before any code: the segments, the held-out season, the two comparisons, the pass rule.
2. Measure how a game really moves (~40 min), on 2022-23 to 2024-25. Scoring rate, spread of the margin and of the total, by segment (each quarter; last 6 minutes close, medium, blowout; last 2 minutes with fouling; after half time), and how much of a first-half surprise carries into the second. Report where the plain walk is wrong and by how much.
3. Build it (~50 min). `rest_of_game.py`: given pre-game means, score, clock and segment table, draw the rest of the game; returns the same `GameDraws` with periods filled. From 0:00 it must reproduce the engine's pre-game winner, spread and total within Monte Carlo error (test). Halves and quarters come out of the same draws, so a first half and a
   full game in one combo are correlated by construction.
4. Judge against the walk (~25 min) on 2025-26, never fitted: log loss and calibration at the end of Q1, half, Q3, 6:00 and 2:00 left, for winner, spread and total. Game-clustered. This is the pass rule for replacing the walk.
5. Judge against the price (~40 min). About 190 games of 2025-26 drawn by seed. Two questions, each with a 90% game-clustered interval: (a) first-half rungs at the last quote before tip, our price against the mid; (b) at half time, does the winner mid move toward our price by the end of Q3. The gap uses the mid at the half-time minute; the move starts from a DIFFERENT quote at least two minutes later, or
   one noisy quote counts twice. That move swings about 19c a game (W103.3's Briers), so 190 games see about 3.4c. Run the plain walk through the same test: only the difference is credit to the new engine. A settled bet a game is reported beside it, never as the verdict.
6. Wire it (~15 min). `board_draws_nba.py` fills periods behind the new switch `PM_NBA_PERIODS` (default OFF, classified); `coverage()` tells the truth either way; draft the pre-registration for the half-time leaf and list the KXNBA1H and quarter series as a ready registry patch.

The bar: from tip the new draws match the old engine; on 2025-26 they beat the plain walk on held-out log loss at two or more checkpoints or the reason is shown by segment; and both price questions have an interval.

Output: RESULT_W176_2.md, SPEC, `rest_of_game.py` with tests, the segment table, periods behind a switch, the draft and the patch.

Handoff (/session-end): the segment table in one paragraph, scores against the walk, both price answers, memory and time for one slate, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W176.3 — WHO IS ON THE FLOOR

```
W176.3 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D5(b) (a factor counts when it is a tested split in the tree). The operator's bar, 11-10: "we can't even tell which PG's shoot better in the mid range with 2 minutes left when their lineup is filled with defensive players against a team ranked #4 in defensive rating but #22 in perimeter shooting + #16 in clutch defensive rating." Build the machine
that answers that kind of question for any five against any five, and use it where it can change a bet: in play, late, when the floor is not the one the price assumes.
EXPERT: an NBA lineup analyst who has worked a bench and a trading desk; would reject raw plus-minus for a five-man unit, a clutch number with no shrinkage, and any split that cannot name the line it moves.
IF IT WORKS: the in-game tree gets a floor leaf (T4-LINEUP): when the five on the floor are worth more or less than the price assumes, the row carries a side and a size of the gap, and it is the first PAM leaf that moves in-game. If it does not: the leaf is logged as no bet, the floor table stays as a feature for 176.2's price, and we know the market already prices the bench.
METHODS: M2 (lineups, shrinkage to player and role), M3 (price move after the change, at a quote we could have had), M4 (one primary leaf), M7 (who is slow: the in-game fan). Work as the leading expert in lineup value.
Inputs:
- The NBA event store, sources lineups, pbp, possessions, shots, 2022-23 to 2025-26, built with `src/prediction_market_bot/c1_signal_ingestion/nba_event_store.py` (public GitHub releases); not on this Mac today. Then `src/prediction_market_bot/c1_signal_ingestion/nba_lineups.py` (`build_stints`, `player_asof_ratings`). Repo read.
- `src/prediction_market_bot/nba_engine/situation_splits.py`: the generic split machine (value, rank against history, stability, matchup cross). Repo read; extend it.
- PAM: `src/prediction_market_bot/decision_trees/nba_pam_inputs.py` (roles and archetypes, point in time). Repo read.
- Kalshi, no key: `/live_data/milestone/{id}/game_stats` for 2025-26 games (`lineupchange` events with names and wall clock; 34 to 64 a game on the window's nine), and minute candles for the game winner and one total rung. 350 games, 4 calls a game, at most 1,400 calls (35 minutes).

Known limits: in the autumn of 2026 the change events disappear and a `rotations` list per period (names and game clock) replaces them: parse both, say which. Names must map to player ids; count misses. Ratings are as of the day before the game. `situation_splits.py` measures pre-game splits; W111.4 found no surviving pre-game leaf from them, and W173.1 found 0 of 1,026
pre-game cells flip a game-line leaf: do not re-run that question. H-EDGE-3: ruled-out news is priced in a minute before the game; this asks about substitutions, which nobody announces. No NBA pre-game line in PAM's archive before 2026: use Kalshi mids.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M3, M4, M7; GRANULARITY_INDEX.md in full; the W111.4 and W173.1 results; ADR-0029 on T4-LINEUP.

1. Expert sheet and SPEC first (~25 min), before any code or pull. Fix: how a five is valued, the one primary leaf, the windows, the pass rule.
2. The floor table (~55 min). For any ten players at a date: expected points per possession each way, from shrunk player ratings plus role fit (creators, shooters, rim protectors, from PAM), and the situation cuts the machine already supports (last 5 minutes within 5, mid-range, perimeter). Every entry has its five parts. Prove it on unseen
   possessions of 2025-26: does it predict points per possession better than the season average of the two teams, by how much, and in which situations.
3. Answer the operator's own question (~15 min), as a worked example from the table: point guards by mid-range shooting in the last 2 minutes with a defensive five, against a top-5 defence that is bottom-10 on the perimeter, with the sample behind each number. If the sample is too thin to rank anyone, say that and show the level at which it stops being thin.
4. The leaf (~50 min). For each change of the floor in 2025-26: the gap between the five now playing and the five the price has been living with (the last 6 minutes), and time and score. Primary: does the winner mid move toward the gap over the next 3 minutes, measured from the first quote a full minute AFTER the change. Fit on half the games by seed, one look on the
   other half, 90% game-clustered. One number per game: the average signed move over non-overlapping windows. A window swings about 6c in Q1, 9c in Q2-Q3 and 17c in Q4, so print what the sample can see before the look (about 2c overall, 3c in Q4). Benches follow the score, so compare with placebo minutes of the same game matched on score and clock.
   A move under one round cost (about 2c) is a feature for 176.2's price, not an arm. Beside it: the total, the last 6 minutes alone, and what a taker would keep after spread and fee.
5. Wire it (~15 min). `floor_state.py`: a pure function, ten names and a date in, gap and situation out, or a named unknown. A seat row in `nba.toml`, logged only, and the draft pre-registration if the leaf passes. Nothing changes an arm.

The bar: any ten names and a date return a value with its rank, its sample and the line it moves; and the leaf has one held-out interval at a price we could have traded.

Output: RESULT_W176_3.md, SPEC, `floor_state.py` with tests, the worked example, the joined change table, the seat row, the draft if earned.

Handoff (/session-end): gain on unseen possessions by situation, the worked example in three lines, the leaf's interval and cost, name misses, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W176.4 — NBA PLAYER PROPS, ONE PATH END TO END

```
W176.4 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D6 (a cell wired through all seven layers), SW-12 goal 3. NBA player props are the deepest thing we own (PAM, usage, minutes, injury reports, Muse lineups) and the box logs them, but no row says who is out or what kind of player it is, so nothing we know can change an arm. Take points, rebounds, assists and threes from input to settled row, with the one
question retail gets wrong most often: when a starter sits, are his teammates' lines right.
EXPERT: a player-prop trader who lives on the injury report; would reject equal shares of a missing star's shots, a role taken from the box score of the night, and a price taken before the news was public.
IF IT WORKS: NBA prop rows carry player type, role and who is out, and both NBA prop writers log it. If the teammate-out leaf earns a side, the window freezes a NEW test for it; EXP-NBAPROPS-002, the stream ordering today, keeps every order it would have had. If the market has it right: that leaf is no bet, the context stays on the row, and the usage rule is re-fitted to the prices it lost to.
METHODS: M2 (usage redistribution by measured share), M1 (calibration by rung), M5 (paired, same row with and without context), M7 (arrival of news), M14 (what reads it). Work as the leading expert in NBA player-prop pricing.
Inputs:
- `src/prediction_market_bot/nba_engine/usage_redistribution.py`, `src/prediction_market_bot/nba_engine/player_availability.py`, `src/prediction_market_bot/nba_engine/player_layer.py`: who takes the shots. Repo read.
- `src/prediction_market_bot/decision_trees/props_context.py` and `12_EXPLORATORY/props_context/HOOK.md` (175.5): six leaves and the hook; its data loader exists only for Mac paths (`12_EXPLORATORY/props_context/data.py`). Repo read.
- `src/prediction_market_bot/c1_signal_ingestion/nba_injury_reports.py` and `12_EXPLORATORY/20261012_nba_points_minutes/`: the league's official injury report PDFs, parser and what is cached. Repo read; new slots from ak-static.cms.nba.com, which answers this Mac.
- The NBA event store (player box, lineups) for 2024-25 and 2025-26, built with `nba_event_store.py`; not on this Mac today. Kalshi history for KXNBAPTS, 2025-26 season, about 6 calls a game, at most 1,800 calls (45 minutes).
- `scripts/run_nba_engine_props_shadow.py`: the writer behind the NBA prop demo orders. Repo read; add the context key only.
- Muse live files: `src/prediction_market_bot/archive_intake/snapshots.py`, families nba lineups and nba injuries. Repo read.

Known limits: 2025-26 lists about 20 points rungs a game with real volume (the window read NYK-IND, 02-10); depth on threes and assists is not known: count first. Injury reports come in slots, so the exact minute of the news is not known: never price a row inside the slot where a status changed. GG-2070: Muse's old NBA lineup source died 12-08; use whatever
family is live and count unknowns. GG-2079: context is logged only. A player who does not play settles at a fair price, not zero. H-PROPS-SHAPE-1 is frozen: its ROUTES rows, order log and PREREG are not touched. H-EDGE-3 tested the game winner's speed, not props; its result file names props as the next test.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M5, M7, M14; RESULT_W175_5.md; `12_EXPLORATORY/edge_location/h3_news/RESULT.md`; `12_EXPLORATORY/nba_props_role/RESULT_C2.md`; the EXP-NBAPROPS-002 pre-registration; W172.5's list of inputs that cannot change a bet.

1. Expert sheet and SPEC first (~20 min), before any code or pull.
2. Measure who takes the shots (~35 min). On 2024-25: when a player with 24% or more of his team's usage sits, how points, rebounds, assists and threes move for each teammate, by PAM type and role, against the per-stat shares already fitted and logging (EXP-047-C2, `RESULT_C2.md`: points 1, rebounds .26, assists .31, threes .27). C2 is the baseline to beat: the new part is PAM type and role. Shrink. Check on 2025-26. This is the table; keep it even if the price test fails.
3. The price test (~55 min). POINTS only. 2025-26 to April, by seed: about 150 games where such a player was ruled out, 150 where nobody was. For five teammates, the rung nearest 50c: bid and ask one hour after the news slot closed, a second quote ten minutes later, the last quote before tip, the settled value. Primary: does the price move toward our table's number from the SECOND quote to the
   last one, out games minus no-news games, one number per game (the gap is taken at the first quote, so one stale quote cannot count twice). Beside it: settled value minus mid (sees only about 6 to 8c), and the same row priced with C2 and with the new table by log loss.
4. Put it on the row (~40 min). New `props_context_data.py` builds the inputs from box paths, bounded memory; wire the hook for NBA, NFL and NHL prop rows in both writers behind the new switch `PM_PROPS_CONTEXT` (default OFF, classified). A context failure never drops a row.
5. The decision (~25 min). For NBA props write the arm rule: the teammate-out leaf takes a side only if step 3 cleared zero after spread and fee; otherwise no bet with candidate arms logged. Trace ONE real contract through the seven layers in the RESULT, each value with the file and function it came from, and name every layer that is missing for the
   other three stats.
6. Prove it (~10 min) on one saved open slate: rows by stat, leaves known and unknown by reason, peak memory under 200 MB.

The bar: one NBA prop contract is traced from injury report to settled row with nothing typed by hand, every NBA prop row can say who is out, and the teammate question has a held-out answer.

Output: RESULT_W176_4.md, SPEC, the share table, the loader and hook with tests, the trace, the pre-registration draft if earned.

Handoff (/session-end): the share table in five lines, the price answer with its interval, the trace, what the window must switch on and its memory, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W176.5 — LONGSHOTS WITH A BID THAT PULLS ITSELF

```
W176.5 - EXECUTION - MODEL: Sonnet - ~2.5 h
PURPOSE: EXECUTION E2, E3, and the pot-of-gold arm. W175.4 left the cheap-scorer bid unanswered: 93 worst-place fills, +/-5c, and an answer in late March. The measure was the problem: a 10c contract settles at 0 or 1, so results swing 30c a bet. Split it in two parts that can each be measured now: what a fill GIVES UP (the price just before the start, minus what we paid; it swings about 3c), and how far that last price sits from the truth on all 2,016 scorers. Then build the bid that leaves
when the news goes against it.
EXPERT: a market maker in thin retail binaries; would reject a bid that rests six hours with no reason to leave, a fill rate quoted without what the unfilled ones did, and a rule tuned on the fills it is judged on.
IF IT WORKS: give-up plus gap is above zero and a pull rule cuts the give-up on new games: the stream ships with the rule and the window asks the operator to approve its install with a real number behind it. If give-up plus the UPPER end of the gap is below zero: resting on longshots is routed to no bet. In between: the stream stays OFF and the give-up number is the result, so the
next question is only the gap.
METHODS: M3 (adverse selection, best and worst queue place, markouts), M6 (longshot pricing), M4 (one primary, one look), M8 (worst night). Work as the leading expert in passive execution on retail books.
Inputs:
- `12_EXPLORATORY/scorer_rest/` (SPEC, `replay.py`, `rows.csv`, 720 bids on 136 games). Repo read. Raw pages: `cache/` in the 175.4 worktree on this Mac (not in git); if gone, about 700 calls, 18 minutes at 1.5 s, inside the cap.
- `12_EXPLORATORY/scorer_props/rows.csv`: 2,016 rows, 677 games, the games not used by 175.4. Repo read.
- `src/prediction_market_bot/decision_trees/scorer_rest_orders.py`: the stream, OFF. Repo read.
- Kalshi public quotes and prints, no key, finished games before 2026-11-01 only, at most 1,300 calls (33 minutes).

Known limits: the lead IS the gap: scorers settle above the mid (+3.3c at 10-20c, +1.5c at 3-10c, W174.2). Judging a fill at the last mid alone deletes that gain and leaves only the damage, so the give-up is never the verdict by itself. The gap comes from the lead's own games, so it is not confirmed by re-reading them; new games are. 175.4 already read the 1, 5 and 30 minute markouts
(-0.3 to -0.5c); nobody has read the price at the start.
Queue place is bounded, not known (GG-2073 for demo books). A kill-switch halt today stops new bids but does not cancel resting ones, and orders have no expiry at the venue: fix both here.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4, M6, M8; RESULT_W175_4.md; RESULT_W174_2.md; the ADR-0072 addendum draft; RESULT_W172_2.md.

1. Expert sheet and SPEC first (~20 min), before any new pull. Primary: give-up on filled bids, worst place = last mid before the start minus our price, minus the maker fee; 90% game-clustered. Beside it, the gap (settled minus that mid) by price tier, with its own interval. The verdict uses both, as written above. Write the pass rule and the three pull rules you will try, no more.
2. The gap (~15 min). Settled value minus the last pre-start mid on longshots, by price tier and sport, old games and new apart.
3. The answer on what we have (~20 min). Score the 720 bids with it. Say what it can now detect.
4. The pull (~45 min). New games by seed: scorers not used before, and NBA points and threes rungs with a mid of 3c to 20c from 2025-26. State how many bids each gives before scoring.
5. When do we get picked off (~30 min). Time from posting to the bad fill, what moved first (the same player's other rungs, a teammate's, the team total). Three pull rules at most, chosen on the old 136 games, judged once on the new ones: for example cancel when a sister rung moves 2c, cancel two hours out, step down with the mid.
6. The stream (~30 min). Put the winning rule in, or none. Both fixes: a halt cancels within one run and an expiry goes with the order if the adapter's API supports it (check, do not assume; never touch another stream's path). Re-draft H-SCORER-REST-1 on the new measure with its date. Window still OFF.

The bar: the give-up has an interval narrower than +/-1.5c, the gap has its own (about +/-2c is what the rows allow), the install answer follows from the two by the written rule, and the stream cancels itself on a halt.

Output: RESULT_W176_5.md, updated SPEC and pre-registration draft, stream changes with tests, the new bid table.

Handoff (/session-end): the answer in one line, fills and unfilled side by side, which pull rule and what it saved, the worst night at $1, the install recommendation, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W176.6 — ONE GATE FOR EVERY ORDER

```
W176.6 - EXECUTION - MODEL: Sonnet - ~2.5 h
PURPOSE: EXECUTION E2 and the risk layer (C4). The serving map arms 113 leaves and a fair market would arm 124 (W173.7); about 462 bets a night act like 81 (W173.5); C4 has no limit between one ticket and the whole book (GG-192). The gate that knows better is built and wired to nothing. Give every order one permit it must hold: PROVEN, MEASURING, or none.
EXPERT: the head of risk at a systematic trading firm; would reject an order nobody can explain, a limit per ticket when ten tickets are one game, and a gate with a side door.
IF IT WORKS: with one switch every demo order carries the reason it exists, unproven leaves stop ordering unless they belong to a named test with a budget, and one game cannot carry ten copies of the same bet. Say this plainly: none of the map's 113 leaves passes today (W173.7) and frozen tests keep their orders, so on day one the permit mostly labels; the per-game cap is what changes a night, with a named exemption for frozen tests. The real-money page (goal 4) then has a risk layer to point to. If a stream cannot be put behind it: that stream is listed as ungated and cannot be part of any
real-money case.
METHODS: M8 (correlated bets, worst 1%), M4 (false discovery), M11 (limits as governance), M12 (fail closed). Work as the leading expert in pre-trade risk.
Inputs:
- `src/prediction_market_bot/decision_trees/evidence_gate.py` and `tests/test_evidence_gate_w174.py`: the statistical bar. Repo read.
- `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`, `src/prediction_market_bot/c4_risk_engine/exposure_gate.py`, `src/prediction_market_bot/decision_trees/row_sizing.py`: what a night is worth, the kill switch, sizing. Repo read.
- The demo order paths: `arm_orders.py`, `props_arm_orders.py`, `props_shape_orders.py`, `engine_arm_orders.py`, `ride_orders.py`, `scorer_rest_orders.py`, all in `src/prediction_market_bot/decision_trees/` (`earned_leaf_taker.py` only plans; `arm_orders.py` submits for it), and `src/prediction_market_bot/c5_execution/shadow_flat_stake.py`. Repo read.
- `12_EXPLORATORY/joint_structure/`, `12_EXPLORATORY/nfl_joint_structure/`: measured links between players and teams. Repo read. No pull from any site.

Known limits: GG-2008: the RIDE board's demo caps are copies of real-money constants with no derivation; give them one or mark the stream capped by the permit's budget. `ride_cells.toml` says its MLB fees overstate the cost: MLB is idle, not used. Props are not modelled in `slate_exposure.py`, so tonight's risk is understated. Frozen tests must keep every order they would have had: H-PROPS-SHAPE-1, EXP-NBAPROPS-002 (the NBA props stream ordering now), LEAF-MAP-FWD, H-POOLED-1, the earned NFL leaf and the three H-DESK confirms each get a MEASURING permit that names them, and a test proves their orders are unchanged. 176.5 owns
`scorer_rest_orders.py` this wave: do not edit it, give it a permit entry and the one-line call as a note. `_HARD_LIMITS` in `risk.py` is not edited: a new limit is an ADR draft. ADR-0072 governs demo stakes.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M8, M11, M12; RESULT_W173_7.md; RESULT_W173_5.md; RESULT_W174_1.md, the gate section; GG-192 and ADR-0054 section 5.1; ADR-0048.

1. Expert sheet and SPEC first (~20 min), before any code: the three permits, who grants each, what expires them, what happens on bad input (no order).
2. Map every way an order leaves (~20 min). Every call to `submit_order` in `src/` and `scripts/`, its caps, its test, its kill switch. The table goes in the RESULT; an order path with no owner gets a gap number.
3. The permit (~45 min). `order_permit.py`, pure: leaf evidence, the registered tests with their budgets (a small toml), tonight's open bets by game in; PROVEN / MEASURING(test id) / NONE and a reason out. PROVEN needs the evidence gate. A test's permit ends at its date or its sample, whichever is first.
4. One game is one bet (~35 min). Add player props to `slate_exposure.py` with measured links (same player across stats, teammate, player with team total; NFL passer with receiver); an unmeasured pair is fully linked in whichever direction makes the loss worse. Cap by game in worst-1% dollars, not ticket count. Draft the ADR for the per-game limit in C4 with its derivation.
5. Wire it (~30 min) behind the new switch `PM_ORDER_PERMIT` (off / log / on, default OFF, classified): one call before submit in each path you own. `log` writes the permit beside the order and changes nothing. Off is byte-identical (test).
6. Replay it (~20 min). The live order logs are on the box, not in git: ship the replay as a read-only box task the window runs (orders by permit and stream, the night's worst 1% before and after, counts and links only, no outcome), and prove it here on a fixture built from each stream's real row format.

The bar: every order path is in the table, each has a permit call or a reason it has none, frozen tests keep all their orders, and one box task shows last week's orders by permit.

Output: RESULT_W176_6.md, SPEC, `order_permit.py` with tests, the tests budget file, props in the exposure model, the ADR draft, the order-path table.

Handoff (/session-end): the order-path table in short, ungated paths, the box task to run, what the window should switch to `log` first, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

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

**Housekeeping:** Muse's GitHub token expires about 2027-02-28.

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

