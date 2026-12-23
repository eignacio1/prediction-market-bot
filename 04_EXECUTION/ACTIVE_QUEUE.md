# Active queue — the only prompt file to read

> **Wave 173 is out (SW-12, 2026-12-23 UTC): seven blocks below, 173.1-173.7. Wave 172 is landed (#878). One decision is waiting on Earl (H-POOLED-1, by 12-28). Box memory NOT green.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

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

| Part of the project | Now (12-23, after Wave 172) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 77 of 171 cells logging · 22 of 40 families · 5 of 5 bands; NHL player props cannot be priced (empty player list) | build order comes from 173's trees; **a block by Wave 175** | 159-160 (12-16) |
| **DEPTH** engines, factors | applied: NFL 18 of 27, NBA 11 of 17, NHL 8 of 12, MLB 0; most cannot reach a bet (172.5) | 173.1-173.3 let them compete for splits on thousands of games | 172.5 |
| **DEPTH** PAM | no route changed; no split names it | a candidate split in 173.1; props next | 171.5 |
| **DEPTH** Muse, qualitative | 35 files with no reader; five feeds now checked at intake | first new files 12-23; a reader by 175 or the job stops | 172 (intake) |
| **EXECUTION** | 15,078 demo orders, 515 filled (3.4%), +3.4c a filled contract; about 60 fills since 12-03 (box 12-23) | demo is too thin to learn from; 173.4 uses real trades | 172.2, 172.6 |
| **PROOF** | 64 live tests sorted: 8 to park | 173.1-173.3, one primary test each | 172 |
| **RUNNING** | 150 components off or not writing (box 12-23); 00Z low 185 MB on 12-23 | fresh evening read once 172.7 is deployed, then the six groups worth turning on | 172.7 |
| **Risk and sizing** | Kelly 0; same-game correlation not connected; nothing between one bet and the whole book (GG-192) | 173.5 | 173.5 is the first |
| **MLB** | engine and bullpen work landed; off by 7 points on totals | 173.3 | 172.7 |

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

**Every wave:** at least 3 of 5 blocks serve goals 1, 2 or 4. Contents come from the last wave's results, never drafted ahead. **Every close:** which goal moved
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

## ▶ NOW — WAVE 173 · SW-12 · seven blocks, 173.1-173.7 (operator 12-22 20:22 PT: "Get the next wave set up while you're at it - 5 to start with. Learn from your mistakes with the past wave - remember, good strategic design inevitably covers tactical errors")

**State, 2026-12-23 06:35Z:** 173.4 is landed (#879). 173.1, 173.2, 173.3 and 173.5 were PARKED by the operator (12-22 22:21 PT), committed on their own branches on the
Mac, not pushed; 173.1's last commit says no fit or judge has run and 173.2's says no outcome has been read. To resume, paste this into each parked terminal:

```
RESUME W173 (window, SW-12). You were parked, not cancelled.
1. git fetch, merge origin/main into your branch, then read your own resume note, SPEC.md, its amendments and its "## Expert sheet". Do not redo finished steps and do not re-pull what is on disk.
2. If the expert sheet is missing, write it now (METHODS_LIBRARY.md, "How a block uses it"), before any judge or final score.
3. Finish the block from where the note stops, same bar and same call caps. One look at the judge games.
4. prepush_check CLEAN, one push, open the PR, handoff with a LIBRARY: line, end.
```

**What 173 is for: teach the tree.** The routing map that places every arm order (`leaf_map.json`) was fit on 375 games from three weeks in the fall. Most of its
365 branches saw 3 to 60 games, one of 113 armed branches survived its own held-out check, and 252 say no bet. Kalshi's free history has 1,600+ NBA, 1,800+ NHL
and 2,400+ MLB games with hourly bid and ask. This wave refits the tree where the games are, sport by sport, and builds the two layers under it that money needs:
how to enter, and how much can go wrong at once.

- **173.1** refits the NBA tree on the 2025-26 season, with lineup, rest and matchup as candidate splits.
- **173.2** refits the NHL tree, and tests the one group Wave 172 found losing money: small bettors buying overs.
- **173.3** refits the MLB tree on 2026 and gives our engine its first real test against real prices.
- **173.4** finds the cheapest way to enter a bet we already want: take, wait, or post and then take.
- **173.5** measures what one bad night costs when many bets lose together, and connects same-game correlation to sizing.
- **173.6** (added 12-23) runs the serving map on the 2025 NFL season it never saw, then refits football, the one sport this wave had left out.
- **173.7** (added 12-23) asks how many of the map's 113 armed leaves luck alone would arm, and sets the evidence bar and bets-per-game limit for every tree.

**What Wave 172 taught, and where it went.** In-game overshoot: closed. Winners markets: priced well, so no block leans on them. Posting beats taking by about 2c but gets
picked off at the back of the line: 173.4 tests it only on bets we want. Waiting saves 1.7-2.4c a step in NBA and almost nothing in MLB after 6 h: every tree here
enters at more than one time. Only price, move and a few filters can change a bet: 173.1-173.3 let factors compete for a split on enough games to win one.
Demo orders: 15,078 placed, 515 filled, about 60 since 12-03, so no block uses demo fills as evidence.

**Whole-project view, rows moved:** DEPTH and PROOF (173.1-173.3), MLB (173.3), EXECUTION (173.4), risk and sizing (173.5, untouched until now). **Left on purpose:** BREADTH
(which unbuilt cells to build comes out of these trees; due by Wave 175), RUNNING (172.7's memory cuts deploy first, then a fresh evening read), Muse readers (its new
files start 12-23).

**Already ours:** used: leaf_map and its replay, the NBA depth pool and NHL event stores, W160.3 engine draws, the posted-price scorer, joint-structure results. Not used, on purpose: Muse feeds (first files 12-23),
the box (memory), PAM as a headline (closed pooled). Missed: the quant toolbox and the non-quant expert sections (W134, W135).

**Pillars:** PROOF (173.1, 173.2, 173.3, 173.6, 173.7) · EXECUTION (173.4, 173.5). SW-12 goals 1 and 3, 1, 5, 4, 4, 1, 1.

**Dependencies:** none. Wave 172 is on main. No block needs the box or another block's result.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Challenger only, Kelly 0, no order, no install, no switch turned on, the serving map
is not edited. EXPLORATORY look-backs; a pre-registration is a DRAFT and the window freezes it.

**Seals.** 173.1-173.3 and 173.6 use only games before 2026-11-01, so no frozen forward population is touched. 173.4, 173.5 and 173.7 use this season's prices and read no outcome.

**Shared pull rule (173.1-173.4 pull at the same time from one address).** One request at a time, 1.0 second between requests. On a 429, wait 5 seconds and double the gap for
the next minute. Append each response as it arrives so a restart resumes. Stop at the block's call cap and score what you have. Raw pulls stay out of git; commit
the compact table the score needs, under 5 MB.

**API facts, tested 12-23 from the operator's Mac.** Base `https://api.elections.kalshi.com/trade-api/v2`, no login. Old markets: `/historical/markets?series_ticker=S&limit=1000&cursor=`
then `/historical/markets/T/candlesticks?start_ts=&end_ts=&period_interval=60`, one call per market, fields `yes_bid.close`, `yes_ask.close`, `volume`. The whole-game and
batch endpoints return nothing for old games: do not use them. Settled on or after 2026-11-02: `/series/S/markets/T/candlesticks`, fields `yes_bid.close_dollars`,
`volume_fp`. **Never pick rungs by `volume_fp`**: it is lifetime volume and includes in-game trading, so it leaks the result (corrected 12-23; 173.1-173.3 each caught it in their SPEC and use pre-game rules).
**Start times:** NEVER expected expiration minus 3 hours (wrong by an hour or more on 99 of 465 NBA games, W172.4). Use the sport's own store; MLB start is in the ticker,
Eastern time. Drop a game with no start and count it.

| Block | Owns |
|---|---|
| 173.1 | new `12_EXPLORATORY/tree_refit_nba/` |
| 173.2 | new `12_EXPLORATORY/tree_refit_nhl/` |
| 173.3 | new `12_EXPLORATORY/tree_refit_mlb/` |
| 173.4 | new `12_EXPLORATORY/entry_policy/` |
| 173.5 | new `12_EXPLORATORY/slate_risk/`, `src/prediction_market_bot/decision_trees/row_sizing.py`, new `src/prediction_market_bot/c4_risk_engine/slate_exposure.py` |
| 173.6 | new `12_EXPLORATORY/tree_refit_nfl/` |
| 173.7 | new `12_EXPLORATORY/bet_selectivity/` |

Shared: `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` and `12_EXPLORATORY/research_desk/theses.toml` (each block adds only its own DESK row, in BOTH files).

**The tree method, the same in 173.1-173.3 and 173.6 so the three can be pooled later.** Unit: one game. Market state: favoured-side price, hours to start (24, 6, 2, last hourly quote before
start), move since the previous time, spread, volume. Arms, each priced at the touch with `fee(series, price, contracts, at=<now>)`, so the answer is what the arm pays
today: RIDE (the favoured side), FADE (the other side), FOLLOW the last move, and NO BET. Use separate price bins at 85-92c and 92-98c: there RIDE is selling the longshot
and FADE is the pot of gold, and the report names them so. Fit with partial pooling across neighbouring leaves; a leaf keeps an
arm only if its pooled lower 80% bound on fit is above zero. **One primary test:** the whole routed tree, net per contract on the judge games, 90% game-clustered, one
look. State the smallest effect it can see BEFORE looking. Then its paired difference against the serving map on the same rows, then leaves with BH q 0.10.

---

### W173.1 — THE NBA TREE, REFIT ON A FULL SEASON

```
W173.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goals 1 and 3. The NBA branches of the serving map saw 6 to 86 games each. Refit them on 2025-26 and let lineup, rest and matchup factors compete
for splits on a sample that could let one win.
EXPERT: an econometrician of policy trees; would reject a leaf armed on a handful of games, or any factor stamped after the quote.
METHODS: M5 (policy learning from logged prices), M1 (shrinkage across leaves), M4 (one primary test). Work as the leading expert in policy trees for markets.
Inputs:
- Kalshi hourly candles for KXNBASPREAD, KXNBATOTAL, KXNBATEAMTOTAL and KXNBAGAME, 2025-26 season. Cap 3,600 calls at 1 a second, about 70 minutes.
- Candles already saved on this Mac, use these first: worktree `20261222T224131Z-w171-5-nba-depth-pool`, folder nba_depth_pool/data (503 games, spread and total,
  Feb-Jun 2026) and the W172.4 worktree's team-total candles (evidence_budget/raw). If a folder is gone, spend calls from the cap above.
- `12_EXPLORATORY/nba_depth_pool/run.py`: how lineups, rest and rotation were built point in time, and the store with official start times. Repo read.
- `src/prediction_market_bot/decision_trees/leaf_map.json` (the serving map) and `src/prediction_market_bot/quant/money.py`. Repo read.

Known limits: `leaf_map.json` is the thing under test, not a benchmark of truth. Pooled PAM + rest already closed (H-DEPTH-NBAPOOL-1): do not re-run it as a headline; it enters
only as candidate splits. `money.py` reads the fee table rebuilt from Kalshi on 12-23. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: about 480 judge games, detects 3c a contract; expected 1c at best after fees.
UNDERPOWERED ON PURPOSE: the saved candles set the sample; the tree against the serving map (paired) is the sharper read, and a null here means "nothing above 3c".

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M1 / M4 / M5; the tree method, start-time and pull rules in the wave header; `12_EXPLORATORY/nba_depth_pool/RESULT_W171_5.md`;
`12_EXPLORATORY/route_ablation/RESULT_W172_5.md`.

1. SPEC first (~20 min). Commit a new SPEC.md in your folder before any outcome is joined: fit games before 2026-03-01, judge games 03-01 to the end of the playoffs, the leaf
   grid, the shrinkage, the candidate splits (at most eight, named), the primary test and its detectable effect.
2. Data (~75 min, the pull runs while you build). Per game three spread rungs chosen from pre-game information, three totals, two team totals a side, one winner. Sample games evenly by month,
   seed 1731. Check 20 games by hand: is the last quote really before the tip?
3. The state tree (~35 min). Fit, freeze, judge once. Report arms by family and time, and how often it disagrees with the serving map.
4. Factor splits (~35 min). Within the frozen tree, may a factor flip the arm of a leaf? Lineup out or projected, rest and travel, pace, shot-zone matchup, rotation. Judge the tree
   with splits against the tree without, paired by game.
5. What it means (~15 min). Which leaves would route differently tomorrow, how many bets a night that is, and what forward test would confirm them.

The bar: the primary number with its interval and detectable effect, whichever way it falls. A tree that says NO BET nearly everywhere is a finding; say it plainly.

Output: a new RESULT_W173_1.md, the fitted map as a challenger JSON in your folder only (same key format as `leaf_map.json`), code, SPEC, one DESK row (doctrine and theses.toml).

Handoff (/session-end): primary result, games fit and judge, difference from the serving map, factor verdict, calls used, what was not verified.
END OF BLOCK
```

### W173.2 — THE NHL TREE, AND THE PEOPLE BUYING OVERS

```
W173.2 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. Wave 172 found one group losing money on fit and on judge: small bettors in NHL totals, mainly buying overs (makers +4.2c a contract, about $6,600 a night
across all makers). Refit the NHL tree on 2025-26 and ask first whether WE can be on the other side of that trade by simply taking the under or the no.
EXPERT: a researcher of longshot and overs bias in low-scoring sports; would reject a gap measured at the mid that nobody can trade.
METHODS: M5, M1, M4, M7 (who pays). Work as the leading expert in retail bias in low-scoring sports.
Inputs:
- Kalshi hourly candles for KXNHLTOTAL, KXNHLSPREAD, KXNHLGAME and KXNHLGOAL, 2025-26 season. Cap 3,600 calls at 1 a second, about 70 minutes.
- `exp_output/NHL_EVENTS/` in the main project folder on this Mac: games, box players, events and shifts by season, with official start times. Read only.
- `12_EXPLORATORY/who_pays/RESULT_W172_1.md` and score.py beside it. Repo read.
- `src/prediction_market_bot/decision_trees/leaf_map.json` and `src/prediction_market_bot/quant/money.py`. Repo read.

Known limits: W172.1's pool is mostly in-game prints under $10, and a posted order cannot choose who takes it. This block asks a different question: is the pre-game price of those overs
too high for a taker of the other side? `leaf_map.json` is the thing under test. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: with the add-in below, about 650 judge games for the OVERS test, detects 2.5c; expected 2.9c (W172.1: 2.9 to 4.2c). Without it: 200 games, 4 to 5c.
ADD-IN (12-23): if no judge outcome is joined yet, amend the SPEC so the OVERS judge sample is every game from 2026-02-01 on; pull totals 7.5 and 8.5 and one 1+ and one 2+ goal
market for the missing games, extra cap 1,800 calls at 1 a second, 30 minutes. The tree test keeps its original games.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M1 / M4 / M5 / M7; the tree method, start-time and pull rules in the wave header; the W172.1 result.

1. SPEC first (~20 min). Commit a new SPEC.md in your folder before any outcome is joined: fit games before 2026-02-01, judge 02-01 to the end of the playoffs. Two named tests, in
   this order: (a) the OVERS test: buy NO on total rungs priced 2-25c YES and on goal-scorer rungs priced 2-20c YES, at the last quote before start, pooled; (b) the
   routed tree. Detectable effect for each, written down before looking.
2. Data (~75 min, the pull runs while you build). Per game four total rungs (at least two of them under 25c), two puck lines, the winner, and two goal rungs. Even by month, seed 1732.
3. The overs test (~25 min). Net per contract at the touch and at the mid, by price and by hours to start. If it fails only at the touch, say how much of it the spread eats.
4. The tree (~40 min). Fit, freeze, judge once, compare with the serving map. Then may back-to-back, starting goalie or expected-goals form flip a leaf? Point in time only.
5. What it means (~15 min). Bets a night, dollars resting at those prices, and the forward test that would confirm it.

The bar: both named tests answered with interval and detectable effect.

Output: a new RESULT_W173_2.md, the fitted map as a challenger JSON in your folder only, code, SPEC, one DESK row (doctrine and theses.toml).

Handoff (/session-end): the overs answer first, then the tree, games fit and judge, calls used, what was not verified.
END OF BLOCK
```

### W173.3 — THE MLB TREE, AND OUR ENGINE AGAINST REAL PRICES

```
W173.3 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 5. MLB is our biggest pool of games and is idle until March. The engine priced all 2,429 games of 2026 and was never set against Kalshi's prices for them. Do
that now, so the 2027 questions are chosen from evidence.
EXPERT: a baseball market modeller; would reject an engine judged on lineups the price had not seen, or corrected on the games that judge it.
METHODS: M5, M1 (recalibration held out), M4. Work as the leading expert in baseball market modelling.
Inputs:
- Kalshi hourly candles for KXMLBTOTAL, KXMLBTEAMTOTAL, KXMLBSPREAD and KXMLBGAME, March to October 2026. Cap 3,600 calls at 1 a second, about 70 minutes.
- `12_EXPLORATORY/mlb_engine/w160_3/run_w160_3_backtest.py` and `12_EXPLORATORY/mlb_engine/RESULT_W160_3.md`: per-game engine probabilities, training ends 2025. Reads the local
  store `~/mlb_store`. If no cached draws are on this Mac, rerun with 400 draws and say so. Repo read.
- `src/prediction_market_bot/decision_trees/leaf_map.json` and `src/prediction_market_bot/quant/money.py`. Repo read.

Known limits: the engine is off as built (2026 totals about 7 points low, batter props about 3 points high, W160.3). Correct that on fit games only, and report raw and corrected. L01, L02,
R03 and R04 were found on 2026 data: they are not confirmed here, only described. The fee was half from 2026-08-07 to 12-14; score at today's full fee. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: with the add-in below, about 785 judge games for MODEL FADE, detects 3c; expected 1c at best.
UNDERPOWERED ON PURPOSE: the question "does the price move toward the engine" is far better powered than the money test and is the one that sets 2027.
ADD-IN (12-23): if no judge outcome is joined yet, amend the SPEC to add 600 judge games (seed 1733), two contracts each (total over 8.5, home winner), for test (a) and the engine
questions; extra cap 1,200 calls at 1 a second, 20 minutes. The tree test keeps its original games.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M1 / M4 / M5; the tree method, start-time and pull rules in the wave header; the W160.3 result; the MLB 2027 section of
`12_EXPLORATORY/evidence_budget/RESULT_W172_4.md`.

1. SPEC first (~20 min). Commit a new SPEC.md in your folder before any outcome is joined: fit games to 2026-07-15, judge after. Two named tests: (a) MODEL FADE, take the side the
   corrected engine prefers when it clears spread and fee, pooled; (b) the routed tree with that arm added. Detectable effect for each, before looking.
2. Data (~75 min, the pull runs while you build). Per game three totals, one team total a side, two run lines, the winner. Even by month, seed 1733.
3. The engine test (~40 min). Correct the bias on fit, freeze, judge once. Then the sharper question: does the price move toward the engine's number between 6 h and the last quote? That
   says whether the engine knows something even if costs eat it.
4. The tree (~30 min). Fit, freeze, judge once. Which arms does MLB support: ride, fade, follow, model, pot of gold, or none?
5. The 2027 list (~15 min). Two or three questions with the 2026 number, the sample each needs, and what each answer changes. DRAFT only.

The bar: a plain answer to "does our MLB engine know anything Kalshi's price does not?"

Output: a new RESULT_W173_3.md, the fitted map as a challenger JSON in your folder only, code, SPEC, the draft questions, one DESK row (doctrine and theses.toml).

Handoff (/session-end): the engine answer first, then the tree, the 2027 list, games fit and judge, calls used, what was not verified.
END OF BLOCK
```

### W173.4 — THE CHEAPEST WAY INTO A BET WE ALREADY WANT

```
W173.4 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — SW-12 goal 4. Wave 172 gave two halves: waiting saves about 4c in NBA between 6 h and start, and posting beats taking by about 2c but gets picked off. Nobody has put
them together on the trades our router actually picks. The result is an entry schedule the execution layer can follow.
EXPERT: an execution researcher; would reject any saving that assumes a resting order filled without a print.
METHODS: M3 (markouts, queue bounds, cost against arrival price), M5 (paired policies on the same intents), M4. Work as the leading expert in trade execution.
Inputs:
- Kalshi one-minute candles and trades for this season's NBA, NHL and NFL spreads, totals and team totals. Cap 2,400 calls at 1 a second, about 50 minutes, two calls a market.
- `12_EXPLORATORY/market_calibration/rows.parquet` (mids and spreads by horizon, with start_ts). DROP the outcome column `y` on load. Repo read.
- `12_EXPLORATORY/engine_split/replay_w169_4.py` (rows to Situations to routes) and `12_EXPLORATORY/posted_price/score.py` (fills with both queue bounds). Repo read.
- `src/prediction_market_bot/decision_trees/leaf_map.json` and `src/prediction_market_bot/quant/money.py`. Repo read.

Known limits: routed decisions on games after 11-12 belong to a frozen test, so this block NEVER reads an outcome: it scores price paid and price moves only. `leaf_map.json` supplies the
intents, right or wrong. Candle quotes carry no size. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M5; `12_EXPLORATORY/posted_price/RESULT_W172_2.md`; the late-entry section of `12_EXPLORATORY/evidence_budget/RESULT_W172_4.md`.

1. SPEC first (~20 min). Commit a new SPEC.md in your folder: an intent is one routed side on one market, first decided at 6 h (T2). Six policies: take at 6 h; take at 2 h; take at the last
   minute before start; take at the first spread of 2c or less, else last minute; post at 6 h and take at 30 min if unfilled; post at 2 h and take at 10 min if unfilled. Split
   games in half by date: choose on the first half, judge on the second, one look.
2. Data (~55 min, the pull runs while you build). 1,200 intents, balanced by sport, family and arm, seed 1734.
3. Score (~55 min). All-in price per intent (price plus fee, posts under best and worst queue), paired against "take at 6 h", 90% game-clustered. Every intent must end filled; that is
   what makes the policies comparable. Report how often the route itself would have changed by the later time.
4. What the wait costs (~25 min). For bets that were right by price (the last quote moved our way), did waiting or posting give up the move? Split the saving into spread, drift and fee.
5. The schedule (~20 min). One table: sport by family by hours to start, which policy, expected cost, and what the 01-05 look (H-DESK-LATE-1) will and will not add.

The bar: a policy wins only if it beats take-at-6h on the judge half under the WORST queue bound with its interval clear of zero.

Output: a new RESULT_W173_4.md with the schedule table, code, SPEC, one DESK row (doctrine and theses.toml).

Handoff (/session-end): cents saved by policy and sport under both bounds, the schedule, how often routes changed, calls used, what was not verified.
END OF BLOCK
```

### W173.5 — WHAT DOES ONE BAD NIGHT COST?

```
W173.5 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — SW-12 goal 4, the risk half of any real-money page. The bot can hold dozens of bets a night and sizes a moneyline and a spread on the same game as if they were unrelated.
Measure how much really loses together, then connect it to sizing.
EXPERT: a portfolio risk manager for event contracts; would reject a tail number built on independent legs of one game.
METHODS: M8 (dependence and tail loss), M6 (joint outcomes in one game), M9. Work as the leading expert in portfolio risk for event contracts.
Inputs:
- `src/prediction_market_bot/decision_trees/row_sizing.py` (DRAWS_PROVIDER = None, nothing sets it), `src/prediction_market_bot/c4_risk_engine/arm_sizing.py`, `risk.py` in the same
  package (limits). Repo read.
- `12_EXPLORATORY/joint_structure/` and `12_EXPLORATORY/nfl_joint_structure/`: measured same-game dependence between families. Repo read.
- `12_EXPLORATORY/market_calibration/rows.parquet`: this season's NBA, NHL and NFL mids and spreads by horizon. DROP the outcome column `y` on load. Repo read.
- `12_EXPLORATORY/engine_split/replay_w169_4.py`: rows to routes, to rebuild real nights. Repo read. No pull from any site in this block.

Known limits: the limits in `risk.py` (500 a single event, 0.20 drawdown, 0.15 a day) were set for an older system and need a formal ADR revision before real money; this block
reports against them and changes none. Exposure is tracked only per bet and per portfolio, with nothing between (GG-192): that middle level is this block. The demo caps are copies of
real-money constants (GG-2008) and market depth caps the useful bankroll (GG-045): report against both, change neither. `arm_sizing.py` merges two legs only at phi 0.90 or more,
which a moneyline and a spread may never reach: say what the measured phi is and whether that threshold can ever bind. Kelly stays 0.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M6 / M8 / M9; the two joint_structure results; backlog B-184; item 2 of the top tier in `04_EXECUTION/HYGIENE_W172_8.md`; ADR-0048 and ADR-0054 section 5.1 (it governs the per-game cap).

1. SPEC (~15 min). Commit a new SPEC.md in your folder: what a night is, flat 1-unit stakes, outcomes simulated from market prices plus measured dependence. No real outcome is read.
2. Real nights (~30 min). Rebuild every slate since 11-06: armed bets a night, by game, sport, arm and side. How many are really the same bet twice?
3. Loss on a bad night (~55 min). Simulate 20,000 times under three assumptions: independent (what sizing assumes today), same-game dependence, and same-game plus a shared daily factor
   for bets leaning one way (all overs, all favourites). Report the 1-in-20 and 1-in-100 night, worst drawdown over a season, and how far "independent" understates it.
4. Connect it (~50 min). A provider for DRAWS_PROVIDER from the measured same-game dependence, and new `slate_exposure.py`: given tonight's open bets, how many independent bets they are
   really worth, and the expected 1-in-100 loss. Both default OFF; sizing byte-identical while off (test). Tests on hand-built cases with known answers.
5. The page (~20 min). A plain table for the operator: at $1, $5 and $20 a bet, what a normal bad night, a rare one and a bad season would cost, next to today's limits.

The bar: one number for how much today's sizing understates a bad night, and a tested switch that fixes it for one game.

Output: a new RESULT_W173_5.md with the operator table, the provider, `slate_exposure.py`, tests. No DESK row unless a hypothesis was tested.

Handoff (/session-end): bets a night, effective independent bets, the understatement, the operator table, what the limits would need, switches added, what was not verified.
END OF BLOCK
```

### W173.6 — FOOTBALL: DOES THE MAP HOLD ON A SEASON IT NEVER SAW, AND WHAT REPLACES IT?

```
W173.6 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. Football holds 44 of the serving map's 113 armed leaves, more than any sport, and is the one sport Wave 173 had not refit. On spreads and totals the map
claimed +1.9 to +2.8c a contract on fit and made -2.2 to -5.4c on its own held-out games. The whole 2025 season is history it never saw: test the map there, then refit.
EXPERT: an NFL market modeller; would reject a map judged on games it was fit on, or eight strikes of one game counted as eight results.
METHODS: M10 (held-out replay, one look), M5 (policy trees on logged prices), M1 (shrinkage), M4. Work as the leading expert in NFL side and total markets.
Inputs:
- Kalshi candles for KXNFLSPREAD and KXNFLTOTAL, 2025 regular season and playoffs (285 games) and September-October 2026 (108 games). Cap 3,000 calls at 1 a second, about 55 minutes.
- Already saved on this Mac, use first: 2025 spread one-minute candles and start times in worktree `20261208T052632Z-w152-2-leaf-replication`, folder earned_leaf/replication/data, or
  `20261209T034535Z-w153-4-pam-nfl-spreads`, folder pam_nfl_spreads_2025/data. Read only. If gone, spend calls from the cap.
- `src/prediction_market_bot/quant/retro_route.py` (dedupe, add_moves, leaf_key, arm_nets) and `src/prediction_market_bot/decision_trees/leaf_map.json`. Import, do not rewrite. Repo read.
- `12_EXPLORATORY/earned_leaf/replication/RESULT_W152_2.md`: the snapshot grid and the start-time source that already worked. Repo read.
- nflverse 2025 and 2026 schedules (kickoff, rest days, roof, wind, starting quarterback). Free, no key.

Known limits: `leaf_map.json` is the thing under test. 2025 spreads are not fully blind: one leaf (T3, 80c+, down) was tested there and made -0.4c, and riding every spread made -2.3c. Totals were
never routed on 2025. Report spreads and totals apart as well as together. Team totals started in December 2025 and were barely quoted: leave them out and say so. MODEL_FADE leaves need an
engine probability that does not exist here: score them no bet and count them. `retro_route.py` prices with the fee it was built with: charge `money.fee` at today's table instead.
`kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: 285 games, detects 2.9c a contract (from W153.4's spread rows); expected 2.3c if the map's own claim is true.
UNDERPOWERED ON PURPOSE: this is every NFL game that exists outside the map's own window. If the truth is the -2 to -5c its held-out check showed, the test sees it easily.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M1 / M4 / M5 / M10; the tree method and pull rules in the wave header.

1. Expert sheet and SPEC first (~25 min), committed before any code, pull or outcome. Rungs from pre-game information only: three spread and three total strikes nearest the last 24 h line, plus
   one deep favourite rung (80c or more) on each. Times: T1 start-24 h, T2 start-465 min, T3 start-55 min, as the bot logs them.
2. Data (~60 min, the pull runs while you build). 2025 first, all games; then 2026 September and October.
3. The map on 2025 (~35 min). One look: net per contract over everything the serving map would have bet on 285 games, spreads and totals pooled, 90% game-clustered. Then by family, by arm, and
   the calibration line that matters: each leaf's claimed net against what it made.
4. The refit (~40 min). Fit a new NFL tree on 2025 with the header's tree method, a leaf needing at least 20 games; freeze it on disk and commit; judge once on 2026 September-October, paired
   against the serving map. Candidate splits, at most five, all known before kickoff: wind and roof on totals, quarterback change, rest or bye, division game, spread width.
   Detectable effect on 108 games stated before looking; expect it to be 5c or more, so read direction, not a verdict.
5. What it means (~15 min). Which of the 28 spread and total leaves would you still bet tomorrow, and how many bets a week that is.

The bar: the 2025 number with its interval, whichever way it falls. If the map loses, say plainly which arms lose and route them to no bet in the challenger file.

Output: a new RESULT_W173_6.md, a challenger NFL map JSON in your folder only (same key format as the serving map), SPEC, code, one DESK row (doctrine and theses.toml).

Handoff (/session-end): the map's net on 2025, claimed against realised, leaves that survive, the refit's paired difference, calls used, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W173.7 — HOW PICKY SHOULD THE BOT BE?

```
W173.7 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. W173.5's first result: the map arms about 462 bets a night that act like 81 separate ones. How many of those armed leaves would a fair market have handed us by luck?
Answer that, then set the evidence bar and the bets-per-game limit every refit tree must pass.
EXPERT: a statistician of selection and false discovery; would reject any rule tuned on the same results it is praised for, or a false-alarm rate that ignores same-game dependence.
METHODS: M4 (false discovery), M10 (backtest overfitting), M6 (joint outcomes in one game), M1 (shrinkage). Work as the leading expert in selective inference.
Inputs:
- `src/prediction_market_bot/quant/retro_route.py`: `route`, the exact procedure that built the serving map, and `12_EXPLORATORY/retro_route/results.json` (its fit and held-out numbers per leaf). Repo read.
- `src/prediction_market_bot/decision_trees/leaf_map.json`: 365 leaves, 113 armed. Repo read.
- `12_EXPLORATORY/market_calibration/rows.parquet`: real nights, games, strikes, mids and spreads this season. DROP the outcome column `y` on load. Repo read.
- `12_EXPLORATORY/joint_structure/RESULT_W161_4.md` and `12_EXPLORATORY/nfl_joint_structure/RESULT_W166_2.md`: measured same-game dependence. Repo read.
- `src/prediction_market_bot/quant/variance.py`, `inference.py`, `multiplicity.py` in the same package, and `money.py`. Use them. Repo read. No pull from any site in this block.

Known limits: every outcome here is SIMULATED from market prices; no real result is read, so no judge sample is spent. `leaf_map.json` and `results.json` supply counts and stored statistics only.
A simulation is as good as its dependence model: run the main answer at half and double the measured same-game correlation. `retro_route.py` uses the fee of its day: charge `money.fee` today.
`kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it. `leaf_map.json` was built from the bot's own logged rows, so match its games per sport, leaves and rows.

Power: 2,000 simulated maps per rule, detects 0.2c; expected 2c (the planted advantage).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M1 / M4 / M6 / M10; `12_EXPLORATORY/retro_route/SPEC.md`.

1. Expert sheet and SPEC first (~25 min), committed before any code or simulation: the simulator, the rules compared, the score, and the one number that answers the block.
2. The luck test (~50 min). Simulate a market that is exactly right, on slates shaped like the map's own fit sample. Run the real map-building procedure 2,000 times. How many leaves does luck arm,
   and what net do they claim on fit? Put the real 113 and their claimed net next to that spread.
3. Plant real advantages (~40 min). Give 5% of leaves a true +2c after costs, then +4c. For each rule: how many true ones it finds, how many false ones it arms, and the true net per bet.
   Rules, at most twelve, named in the SPEC: today's rule; the header's pooled 80% bound; bounds of 90 and 95%; minimum games of 20, 50 and 100; false-discovery control at 10%.
4. Bets per game (~30 min). With the best two rules: all bets, at most one per game, one per market family, two per game. Net a night, and the 1-in-100 night, at $1 a bet.
5. Apply it (~20 min). Using stored fit statistics only, which of the 113 armed leaves pass the recommended rule, how many bets a night remain, and how many games a leaf needs before a true 2c
   can be told from luck. That last number goes to every future tree.

The bar: one recommended rule with its false-arm rate, its hit rate at +2c, and the bets per night it leaves, chosen by the score fixed in the SPEC.

Output: a new RESULT_W173_7.md with a one-page table for the operator, a small reusable module `bet_rules.py` in your folder with tests on hand-built cases, SPEC. No DESK row: no market hypothesis is tested.

Handoff (/session-end): leaves armed by luck against 113, the recommended rule, its hit and false-arm rates, bets a night after it, games a leaf needs, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

## ✅ Wave 172, closed 2026-12-23 (landed as #878)

| Block | Result |
|---|---|
| 172.1 | Who pays: 2 of 190 cells hold on fit and judge, one group: small bettors in NHL totals, mostly buying overs, mostly in game. Makers as a whole did not collect. |
| 172.2 | Posting: undecided. About 2c better than taking when nothing else is known; picked off at the back of the line; settling it takes about 12,000 fills. |
| 172.3 | In-game overshoot: hypothesis closed, parked for R&D. Fade -1.46c, follow -2.56c on 4,266 jumps, 1,536 games. |
| 172.4 | 64 live tests sorted: 28 reach, 1 from history, 27 need our own rows, 8 to park. Waiting saves 4.0c in NBA and 0.3c in MLB from 6 h to start: spread, not price. |
| 172.5 | Only price, move, a few spread / total filters and the engine's fade arm can change an NBA bet today. Lineups, referees, rest and PAM cannot. |
| 172.6 | Fees rebuilt from Kalshi (280 series), one fee in `src/`, the order log fails loudly. No checked conclusion flips. |
| 172.7 | Memory cuts, lock lines, two traps fixed, MLB engine work landed. The evening gate is still projected to fail at 00Z-02Z when games are due. |
| 172.8 | Hygiene: 8 tests registered, 24 dead links fixed, guards added; ten ranked items for the window. |

## Needs your decision

**OPEN, needed by Monday 12-28 (the first look could open Tuesday 12-29, 2 AM PT): should H-POOLED-1 count hockey?** This frozen test asks whether betting our model against
the market pays on NFL spreads, NBA spreads and NHL puck lines, pooled. Its scorer reads a folder that NHL rows are never written to, so hockey counts for nothing today (GG-2169). No
result has been read. **A (recommended):** point the scorer at the hockey rows. The test's stated question, sample size and dates all assumed them. **B:** drop hockey by a dated
amendment; the test then covers two sports and finishes about two months later. The window changes nothing in a frozen test without a ruling; with no ruling, Look 1 is held.

Ruled 2026-12-22 14:25 PT (operator: "Proceed with recommendations for those tactical matters that require operating decisions"), as recommended:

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

