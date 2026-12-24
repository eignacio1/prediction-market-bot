# Active queue — the only prompt file to read

> **Wave 177 is out (SW-12, 2026-12-24): six blocks below, 177.1-177.6. Wave 176 is landed (#908). Waiting on Earl: one install by name, `nfl_inplay_switch_install` (NFL in-play on Kalshi's feed, EXP-NFLINPLAY-004, records only; before Sunday 12-27 09:00 PT). Box memory NOT green.**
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

## ▶ NOW — WAVE 177 · SW-12 · six blocks, 177.1-177.6 (operator 12-24 06:27 PT: "set up 177, 6 to go again")

> Operator, 12-23 17:26 PT: "once we HIT OPTIMUM, my north star, running clean green and on auto --- and we STILL lose EVERYWHERE ... then we can have a realistic convo about where to position this project. But until then -- what you (and every other window) is doing is essentially like asking a toddler to manage a long/short portfolio sleeve."

**What 177 is for: finish one sport. The NBA bot knows who is playing, and does something about it.** Nobody is asked this wave whether the bot makes money. Each block connects a layer that is missing from the path between a fact and a bet: price, reason, arm, size, exit, live game, matchup.

**What the window found while preparing it (code read 12-24, main f6900f30 plus Wave 176).**
- Our own study (W97.1, `12_EXPLORATORY/nba_engine_v3/w97/study_v3_lead60.json`) held out 1,130 games of 2025-26: adding who is missing and who is playing improved spread Brier by 0.0094 [0.0057, 0.0131] and team totals by 0.0034 [0.0020, 0.0047]; winners unchanged, game totals 0.0003 worse. About half comes from who is missing, half from how good the rotation is. The baseline was the plain engine, not today's. It is the best-tested factor we have for this sport.
- The new board engine carries both factors, with coefficients refitted since on all three seasons, and never feeds them: `engine_v4_pam.means` passes only the seven `V4.NAMES` factors. With `PM_NBA_AVAILABILITY` on, an absent star moves player props and nothing else: the winner, spread and total stay as they were.
- The older live engine feeds them, from rosters frozen in the spring (GG-2172: 103 of 163 current starters known). The board engines run at 07:05Z and 14:30Z, hours before the injury news.
- No arm reads reasons together, no order path can leave a bet, every stake is flat even on paper, and the in-game price knows the score and the clock but not the five players.

- **177.1** The engine knows who is playing tonight, for every line on the board, and re-prices when the news lands.
- **177.2** The tree acts on reasons together: one score, one arm, one place to read why.
- **177.3** A way out of every bet.
- **177.4** Size the bet to the reason, on paper.
- **177.5** The live game price knows who is on the floor.
- **177.6** Compound splits that move a player's line.

**Whole-project view, rows moved:** DEPTH engines (177.1, 177.5), DEPTH factors and PAM (177.2, 177.6), DEPTH Muse and qualitative (177.1: injury report and lineups), EXECUTION (177.3), Risk and sizing (177.4), BREADTH in-game (177.5), RUNNING (177.1 and 177.5 hand over installs). SW-12 goal 3 (one NBA path end to end) is the wave; goal 4 in part (177.3).

**Pushback:** All six blocks are one sport, on purpose. Last wave three of six were, and the pieces still did not join. The NBA runs to June, has the deepest player data, and is the furthest along: 8 of its 34 cells have six layers in place. The pattern is what gets copied to NHL and NFL next. Against myself: (1) 177.1 improves an engine before the game, and DOCTRINE §7 pauses engine work whose only goal is to beat the mid on
main lines. This is not that: it feeds a factor already proven into the engine that is a tree input, and no block asks it to beat the mid. (2) W175.5, W176.3 and W176.4 each closed a player hypothesis alone; none of them closed the combination, and 177.2 says in its Power line what the history can and cannot see. (3) Left out: MLB (sizing in 178-179), the Syndicate32 teardown (EL-08, still untouched; it belongs before the next sport is
wired), NHL injuries and lines from Muse (12-26 on; the window adds the reader), NFL in-play on the new feed (built in 176.1; the window's step).
**Connector:** 177.1 (injury report, lineups, minutes into every line), 177.2 (PAM, rest, matchup, absence, price move into one arm), 177.6 (shot zones and PAM types into player lines).
**Directives:** D-01, D-04, D-06, D-07 (one engine, whole board), D-08, D-09, D-11, D-28, D-34 to D-37.
**Earl's list:** EL-02 (177.3), EL-13 and EL-12 (177.4), EL-11 (177.1, 177.2), EL-04 (177.6), EL-06 (177.2, 177.6), EL-10 (177.1, 177.2), EL-01 (177.2: conviction ranked on reasons), EL-07 (177.5). Not moved: EL-05 (his timing), EL-08, EL-09.
**Audit:** read-only audit agent, 12-24 06:45 PT, before sending: shape right, no REJECT, five of six FIX, every fix is in. The ones that mattered: 177.1 would have judged the engine with coefficients fitted on the very season it was judged on, said the January to April injury reports were missing when they are in git, and re-priced into a file nothing reads; 177.2 let a price made an hour before tip into rows a day before it; 177.3 had no comparison with simply betting less, needed three calls a game and not two, and could not close a position exactly; 177.5 would have counted team strength twice. Its largest point: six pieces again and nobody to join them. The window now owns that step, below.
**Already ours:** used: the frozen v3 coefficients and `live_v3.game_factors`, `availability.py` (168.4), the share table (176.4), the injury parser and its 15-minute capture, the 1,305 priced NBA games of W173.1, the router's split layers, `conviction.py`, the order permit and exposure model (176.6, 173.5), `kelly_shaped_stake`, `profit_bands.py`, `rest_of_game.py` (176.2), `floor_state.py` (176.3), the NBA in-game recorder (176.1), `situation_splits.py`. Not used,
on purpose: `leaf_map.json` edits, PAM team-mix means (EXP-NBAPAMENG-001, no gain on winners), RFQ combos, the scorer bid.

**Pillars:** DEPTH (177.1, 177.2, 177.6) · EXECUTION (177.3, 177.4) · BREADTH (177.5). No PLUMBING block.

**Dependencies:** none that make a block wait. Each builds and tests on saved data. Where blocks meet, the interface is fixed here, and a missing field means unknown:
- row field `who_out`: list of {team, player, minutes_lost, status, report_at} (177.1 writes; 177.2, 177.3 read).
- row field `reasons`: list of {name, side (yes / no / none), strength 0 to 1, words} and `reason_score` (177.2 writes; 177.3, 177.4 read).
- `team_means(team, game_date, parsed, as_of_utc)` in the C2 forecaster keeps its signature and return shape all wave (177.6 edits inside it; 177.1 calls it).
- `conviction.py`: 177.2 edits it, adding only; 177.4 imports `Trust`.

**The joined run (the window's, at the landing, before Earl hears "done").** One saved NBA slate through every layer with all six new switches on: price with who is out, reasons, arm, paper size, the order it would send, the exit decision, the settled result. One table, one game per row. A block whose piece does not show up in that table is not finished.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Expert sheet before any code. Everything ships OFF: no install, no switch on, no order, Kelly 0. The window installs and flips on the operator's approvals. A pre-registration is a DRAFT.

**Seals.** No settled result, final score or box line of a game on or after 2026-11-01 is used to fit, choose or judge anything. A 2026-27 box score may be read as an INPUT (minutes and shots of games already played), exactly as the live engine reads it. Frozen tests, their order logs and `leaf_map.json` are not edited.

**The NBA event store** (177.1, 177.5, 177.6): 176.2 and 176.3 built it on this Mac. Look in the main project's `exp_output/` and in the 176 worktrees first and copy it; if it is gone, build it with `src/prediction_market_bot/c1_signal_ingestion/nba_event_store.py` (public GitHub releases), seasons 2022-23 on only.

**Kalshi calls.** Only 177.3 pulls history: 1 call every 1.5 seconds, on a 429 wait 10 seconds and double it up to 120, cap 1,200 calls (30 minutes). Raw pages go under your own folder in the main project's `exp_output/`, never in git.

**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, the NBA seat file `nba.toml`: add your own rows only, and leave the "Last reviewed" line of HYPOTHESIS_DOCTRINE.md alone (it stopped two landings; the window updates it). `market_type_registry.py`: nobody edits it.

| Block | Owns |
|---|---|
| 177.1 | new `src/prediction_market_bot/nba_engine/who_plays.py`, `src/prediction_market_bot/nba_engine/engine_v4_pam.py`, the NBA half of `src/prediction_market_bot/board_draws/box_sources.py`, new `scripts/run_nba_late_reprice.py`, new `12_EXPLORATORY/nba_who_plays/` |
| 177.2 | new `src/prediction_market_bot/decision_trees/reasons.py`, `src/prediction_market_bot/decision_trees/router.py`, `src/prediction_market_bot/research_desk/conviction.py`, `scripts/conviction_board.py`, `src/prediction_market_bot/board_draws/challenger.py`, new `12_EXPLORATORY/reason_score/` |
| 177.3 | new `src/prediction_market_bot/decision_trees/exit_rules.py`, `src/prediction_market_bot/c5_execution/kalshi_client.py` (one new method), new `scripts/run_exit_manager.py`, new `12_EXPLORATORY/exit_rules/` |
| 177.4 | new `src/prediction_market_bot/c4_risk_engine/paper_stake.py`, `src/prediction_market_bot/decision_trees/row_sizing.py`, `src/prediction_market_bot/c4_risk_engine/arm_sizing.py`, new `12_EXPLORATORY/paper_stake/` |
| 177.5 | `src/prediction_market_bot/nba_engine/rest_of_game.py`, `src/prediction_market_bot/nba_engine/floor_state.py`, `scripts/run_nba_inplay_shadow.py`, new `scripts/nba_inplay_install.py`, new `12_EXPLORATORY/nba_live_price/` |
| 177.6 | new `src/prediction_market_bot/nba_engine/shot_matchup.py`, `src/prediction_market_bot/nba_engine/situation_splits.py`, `src/prediction_market_bot/pregame_shadow/nba_engine_props_c2_forecaster.py`, new `12_EXPLORATORY/nba_shot_matchup/` |

---

### W177.1 — THE ENGINE KNOWS WHO IS PLAYING TONIGHT

```
W177.1 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D4 and D5(b), GG-2172. A star is ruled out and our winner, spread and total do not move. The coefficients that move them are already in the engine and were proven on 1,130 unseen games; nothing feeds them. Feed them with this season's rotation and tonight's report, for the whole board from one set of draws, and re-price when the news lands.
EXPERT: the head of NBA modelling at a sportsbook who owns the injury desk; would reject a lineup adjustment that moves props and not the spread, a rotation older than two weeks, and an "out" stamped after the quote it is compared with.
IF IT WORKS: with the new switch `PM_NBA_WHO_PLAYS` on, one absence moves the winner, spread, total, team totals and every teammate's props together, and a late pass re-prices a game within one capture of the news; the board's rows carry who was out. If the port does not reproduce the study's gain: the switch stays off, the board logs the absence as a reason only (177.2 can still read it), and the result names which input broke it (rotation, rates or rating).
METHODS: M2 (availability, minutes as a distribution, shrinkage), M10 (reproduce a known result before extending it), M9 (small on the box), M12 (stale is not zero). Work as the leading expert in NBA availability pricing.
Inputs:
- `src/prediction_market_bot/nba_engine/engine_v4_pam.py` (`means`), `src/prediction_market_bot/nba_engine/engine_v4.py` (`build_model` keeps v3's `d_exp_missing`, `s_exp_missing`, `d_lineup_net`, `s_lineup_net` shifts and centres), `src/prediction_market_bot/nba_engine/live_v3.py` (`team_factors`, `game_factors`, `select_snapshot`). Repo read.
- `src/prediction_market_bot/board_draws/box_sources.py` (`nba`, `_availability`), `src/prediction_market_bot/nba_engine/board_draws_nba.py`, `src/prediction_market_bot/nba_engine/availability.py`. Repo read.
- `12_EXPLORATORY/nba_engine_v3/w97/study_v3_lead60_rows.csv.gz`: the study's saved prices (`v2_core`, `v3_avail`, `v3_lineup`, `v3_all`) and results, 2,271 games. `12_EXPLORATORY/nba_engine_v3/build_frozen_v3.py` with `--lead-min 60` rebuilds its factor file (not in git). `12_EXPLORATORY/nba_engine_v3/w97/study_v3_lead60.json`, `shapes["2026"]["v3_all"]`: the coefficients fitted BEFORE 2025-26 (`d_exp_missing` -20.8, `d_lineup_net` 3.79). Repo read.
- Player minutes by game: the NBA event store for 2022-23 to 2025-26; on the box, the props box-score file (`data/raw/nba_props/`) for this season. Injury reports for all of 2025-26 are in git: `12_EXPLORATORY/20261013_nba_games_availability/inj2026/` (114 day files, 2025-12-22 to 2026-04-14) and its older sibling folder; the study read both. Parser: `src/prediction_market_bot/c1_signal_ingestion/nba_injury_reports.py`.
- `12_EXPLORATORY/nba_props_path/SHARE_TABLE.json` (176.4): who takes a missing star's points, by role.

Known limits: GG-2172 is this block's target; EXP-044c stays frozen, so `live_v3.py` and its artifact are imported and never edited. **The coefficients the live engine loads were fitted on 2024 to 2026: judging 2025-26 with them is in-sample.** Judge with the fold's, above, and refit the seven matchup shifts on earlier seasons with `engine_v4_pam.v4_params`. GG-2174 says the January to April reports are missing; they are the `inj2026/` files, so close that half of it. `lineup_net` sums the whole rotation whatever the status, so an absence moves the margin by minutes only: a star and a role player with equal minutes count the same. Print that beside the table in step 4 and do not hide it.
`team_means` already removes players listed out and shares their stats: start from the no-out means or 176.4's shares count them twice. `box_sources.py` serves three sports: touch the NBA half only; with the switch off its output is byte-identical (test). `rel_net` in the frozen
artifact is a player's on-court rating from last season: this season's event store does not exist, so use the last rating we have, shrink a player who changed teams, give a rookie the league value, and report the share of minutes covered. `d_exp_missing` uses minutes weights only and does not need ratings. The producer peaks at 218 MB and the box has 185 to 330 MB free in the 00Z-04Z hours: the late pass must not rebuild draws.
GG-2070: the old lineup source is gone; Muse's current files come from RotoWire. `availability.py` leaves an unnamed player unchanged. Do not switch on the PAM means. GG-2083: `simulate` leaves ties; the board draws break them, take prices from there.
`engine_v4.py` says its seven matchup shifts were fitted assuming they do not overlap with v3's player shifts, and that this is unverified: check it in step 2, because feeding both could count a missing defender twice.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M9, M10, M12; GG-2172, GG-2174; `results_W97_1.md`; `12_EXPLORATORY/availability_pit/RESULT_W168_4.md`; `RESULT_W176_4.md`.

1. Expert sheet and SPEC first (~20 min), before any code: the two factors in words, the rotation rule (last 10 games of THIS season, shrunk to last season before game 10), the status-to-plays rates, the pass rule.
2. Reproduce (~35 min). Rebuild the factors for 2025-26 as of 60 minutes before tip, feed `means` with the fold's coefficients, and score spread and team-total Brier against two baselines: the study's plain engine (does the known gain come back?) and today's v4 engine without them (does it still help once the matchup shifts are in?). Nothing fitted on 2025-26 touches the score. If the known gain does not come back, find out why before going on.
3. Build (~50 min). `who_plays.py`: (team, date, as-of) in, expected minutes per player, the two team factors and a coverage number out, with every input stamped. `engine_v4_pam.means` takes the factors when present; the player layer uses the same absences, with 176.4's role shares. One absence, one set of draws, every line. New switch `PM_NBA_WHO_PLAYS`, default OFF, classified.
4. Show it (~20 min). Take five real 2025-26 games where a star was ruled out on the day. Print before and after: winner, spread, total, team total, and the three teammates who gain most, beside Kalshi's price where the repo has one. This table is what Earl reads.
5. Late news (~40 min). New `scripts/run_nba_late_reprice.py`: the producer saves a small inputs file beside each game's draws (means, both rosters, factor shifts); the late pass reads it and the newest report, and when a rotation player's status changed it re-simulates that one game with the same seed, writes the new stamped draws AND the game's challenger rows (today they are written only in the 07:05Z and 14:30Z runs, so without this nothing would read the new price), and logs what moved.
   Do not shift stored draws: they are whole numbers and hold no minutes. Keep pandas out (`engine_v4.py` and `board_draws_nba.py` import it). Test: the late price equals a full rebuild. Peak memory under 90 MB. If time runs short this step is handed over, not rushed.
   Cron line file for every 15 minutes 17Z-03Z, registry row paused, not installed.
6. Ledger (~10 min). The row carries `who_out` (names, minutes lost, report time) so 177.2, the conviction board and Earl can read the reason.

The bar: held out on 2025-26 with coefficients that never saw it, the port recovers at least half of the study's spread and team-total gain; the number against today's v4 is printed beside it; one absence moves every line of the game in one draw.

Output: RESULT_W177_1.md, SPEC, `who_plays.py` with tests, the five-game table, the late pass, the paused cron line and its box key.

Handoff (/session-end): gain recovered against the study, minutes covered, memory of both passes, the exact order of switches for the window, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W177.2 — THE TREE ACTS ON REASONS

```
W177.2 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D5(b) and D6 layers 3 and 4. We tested PAM, rest, absence and matchup one leaf at a time; by our own arithmetic some of those leaves needed 8 to 24 seasons to judge. Earl's point: conviction is reasons that agree. Build one score from all the reasons on a row and let it choose the arm, so there is one question the season can answer instead of a hundred.
EXPERT: a systematic portfolio manager who combines weak signals for a living; would reject adding up reasons by hand, a combination judged on the games that weighted it, and a strong-looking score that is one reason wearing eight names.
IF IT WORKS: the new switch `PM_REASON_SCORE` makes the score a layer of the router: agreeing reasons pick the side and the arm, disagreeing reasons mean no bet, the row says why in words, and the conviction board ranks on it. It is ready to place the first demo orders this bot makes because of who is playing, once the window freezes the draft and turns its stream on. If the score separates nothing on held-out games: the reasons stay on every row, the arm is NO_BET with the reasons written, no split is added to the live map, and
the weights tell us which reasons to stop paying for.
METHODS: M1 (logistic with the market price as offset, shrinkage), M4 (one primary, placebo), M5 (replay every arm on the same rows), M7. Work as the leading expert in combining weak signals.
Inputs:
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`: 24,108 rows, 1,305 games of 2025-26, winner / spread / total / team total at T1, T2, T3 and H2, bid, ask, last move, result, and seven factors (lineup_out, rest, venue, pace, three, rotation, pam). `12_EXPLORATORY/tree_refit_nba/lib.py`: its costs and bootstrap.
- `12_EXPLORATORY/nba_engine_v3/w97/study_v3_lead60_rows.csv.gz`: the engine's winner price for the same season, for the engine-gap reason. It was made 60 minutes before tip: allowed on T3 rows only, unknown on T1, T2 and H2, and unknown in the playoffs (it covers 1,130 of 1,305 games).
- `12_EXPLORATORY/20261013_nba_games_availability/inj2026/` and its older sibling: the official injury reports by day for 2025-26, in git; `run_w93_1.py` there loads them.
- `src/prediction_market_bot/decision_trees/router.py` (`_route_leaf` and its split layers), `src/prediction_market_bot/board_draws/challenger.py` (`situation_from_row`, `build_row`), `src/prediction_market_bot/research_desk/conviction.py`. Repo read.

Power: about 1,000 out-of-sample games; score top third against bottom third, one number a game with sd about 31c, detects 6.0c; expected 3.0c.
UNDERPOWERED ON PURPOSE: 1,305 games is every priced NBA game we own. The history can kill a score or size it; it cannot arm one. The forward test does that, and one question is what makes a forward test finish.

Known limits: the March to June half was looked at once by W173.1 (one arm on every row, and a tree that placed no bet); say so in the result. `lineup_out` there means "missed the last game"; tonight's reason is the injury report, a different fact. Build the report version for history, as of each row's own time, and weigh that one. `pam` is a type pairing, unknown on about 2,000 rows; W173.1 armed no leaf from any of these factors one at a time. GG-2079: a NO_BET leaf can be re-armed by a kept split, so the new layer sits after the splits and its NO_BET wins. The router serves frozen tests: with
the switch off every route is byte-identical (test on 2,000 saved rows). `conviction.py` was built 12-23 on engine gap only and that rank carried no information (`12_EXPLORATORY/conviction_board/README.md`). Rungs of one game are one bet, not five. `challenger.py`'s settled fields are absent until settlement and never inferred: a reason may not read them.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M4, M5, M7; `RESULT_W173_1.md`, `RESULT_W173_7.md`; `RESULT_W175_5.md`; DOCTRINE §1.

1. Expert sheet and SPEC first (~25 min), before any outcome is joined: the reasons (each one a function of the row, with a side, a strength and "unknown"), the one model, the folds, the pass rule, the placebo.
2. `reasons.py` (~40 min). Reasons today: a key player out on either side, rest and travel, pace and three-point matchup, player-type matchup, engine gap, line move, book width. One list, one interface: a new reason is a function, not a new test. Each returns words Earl can read ("Orlando's second-best scorer is out").
3. Weigh them (~40 min). Logistic on the result with logit(mid) as offset, ridge, monthly expanding folds, game-clustered, side-symmetric. Primary: result minus price, top third against bottom third of the score, on out-of-fold games. Placebo: shuffle the reasons between games 200 times. Then the money number: bet the top third at the ask after fee.
   Report each reason's weight with its range, and what the score is worth without its strongest reason.
4. The layer (~40 min). In `router.py`, after the split layers and behind `PM_REASON_SCORE` (new, default OFF, classified): agree, act, or no bet. The Route record names the reasons for and against. The same record on every board challenger row.
5. Conviction (~15 min). `conviction.py` can rank on the score beside the gap; `scripts/conviction_board.py --history` prints both, and the card for one night reads like a list a person would use: the pick, the price, the payout on $100, the reasons for, the reasons against.
6. Forward (~20 min). Draft pre-registration: one population, one look, games needed, stop rule, flat $1 demo orders under their own source tag and their own named test in the order permit, never mixed with H-ENGINE-ORDERS-1 (that stream is paused and its own draft is not frozen); a replay of one saved slate showing which orders it would have sent and why. Nothing is ordered.

The bar: one command turns a saved slate into rows with a score, an arm and reasons in words; the held-out separation has an interval and a placebo beside it; the forward test is one question with a date.

Output: RESULT_W177_2.md, SPEC, `reasons.py` and the router layer with tests, conviction on reasons, one night's card, the draft.

Handoff (/session-end): the weights, the separation with its interval and placebo, games the forward test needs, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W177.3 — A WAY OUT OF EVERY BET

```
W177.3 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION, the T4-EXIT band, EL-02. Earl, 06-09: "Each bucket not only has a filter into — but should have a filter out of." Six months on, no order path can leave a bet: a resting order is pulled by a timer, a filled one is held to the end whatever happens. Build the way out once, for every stream.
EXPERT: a trader who runs risk on an event-contract book; would reject an exit rule that pays the spread twice to feel safe, a stop judged on average profit alone, and any exit tested at a mid nobody could have hit.
IF IT WORKS: every open demo bet is checked each pass and gets a recorded decision (hold, trim or out) with a reason, resting orders are pulled when the reason for them dies, and the rule that cuts the worst nights most cheaply is the default for its kind of bet. If no rule beats holding, or betting less does the same job for free: HOLD is the recorded exit for that kind of bet, with what leaving would have cost, and only the "reason is dead" pull on resting orders ships.
METHODS: M3 (exit at a price we could have hit, both spreads and fees), M8 (drawdown, worst nights), M5 (replay every rule on the same path), M10. Work as the leading expert in exiting event contracts.
Inputs:
- `src/prediction_market_bot/c5_execution/kalshi_client.py`: `submit_order` buys YES or NO, `cancel_order` cancels, there is no sell and no position reader. This block owns the file: add `close_position` and change nothing else. `src/prediction_market_bot/execution_bands.py`: T4-EXIT and its noise buffers (ADR-0018, ADR-0019). `src/prediction_market_bot/t4_execution_engine.py`: the old exit logic. Repo read.
- `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`: a night's worst 1 in 100. `src/prediction_market_bot/quant/money.py`: fees.
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`: the games and pre-game quotes. Kalshi, no key: `/historical/markets/{ticker}/candlesticks` for the winner (one call a game, tip to end) and `game_stats` for the clock (one call a game). The milestone ids come in bulk, 500 a page, as in `12_EXPLORATORY/nba_floor/pull.py` (`milestones`). Reuse the caches of 176.2 and 176.3 in the main project's `exp_output/` first. 550 games, under 1,200 calls, 30 minutes; expect about one game in ten without a usable clock.

Known limits: DESK-EXIT is stated in the doctrine and was never run; this is its first look. `execution_bands.py` buffers come from an analytic argument on a dead pool: treat them as one candidate, not the answer. `submit_order` sizes in dollars and rounds down, so it cannot close an exact count (3 contracts at 5c becomes 2), and a close counts as new exposure, which a gate can refuse. This replay is NBA winners; the streams that order today are NBA props (books 10c to 31c wide on some nights) and one NFL leaf: both default to HOLD until tested. Selling is buying the other side: check in Kalshi's docs that the two net out and when the cash returns, and say if a demo order is still needed to prove it. W172.3: after an in-game jump the price wins as often as it says, so expect leaving
to cost about one spread and fee on average; the question is what it buys. H-EDGE-3: injury news is in the price within about a minute, so a filled bet cannot outrun it; a RESTING order can still be pulled. W176.5 tested pull rules on scorers and none beat leaving the bid alone. LEAF-MAP-FWD and H-EXEC-4 own the arm-order stream: the manager never touches it. `kalshi_client.py` uses the v2 order endpoint because v1 is deprecated: check netting on v2. `src/prediction_market_bot/quant/kalshi_fees_w92.json` marks one fee read as undated: price exits at the higher fee. GG-134 (the bootstrap leaves four risks out) and GG-2037 (NFL feeds) do not reach this block. The 2025-26 injury reports are in git (`12_EXPLORATORY/20261013_nba_games_availability/inj2026/` and its sibling).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M5, M8, M10; ADR-0018, ADR-0019; `RESULT_W176_5.md`; the W172.3 result in `12_EXPLORATORY/inplay_overshoot/`.

1. Expert sheet and SPEC first (~25 min), before any pull: the kinds of bet (favourite, underdog, longshot), the rules, the split by date, the one primary. Start the pull.
2. The rules (~40 min). `exit_rules.py`, pure: position, quote, clock, reason state in; HOLD / TRIM / OUT and a reason out. Candidates: hold; out when the price has moved against us by X; take most of it when the price reaches Y; decide once at half time; out when the reason is dead. Every rule prices its exit at the bid we could have hit, after fees.
3. Replay (~45 min). $1 on each side of every game's winner, bought at the ask an hour before tip, then every rule on the same minute path. A simulated night draws one side a game. **The rule to beat is "hold, but bet less"**: the stake that gives the same worst night costs nothing in spread, so an exit has to do better than that to ship. Choose on the first half of the season, judge on the second. Primary: how much of the worst-1-in-100 night (15 bets a night, drawn from the games) each rule removes per cent of average result it costs. Report the average, the worst night and the share of bets left early.
   Use the fair-market benchmark: in a fair market every exit costs its spread and fee, so print that line too.
4. Reason is dead (~25 min). For resting orders: a player our reason rested on is ruled out, returns, or the price crossed our number. Function plus test cases from real 2025-26 reports. 177.1 and 177.2 will name the reason on the row; read `who_out` and `reasons` if present, otherwise unknown and hold.
5. The manager (~35 min). New `scripts/run_exit_manager.py`: reads the order logs of the streams named in `PM_EXIT_STREAMS` (new, default empty, classified), asks the venue for the order and position state, writes one decision per open bet, and in mode `on` cancels or sends the closing order through `close_position` (exact contract count, never more than we hold, allowed to reduce risk when a cap is full, still stopped by the kill switch). Modes off / log / on; demo host only; kill switch first; one closing order per position; never opens or enlarges a bet. Test the double-run, the partial fill and the unreadable-venue cases.
6. Cron line file, registry row paused, a read-only box key for its log (~10 min).

The bar: every rule has an average cost and a worst-night number, beside betting less, on games it was not chosen on; and a dry run over a saved order log returns exactly one decision per open bet.

Output: RESULT_W177_3.md, SPEC, `exit_rules.py` and the manager with tests, the table Earl can read (rule, cost, worst night), the paused cron line.

Handoff (/session-end): the rule chosen per kind of bet and why, what netting on Kalshi does, what must be true before `log` and before `on`, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W177.4 — SIZE THE BET TO THE REASON, ON PAPER

```
W177.4 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION and risk, D6 layer 6, EL-13 and EL-12. Every bet is $1 whatever we know about it. Earl wants strength of evidence to decide size, with Kelly and risk, and later a route for larger tickets. Build that rule now and run it on paper beside the flat stake, so the day a leaf is proven the size is already tested. Kelly stays 0; no order changes.
EXPERT: a portfolio risk manager at a systematic fund; would reject Kelly on an unshrunk edge, a stake with no uncertainty in it, and five "independent" bets on one game.
IF IT WORKS: every logged row carries `paper_stake_usd` with its reason, the sitrep can show a paper book sized by evidence beside the flat one, and the larger-ticket route has a rule with limits instead of an opinion. If sizing by evidence does no better than flat even in a world where some bets are good: flat stays the paper rule, and we know our evidence measure is too weak to size on and by how much.
METHODS: M8 (Kelly under estimation error, fractional Kelly, drawdown), M1 (shrunk edges), M6 (correlated legs), M10 (planted worlds). Work as the leading expert in sizing under uncertainty.
Inputs:
- `src/prediction_market_bot/c4_risk_engine/arm_sizing.py` (`kelly_shaped_stake`, `size_for`, the caps), `src/prediction_market_bot/decision_trees/row_sizing.py` (`row_decision`), `src/prediction_market_bot/c4_risk_engine/slate_exposure.py` (`game_worst_usd`, `win_matrix`). Repo read.
- `src/prediction_market_bot/decision_trees/evidence/profit_bands.py`: evidence bands, built, used by nothing. `src/prediction_market_bot/research_desk/conviction.py` (`Trust`): the share of past gaps that came true. Import only; 177.2 edits it.
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz` (prices and results of 1,305 games) and `12_EXPLORATORY/bet_selectivity/` (the planted fair, +2c and +4c worlds of W173.7).

Known limits: ADR-0048: any positive Kelly needs the ruin check in `scripts/mc_empirical_bootstrap.py`; this block changes no `kelly_fraction` and the PLACED stake is byte-identical with the switch on or off (test). `arm_sizing.py` logs a Kelly-shaped number today at a hypothetical fraction with no uncertainty in it: that is what this replaces on paper. Real-money limits in `risk.py` are not read or copied (GG-1935). GG-192: no per-game limit in C4; the
paper book uses 176.6's. GG-2008: the ride board's caps were copied from real-money limits; derive yours. No leaf we own is proven, so on real history the right paper size is close to zero: that is a correct answer, not a failure. `leaf_map.json`'s stored edges cannot be told from luck (W173.7): never size on them unshrunk.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M6, M8, M10; ADR-0048; DOCTRINE §7 on banded acceptance; `RESULT_W173_7.md`; `RESULT_W176_6.md`.

1. Expert sheet and SPEC first (~25 min), before any code: what the size depends on (edge after costs, how sure we are, price, what else we hold on that game and that night), the bankroll it is written against ($1,000 paper, a unit and not a claim), the pass rule.
2. The rule (~45 min). `paper_stake.py`, pure: shrunk edge and its spread in, fraction of the paper bankroll out, by growth under uncertainty, capped by the game's worst 1 in 100 and the night's. Evidence ladder: no evidence 0; measuring, a floor stake; positive on unseen games, a small fraction; judged forward, the full rule. Each step's number has a derivation written beside it.
3. Prove it in known worlds (~45 min). Fair market, +2c and +4c on some leaves, and a world where our best-looking leaves are the wrong ones. 2,000 seasons each. Flat, plain Kelly, half Kelly and the new rule: growth, worst drawdown, chance of losing half. Primary: growth in the +4c world with drawdown no worse than flat, and no loss beyond flat in the fair one.
4. On real history (~20 min). The 1,305 priced games, stakes set from earlier months only. Expect near zero; report what it would have staked and why.
5. The larger ticket (~15 min). One page: what must be true about a pick (evidence step, agreeing reasons, price, room on the night) before the rule gives it five and ten times the floor. For the +900 kind, show the bankroll share and the losing streak to expect.
6. Wire it (~20 min). `row_decision` sizes each row on an empty book, so the game and night limits cannot bind there: write the row's size as before limits, and apply the limits in one pass over the night. `row_sizing.py` writes `paper_stake_usd`, `paper_stake_why` and the evidence step behind `PM_PAPER_STAKE` (new, default OFF, classified). A reader key prints a night's paper book beside the flat one.

The bar: in each planted world the four rules have growth and drawdown side by side; a saved slate gets a paper size with a reason on every row; the placed stake never changes.

Output: RESULT_W177_4.md, SPEC, `paper_stake.py` with tests, the world table, the larger-ticket page, the row fields and the reader.

Handoff (/session-end): the rule in three sentences, the world table, what evidence step our best leaf is on today, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W177.5 — THE LIVE PRICE KNOWS WHO IS ON THE FLOOR

```
W177.5 - BREADTH - MODEL: Sonnet - ~3 h
PURPOSE: BREADTH B1H and DEPTH D4, EL-07 and EL-03. Wave 176 built three pieces that have never met: a price for the rest of a game (score and clock only), a value for any ten players, and a recorder that sees the score, the clock and the five on each side every minute. Join them into one in-game price and one stream of rows, ready to install.
EXPERT: a quant who runs in-play basketball prices live; would reject a lineup effect applied to the whole time left, a starter with five fouls treated as available, and a stale lineup shown as tonight's.
IF IT WORKS: the recorder writes winner, spread, total and period prices that know who is on the floor and who has left the game, for the T4-LINEUP, T4-FLOW and T4-BOUNDARY bands, and the window can install it for the next NBA night. If the floor adds nothing to the price: the score-and-clock price goes into the rows alone, which is still the first live NBA price we log, and the floor value is logged beside it.
METHODS: M2 (possession model, rotation as a process), M1 (log loss and calibration by segment), M10 (held-out season), M9 and M12 (small, and blind is not zero). Work as the leading expert in in-running basketball.
Inputs:
- `src/prediction_market_bot/nba_engine/rest_of_game.py` (`draw_rest`), `12_EXPLORATORY/nba_rest_of_game/segment_table.json`, `12_EXPLORATORY/nba_rest_of_game/score_walk.py` (the five-checkpoint score on 1,321 games of 2025-26). Repo read.
- `src/prediction_market_bot/nba_engine/floor_state.py` (`value_on`, `gap`, `feed_floors`), `12_EXPLORATORY/nba_floor/floor.py` (writes a book for a date). Repo read.
- `scripts/run_nba_inplay_shadow.py`, `src/prediction_market_bot/c1_signal_ingestion/kalshi_live.py`: the recorder and the feed, both OFF. `scripts/nba_engine_props_shadow_install.py`: the installer pattern.
- The NBA event store: lineups, play-by-play and possessions, 2022-23 to 2025-26.

Known limits: W176.3 closed "the winner's price moves toward the floor gap" (0.00c [-0.37, +0.37]): do not re-run it; this asks whether OUR price gets better at the final score. The floor table's gain is small (0.00153 squared error a possession) and weakest in the last five minutes of close games. The only committed player book is dated 2026-07-01 and `value_on` refuses earlier dates: judging 2025-26 needs monthly books dated before each game, built with `floor.py` (its cache is under `exp_output/NBA_FLOOR`). For tonight that book has old teams and no rookies; there is no event store for 2026-27, so a moved player keeps his rating and a
rookie gets the league value; count them on every row. In 2026-27 the feed gives rotations with a game clock, unordered, with no entry at a period's start and possibly the five before or after the change: the opening five come from the lineup rows. 176.1 saw both fives on 10,571 of 11,835 live rows. No in-play arm is claimed: ADR-0068 wants a measured speed advantage and 176.1 did not show one. Installs need a memory line in `scripts/job_memory_fit.py`. GG-2037 is about the NFL feeds and is not this block's.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9, M10, M12; `RESULT_W176_1.md`, `RESULT_W176_2.md`, `RESULT_W176_3.md`; ADR-0029's T4 sub-band table.

1. Expert sheet and SPEC first (~20 min), before any code: how long the current five stay, what the rest of the game's lineup looks like, the comparisons and the pass rule.
2. How lineups run (~35 min), on 2022-23 to 2024-25: minutes until the next change by period and score, who closes a close game, when starters sit in a blowout, and what a fifth foul or an exit does. A small table, not a simulator of coaches.
3. Join them (~45 min). `draw_rest` takes an optional path of expected floor value over the time left, **minus the value of the rotation the pre-game price already assumed**. `floor_value` returns the whole rating (league, home, all ten players) and the pre-game margin already holds team strength, so only the difference may be added: the five now for as long as such fives last, then the team's usual rotation without anyone who has fouled out or left. No lineup, no change: today's output stays byte-identical (test).
4. Judge (~30 min) on 2025-26, never fitted: log loss for winner, spread and total at end of Q1, half, Q3, 6:00 and 2:00 left, with the floor and without it, game-clustered. Show separately the games where a starter had left by half time.
5. The recorder (~35 min). It prices with `draw_rest`, writes the floor value, who is missing, how many names were unknown, and period rungs beside the full game; the frozen W103.3 price stays on the row for comparison. A replayed finished game and the saved live night both run end to end. One pass under 15 seconds and 120 MB.
6. Ready to install (~20 min). New `scripts/nba_inplay_install.py` with install, readback and uninstall, box keys, a memory line, the registry row paused, and the 176.1 cell patch re-tested. Nothing installed.

The bar: one replayed game produces a row a minute with a price that knows the floor; the five checkpoints have the floor and no-floor scores side by side; the installer passes its own dry run.

Output: RESULT_W177_5.md, SPEC, the joined price with tests, the recorder, the installer and keys, the lineup table.

Handoff (/session-end): the checkpoint scores, share of live rows with both fives known, memory and time for one pass, the exact install order for the window, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W177.6 — COMPOUND SPLITS THAT MOVE A PLAYER'S LINE

```
W177.6 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH D5(b), EL-04 and EL-06. Earl, 11-02: "mid range jumper shooting archetypes during 2-4 minute close games on the road with your primary point guard hurt against a team that plays zone". W176.3 answered one such question literally: 13 attempts, it ranks nobody. The answer is not to stop asking. It is to let a thin question borrow from the wider ones around it, and turn the result into points for tonight's player against tonight's defence.
EXPERT: a basketball analytics lead who builds player projections for a trading desk; would reject a split quoted without the sample it borrowed from, a defence rated on one hot month, and a matchup effect that never touches the projection.
IF IT WORKS: the new switch `PM_NBA_SHOT_MATCHUP` makes a player's mean depend on where he shoots, how that defence guards those spots, and the situation, so his points, threes and rebounds lines move with the opponent for the first time, and every move carries its reason in words. If it does not improve the projection: the split machine stays as a reader that answers any question with its honest sample, the props keep today's means, and we know which level of detail stops helping.
METHODS: M2 (hierarchical shrinkage, shot-zone models), M1 (projection error, calibration), M4 (one primary), M10 (point in time, unseen season). Work as the leading expert in NBA matchup projection.
Inputs:
- The NBA event store: shots with zone, distance and result, lineups, possessions, 2022-23 to 2025-26. `src/prediction_market_bot/nba_engine/situation_splits.py` (`Situation`, `shot_zone`, `shot_frame`, `widen`). Repo read.
- `src/prediction_market_bot/pregame_shadow/nba_engine_props_c2_forecaster.py` (`team_means`): today's player means, which feed both the props stream and the board engine's rosters. `src/prediction_market_bot/nba_engine/player_means.py` (`c2_means`). Repo read.
- PAM roles and types: `src/prediction_market_bot/decision_trees/nba_pam_inputs.py`. `12_EXPLORATORY/nba_floor/example.json`: the ladder from 13 attempts to 207,228.

Known limits: EXP-NBAMATCHUP-001 already puts a TEAM shot-mix matchup in the game means, and H-DEPTH-ARCH-2 tested a team zone split as a tree leaf: this is the player's line, not the team's; do not repeat them. W176.3: "guards, any zone" has split-half 0.53; with a defensive five it falls to 0.15. W176.4: for who absorbs a star's shots, role did the work and player type added nothing beyond it. The live box store has no shot locations for 2026-27: this
season's zone mix must come from last season plus this season's twos, threes and free throws, so build and judge the version the box can really run, and report beside it what full locations would give. GG-2091: player points over-link to the team total in the joint draws; you change means only. The props stream places demo orders under EXP-NBAPROPS-001: with the switch off its rows are byte-identical (test). `nba_engine_props_c2_forecaster.py` is hashed into
`model_sha256`: a different version id when the switch is on. Keep the signature and return shape of `team_means`: 177.1 calls it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M4, M10; GRANULARITY_INDEX.md in full; `RESULT_W176_3.md` section 2; `12_EXPLORATORY/nba_props_role/RESULT_C2.md`.

1. Expert sheet and SPEC first (~25 min), before any code: the levels (player, type and role, league) for zone mix and zone make rate, the defence's side, which situations enter (road, rest, expected close game, primary guard out), the one primary.
2. The machine (~50 min). `shot_matchup.py`: any question as a list of conditions; the answer is a value, a range, and how much came from each level. Learn how much to borrow on 2022-23 to 2024-25. Earl's sentence above is the test case: print the ranking it gives now, with ranges and with what it borrowed.
3. To a projection (~40 min). Tonight's points, threes and rebounds mean = minutes x shots by zone x make rate against this defence, plus free throws as today. Only the difference from an average opponent is applied to today's mean, shrunk.
4. Judge (~30 min) on 2025-26 player-games of 15 minutes or more, never fitted: squared error and calibration at common prop lines, against today's means, game-clustered. Primary: points. Then threes and rebounds, then the games with a primary guard out. Report both the box version and the full-location version.
5. Wire it (~25 min). `PM_NBA_SHOT_MATCHUP` (new, default OFF, classified) in `team_means`, a small dated table file the box can load, the reason in words on the row, five-part entries for the splits used, a seat row in `nba.toml`, logged only.
6. The other sports (~10 min). One paragraph each: what the same machine needs to run on NHL shots and NFL plays.

The bar: Earl's question gets a ranked answer with ranges and its borrowed share; and tonight's projection has a held-out error beside today's on the version the box can run.

Output: RESULT_W177_6.md, SPEC, `shot_matchup.py` with tests, the answered question, the table file, the switch.

Handoff (/session-end): the answer to his question in plain words, error against today's means for both versions, size of the table and memory, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

---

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

