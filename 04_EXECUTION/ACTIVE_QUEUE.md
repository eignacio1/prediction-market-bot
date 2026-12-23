# Active queue — the only prompt file to read

> **Wave 174 is out (SW-12, 2026-12-23): six blocks below, 174.1-174.6. Wave 173 is landed (#886). One decision is waiting on Earl (stop the NBA and NHL map orders). Box memory NOT green.**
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
| **BREADTH** | 77 of 171 cells logging · 22 of 40 families · 5 of 5 bands; NHL player props cannot be priced (empty player list) | 174.5 ranks the 91 unbuilt by dollars and fixes NHL props | 174.5 is the first since 160 |
| **DEPTH** engines, factors | no factor flipped a leaf on a full season (173.1, 173.2, 173.6); MLB engine adds nothing to the price (173.3) | paused against the mid to Wave 180; next use is props (174.2, 174.5) | 173.1-173.3 |
| **DEPTH** PAM | tried as a split on 884 NBA games: no leaf | props, once 174.2 and 174.5 report | 173.1 |
| **DEPTH** Muse, qualitative | 35 files with no reader; five feeds now checked at intake | first new files 12-23; a reader by 175 or the job stops | 172 (intake) |
| **EXECUTION** | 15,078 demo orders, 515 filled (3.4%); over 2 h early 0.3% fill, inside 2 h 4.8% (box 12-23); posting saves 0.5c worst case (173.4) | 174.4 replays a resting seller in live NHL | 173.4 |
| **PROOF** | the serving map cannot be told from luck (173.7); refits arm nothing or lose | 174.1 asks once on 3,100 games, 174.2-174.4 test new buyers | 173 |
| **RUNNING** | 150 components off or not writing (box 12-23); 00Z low 185 MB on 12-23 | fresh evening read once 172.7 is deployed, then the six groups worth turning on | 172.7 |
| **Risk and sizing** | Kelly 0; same-game cut built, OFF; no per-game limit in C4 (GG-192) | one bet a game goes into the evidence gate (174.1) | 173.5 |
| **MLB** | engine closed against 2026 prices; refit arms nothing; three 2027 questions drafted | sized before March | 173.3 |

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

## ▶ NOW — WAVE 174 · SW-12 · six blocks, 174.1-174.6 (operator 12-23 08:21 PT: "Give me 5 to send in the next wave, with 1 hygiene check block that cleans up our project files to bring it completely up to date (6 blocks total)")

**What 174 is for: stop asking the headline price for money, and go where the buyer is a fan.** Wave 173 settled the old question. The serving map arms 113 leaves; a perfectly fair market would arm
124 by luck. Refit on a full season, NBA and MLB arm nothing, NHL and NFL lose on new games. Taking the asking price on a game line costs 1 to 5c in every sport we cover. More fitting of the
same prices cannot fix that. This wave asks the two questions left there once, on every game we own, and moves the rest to markets with a different buyer or a built-in ceiling.

- **174.1** puts all four sports in one tree with a dozen wide leaves: is there any bias in game lines, at any cost of entry? Then builds the evidence gate every later map must pass.
- **174.2** player scorers: in W173.2, NHL goal scorers hit 15.5% of the time at an 11.2c price. Real, or 139 lucky rows?
- **174.3** boards where only one thing can win (first touchdown, first goal, the title): the prices can add up to more than a dollar, but the board can never pay more than one.
- **174.4** the one pool Wave 172 found: small bettors buying NHL overs during the game. Can a resting order collect it, with nobody choosing who takes it?
- **174.5** the 91 unbuilt cells, ranked by dollars and by who is on the other side, and the broken one fixed: NHL player props.
- **174.6** hygiene: every project folder brought up to date.

**What Wave 173 taught, and where it went.** Luck arms 124 leaves: 174.1 uses the W173.7 rule and wide leaves only. A leaf needs about 1,100 games: every test here pools. Same-game bets lose together: at
most one bet a game wherever a night is counted. Posting saves 0.28c over waiting: 174.1 and 174.3 score resting prices as well as the touch. Demo orders placed more than 2 hours early fill 0.3% of the
time: no block uses demo fills. `volume_fp` leaks the result: never used to pick a market.

**Whole-project view, rows moved:** PROOF (174.1-174.4), BREADTH (174.5, due by Wave 175), EXECUTION (174.4), all scaffolding folders (174.6). **Left on purpose:** DEPTH engines (aiming them at the mid is
paused to Wave 180, and W173.3 found the MLB engine adds nothing to the price); RUNNING (evening memory is still under the gate); Muse readers (its first new files are checked 12-23 afternoon);
switching the serving map off (corrected 12-23: LEAF-MAP-FWD was read 12-05 and needs no orders; H-EXEC-4 reads the fills, see "Needs your decision").

**Audit:** run after sending (12-23, auditor back on): 174.4's detectable effect was three times too small (W141); 174.1 is wired to nothing, 174.2 cannot close the mid lead from a null at the touch.
**Already ours:** used: the four refits' saved rows (about 3,100 games), `bet_rules.py`, the who-pays accounting, the posted-price fill scorer, `slate_exposure.py`, the event stores, the series survey of
12-16. Not used, on purpose: the engines, PAM, Muse feeds, the box, demo fills (reasons above).

**Pillars:** PROOF (174.1, 174.2, 174.3, 174.4) · BREADTH (174.5) · PLUMBING (174.6). SW-12 goals 1, 1, 1, 1 and 4, 1.

**Dependencies:** none between blocks. Wave 173 is on main (#886).

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Expert sheet before any code. Challenger only, Kelly 0, no order, no install, no switch turned on, the serving map
is not edited. EXPLORATORY look-backs; a pre-registration is a DRAFT and the window freezes it.

**Seals.** 174.1-174.4 use only games before 2026-11-01, so no frozen forward population is touched. 174.5 reads live prices and volumes, no outcome.

**Shared pull rule (174.2, 174.3, 174.4 pull at the same time from one address).** One request at a time, 1.0 second between requests. On a 429, wait 5 seconds and double the gap for the next minute.
Append each response as it arrives so a restart resumes. Stop at the block's call cap and score what you have. Raw pulls stay out of git; commit the compact table the score needs, under 5 MB.

**API facts, tested 12-23 from the operator's Mac.** Base `https://api.elections.kalshi.com/trade-api/v2`, no login. Lists: `/historical/markets?series_ticker=S&limit=1000&cursor=`. Prices:
`/historical/markets/T/candlesticks?start_ts=&end_ts=&period_interval=60`, one call per market, fields `yes_bid.close`, `yes_ask.close`. Trades: `/historical/trades?ticker=T&limit=1000&cursor=`, fields
`yes_price_dollars`, `count_fp`, `taker_side`, `created_time`; the live `/markets/trades` returns nothing for old games. Finished boards on file: KXNFLFIRSTTD 406, KXNHLFIRSTGOAL 1,235, KXNFLWINMARGIN 122,
KXNBAWINMARGIN 107; KXNFLANYTD 285 games (2025), KXNFLTD 127 (2026); KXNBAFIRSTBASKET none.
**Start times:** the sport's own store (NHL_EVENTS `start_time_utc`; nflverse kickoff, US/Eastern). Never expected expiration minus 3 hours. Drop a game with no start and count it.

| Block | Owns |
|---|---|
| 174.1 | new `12_EXPLORATORY/one_tree/`, new `src/prediction_market_bot/decision_trees/evidence_gate.py` |
| 174.2 | new `12_EXPLORATORY/scorer_props/` |
| 174.3 | new `12_EXPLORATORY/exclusive_boards/` |
| 174.4 | new `12_EXPLORATORY/nhl_overs_maker/` |
| 174.5 | new `12_EXPLORATORY/breadth_by_dollars/`, `src/prediction_market_bot/nhl_engine/board_draws_v1.py`, `src/prediction_market_bot/nhl_engine/player_layer_v1.py` |
| 174.6 | every file under 00, 01, 06, 07, 08, 09, 10 and 11's index files, `README.md`, new `04_EXECUTION/HYGIENE_W174_6.md`; never `ACTIVE_QUEUE.md`, `CLAUDE.md`, `DOCTRINE.md` (proposes lines for the window) |

Shared: `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` and `12_EXPLORATORY/research_desk/theses.toml` (each testing block adds only its own DESK row, in BOTH files; a row in one file only fails CI).

---

### W174.1 — ONE TREE, FOUR SPORTS, A DOZEN LEAVES

```
W174.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. W173.7 showed a leaf needs about 1,100 games before a true 2c can be told from luck, and that splitting a few hundred games into 365 leaves arms 124 by chance. Ask the
question once, properly: pool every game we own into a few wide leaves. Is any game-line price wrong in a way that repeats, at the touch, at a resting price, or even at the mid?
EXPERT: an econometrician of market efficiency; would reject leaves chosen after seeing which ones paid, or four sports pooled without testing that they agree.
METHODS: M4 (false discovery), M5 (policy trees on logged prices), M1 (shrinkage), M10 (held-out replay). Work as the leading expert in market-efficiency testing.
Inputs:
- `12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz`, `12_EXPLORATORY/tree_refit_mlb/quotes.csv.gz`, `12_EXPLORATORY/tree_refit_nfl/nfl_rows.csv.gz`: prices and results. Repo read.
- NHL rows: not in git. Rebuild with `12_EXPLORATORY/tree_refit_nhl/rows.py` from the raw files saved in worktree `20261223T052246Z-w173-2-nhl-tree` on this Mac. Read only. If gone, run without NHL and say so.
- `12_EXPLORATORY/bet_selectivity/bet_rules.py` (the evidence rule) and `src/prediction_market_bot/quant/variance.py`, `inference.py`, `money.py`. Use them. Repo read.
- `12_EXPLORATORY/entry_policy/RESULT_W173_4.md`: what resting saved. Repo read. No pull from any site in this block.

Known limits: these rows were already scored once, sport by sport, in Wave 173, so this is a look-back and its survivors are only candidates for a forward test. The four files use different strikes, times
and column names: harmonise and count what is lost. Pitfall: `rows_w173_1.csv.gz` and `nfl_rows.csv.gz` carry factor columns; ignore them. `retro_route.py` is not used for fees. `leaf_map.json` is for
comparison only. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: about 3,100 games, detects 1.5c a contract on the largest leaves; expected 2c (the smallest advantage worth routing after costs).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M1 / M4 / M5 / M10; `12_EXPLORATORY/bet_selectivity/RESULT_W173_7.md`; the four RESULT_W173 files.

1. Expert sheet and SPEC first (~25 min), before any code. At most 12 leaves, named now: favoured price (50-65, 65-80, 80-92, 92-98c) by time (24 h, 6 h, last hour). Arms: ride, fade, follow. Alternate
   games into fit and judge by a seeded coin, balanced by sport.
2. One table (~35 min). Harmonise the four files. Report games, rows and drops per sport. Check that ten rows per sport match their source.
3. Is any price wrong? (~45 min). For each leaf and arm, three entry prices: the touch, the touch with W173.4's saving, and the mid with no fee. The mid column is the point: it says whether there is
   any bias at all, before cost. Test whether the sports agree before pooling them; if they do not, say which one stands apart.
4. The gate (~45 min). `evidence_gate.py`: given a leaf's games, mean and spread, the family's other leaves, and tonight's open bets, return allow or no bet, with the reason: false-discovery control at
   10%, minimum games, at most one bet a game. A pure function, wired to nothing, with tests on hand-built cases including the fair-market case.
5. What it means (~15 min). Which leaves pass, and one sentence for the operator on whether game lines are worth more effort at the asking price.

The bar: every leaf that passes the 10% rule on fit and stays above zero on judge is named; if none does, the hypothesis "a state-only rule on game lines pays a taker" is closed and parked for R&D, with
the smallest effect it could have missed.

Output: a new RESULT_W174_1.md, the pooled table, `evidence_gate.py` with tests, SPEC, one DESK row in both files.

Handoff (/session-end): games by sport, bias at the mid by leaf, what survives cost, whether the sports agree, the gate's behaviour on the serving map, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W174.2 — PLAYER SCORERS: ARE THEY TOO CHEAP?

```
W174.2 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. W173.2 found NHL goal-scorer contracts paying 15.5% of the time at an 11.2c mid, on 139 rows nobody was looking for. Scorer props are the most fan-driven single bets on the
board. Test the lead on a sample that can answer it, hockey and football together.
EXPERT: a pricing analyst for player props; would reject a player who did not dress counted as a loss, or a profit at a mid nobody would trade.
METHODS: M7 (longshot bias and who pays), M1 (calibration by price), M4 (one primary test). Work as the leading expert in scorer-market pricing.
Inputs:
- Kalshi lists and hourly candles for KXNHLGOAL (2025-26 season and October 2026), KXNFLANYTD (2025 season) and KXNFLTD (September-October 2026). Cap 3,600 calls at 1 a second, about 65 minutes.
- Market lists already saved by W173.2 in worktree `20261223T052246Z-w173-2-nhl-tree` on this Mac. Read only; exclude the goal rungs it already scored.
- NHL and NFL official start times and who played: `exp_output/NHL_EVENTS/` and nflverse weekly rosters and snap counts (free, no key).
- `12_EXPLORATORY/nhl_props_shape/RESULT_W164_4.md` and `12_EXPLORATORY/thin_fair_value/RESULT_W171_4.md`: what was already learned on these series. Repo read.
- `src/prediction_market_bot/quant/money.py` and `inference.py` in the same package. Repo read.

Known limits: a player who does not play settles by the market's own rule, not as a miss: read `rules_primary`, use the settled value, and report those rows apart. The W173.2 lead is excluded from this
sample, so it is a true replication. Spreads are wide in NHL goals (about 4.5c round trip in W108) and tight in KXNFLTD (under 1c). `kalshi_fees_w92.json` is the old, wrong table kept only for
frozen tests: never select it.

Power: 3,600 contracts over about 1,200 games, detects 1.5c a contract; expected 2c at the touch if the lead is real (4.3c at the mid, less half the spread and the fee).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M1 / M4 / M7; the wave header's API facts.

1. Expert sheet and SPEC first (~25 min), before any code or pull. Games drawn evenly by month, seed 1742. Three players a game drawn at random from those quoted 3 to 40c, never by volume or result. Quote:
   the last two-sided one at least 5 minutes before start and at most 1 hour old. Primary: buy YES at the touch, NHL and NFL pooled, held to settlement, after fees, 90% game-clustered.
2. Data (~70 min, the pull runs while you build). Alternate sports so a stopped pull stays balanced.
3. The look (~35 min). Primary once. Then by sport, by price (3-10, 10-20, 20-40c) and at three prices: touch, mid, and a bid one cent better than the best. Then the other side, buying NO.
4. Why (~25 min). Is the error in stars or in depth players, favourites or underdogs, first or last quote? Describe only.
5. What it means (~15 min). If it holds: contracts available at that price from a live book snapshot, dollars a night, and a DRAFT forward test with its sample and end date.

The bar: the pooled YES number clear of zero at the touch. If it is positive at the mid but not at the touch, say so: that is a lead for resting orders only.

Output: a new RESULT_W174_2.md, code, compact table, SPEC, one DESK row in both files.

Handoff (/session-end): the primary number, by sport and price, how did-not-play rows were treated, dollars a night, calls used, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W174.3 — ONLY ONE CAN WIN: BOARDS THAT ADD UP TO MORE THAN A DOLLAR

```
W174.3 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. On a first-touchdown board exactly one line can pay, so the true prices add to at most $1. On 12-23 the asks on three such boards added to $1.18, $1.24 and $1.39, and on one the bids
alone added to $1.09. Whoever sells the whole board holds a payout that cannot exceed $1. No forecast is needed, and luck hardly matters. Does a seller collect it?
EXPERT: a bookmaker who prices exclusive-outcome boards; would reject a board that left out "no scorer" or an unlisted player, or a sale assumed at a price nobody paid.
METHODS: M7 (overround and longshot bias), M3 (who trades, and at what price), M6 (joint outcomes of one board), M4. Work as the leading expert in exclusive-outcome markets.
Inputs:
- Kalshi lists, hourly candles and trades for KXNFLFIRSTTD and KXNHLFIRSTGOAL, before 2026-11-01. Cap 3,600 calls at 1 a second, about 65 minutes. A board is about 22 to 27 calls.
- Live snapshot, no outcome: KXSB, KXNBA, KXNHL, KXMLB, the conference and award series, KXNFLWINMARGIN, KXNBAWINMARGIN. About 60 calls.
- `12_EXPLORATORY/who_pays/score.py` (both sides of every print) and `src/prediction_market_bot/quant/money.py`. Repo read.
- `12_EXPLORATORY/quant_w108_props/RESULT.md`: the spread and fee it measured on these series. Repo read.

Known limits: Kalshi flags the first-scorer boards `mutually_exclusive` = False: read the rules and prove from settled boards that at most one line paid, before anything else. The fee is charged on every leg, so a
22-leg sale pays about 5 to 6c in fees as a taker: that can eat the whole surplus. A seller of every line locks up capital on each. `score.py` reads W172.1's own files: reuse its accounting, not its paths.
One settled board read on 12-23 (Pittsburgh-Tampa Bay, October) showed bids adding to only $0.78 and asks to $1.08. `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: 140 boards, detects 1c a dollar of board; expected 5c for a seller at the ask, 0c or less for a seller at the bid.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M3 / M4 / M6 / M7; the wave header's API facts.

1. Expert sheet and SPEC first (~25 min), before any code or pull. Boards drawn by seed 1743, 70 NFL and 70 NHL, evenly by month; half fit, half judge. Primary: net per board for a seller filled only by real
   prints before the game starts, after fees, as a share of the dollars sold.
2. Is it really exclusive? (~20 min). On settled boards, how often did exactly one line pay, none, or more than one? Which lines (defence, "none") carry the rest?
3. The sums (~45 min, the pull runs alongside). Bids and asks added across the board at 6 h, 2 h and the last quote. How often do bids alone beat $1 plus every fee? That is a sale with no risk: list each
   one with its size and dollars.
4. Who overpays (~45 min). From the prints: what buyers of YES paid against what the board returned, by price and by time. Is it the longshots, the stars, or all of it? What share could a resting seller
   have had, best and worst place in line?
5. The season boards (~20 min). For title, conference and award boards open now: bids and asks added up, contracts at the touch, months to settlement, and what holding cash that long costs at 4% a year.
   Describe only.

The bar: the seller's net per dollar on judge boards, clear of zero under the worst place in line, and the dollars a night it is worth.

Output: a new RESULT_W174_3.md with one plain table for the operator, code, compact tables, SPEC, one DESK row in both files.

Handoff (/session-end): exclusivity proven or not, the sums, risk-free sales found and their dollars, the seller's net at both bounds, the season boards, calls used, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W174.4 — CAN A RESTING ORDER COLLECT FROM THE LAST-GOAL BETTOR?

```
W174.4 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goals 1 and 4. W172.1 found one pool: during NHL games, small bettors buying overs lost about $6,600 a night to whoever sold to them. W173.2 showed you cannot take it before the game.
The question left is the only one that pays: does a seller who rests an offer, and cannot choose who takes it, keep any of it after the goals he gets run over by?
EXPERT: a market maker in live sports; would reject a fill counted after a goal the seller had already seen, or an average that hides the one night that loses everything.
METHODS: M3 (markouts, queue bounds, adverse selection), M7 (who pays), M8 (tail loss), M4. Work as the leading expert in live-sports market making.
Inputs:
- Kalshi trades and one-minute candles for KXNHLTOTAL, 2025-26 season and October 2026. Cap 3,600 calls at 1 a second, about 65 minutes. Two to four calls a market.
- `exp_output/NHL_EVENTS/`: goal times and official starts. Repo or store read.
- `12_EXPLORATORY/who_pays/games.parquet`: the 85 games W172.1 used. EXCLUDE them: this is the replication. Repo read.
- `12_EXPLORATORY/posted_price/score.py` (best and worst place in line) and `src/prediction_market_bot/quant/money.py`. Repo read.

Known limits: W172.1's own warning: NHL totals as a whole paid makers +0.6c with an interval from -5.0 to +5.7, and its 0-10c cell had many small wins and rare large losses, which a t-test flatters. Goal
times in the store are game-clock times: state how you map them to the wall clock and the error. A real seller sees a goal seconds late: use a 10-second and a 60-second reaction and report both. Nothing here
is execution evidence (GG-527). `kalshi_fees_w92.json` is the old, wrong table kept only for frozen tests: never select it.

Power: 300 games, detects 1.2c a contract in the 2-15c range; expected 2c (W172.1's judge number was 2.9c, 0.8c when every game counts equally).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M3 / M4 / M7 / M8; `12_EXPLORATORY/who_pays/RESULT_W172_1.md`; `12_EXPLORATORY/posted_price/RESULT_W172_2.md`.

1. Expert sheet and SPEC first (~25 min), before any code or pull. One quoting rule, fixed now: rest a sale of YES at the best ask on over strikes priced 2 to 15c while the game is live; pull it for one
   minute after every goal; hold fills to settlement. Games by seed 1744, evenly by month, half fit, half judge.
2. Data (~70 min, the pull runs while you build). Two over strikes a game nearest 5c and 12c at each period start, never by volume.
3. The replay (~50 min). Net per contract and per night, worst and best place in line, both reaction times. The test must suit many small wins and rare big losses: use a method that is valid for
   that shape, not a plain t-test, and say which.
4. Where it comes from (~25 min). By period, score gap and price. What share of fills came within 60 seconds of a goal, and what did those lose?
5. The bad night (~15 min). At $5 of risk a game: the usual night, the worst 1 in 20, the worst seen, and what stops it.

The bar: net above zero on judge under the WORST place in line and the 60-second reaction. If it passes only at the best place in line, it is a lead for a forward demo quote, and the window decides.

Output: a new RESULT_W174_4.md, code, compact table, SPEC, one DESK row in both files.

Handoff (/session-end): net at both bounds and both reactions, dollars a night, the bad night, fills after goals, calls used, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W174.5 — THE UNBUILT BOARD, RANKED BY DOLLARS

```
W174.5 - BREADTH - MODEL: Sonnet - ~3 h
PURPOSE: BREADTH — B1 and B4. 91 of 171 registered cells are not built, and the order to build them has been by sport and habit. Wave 173 says game lines pay nobody at the asking price, so the order should
follow dollars and who is on the other side. Rank them, then fix the one family that looks built and is not: NHL player props.
EXPERT: a head of product at a sports exchange; would reject a ranking by contract count when the contracts cost 2 cents, or a "built" cell that never produces a row.
METHODS: M7 (who pays), M2 (player models), M9 (point-in-time data), M14 (what reads it). Work as the leading expert in sports market structure.
Inputs:
- Kalshi public API, live: `/series?category=Sports` (1,117 series match our leagues) and `/events?series_ticker=S&status=open&with_nested_markets=true`. Cap 900 calls at 1 a second, about 15 minutes.
- `src/prediction_market_bot/c5_execution/market_type_registry.py`: the 171 cells. `12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.md`: what our engines can price. Repo read.
- `12_EXPLORATORY/who_pays/RESULT_W172_1.md` (who loses, by family) and `src/prediction_market_bot/quant/money.py`. Repo read.
- `src/prediction_market_bot/nhl_engine/board_draws_v1.py` line 191 (`players={}`) and `player_layer_v1.py` in the same package, which no runner names. These two you edit.

Known limits: NHL has no games 12-24 to 12-26, so its live volume must come from settled October games in the survey or a dated snapshot; say which. Volume includes in-game trading, so report pre-game and
in-game apart where trades allow. The box's evening memory is under the gate: anything built stays OFF and states its memory cost.
The NHL joint draws have the wrong sign for home and away goals (GG-2155): price each player prop alone, not combinations, and say so. `player_layer_v1.py` says Kalshi's player-goal rule was never read: read
`rules_primary` for own goals, shootouts and scratches first. `market_type_registry.py` is read for the cell list only; GG-187 (T2's edge formula) does not bear on it. `kalshi_fees_w92.json` is the old, wrong table: never select it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", Toolbox, M2 / M7 / M9 / M14; `04_EXECUTION/HYGIENE_W172_8.md` item 7; `12_EXPLORATORY/nhl_props_shape/RESULT_W164_4.md`.

1. Expert sheet and a one-page plan first (~20 min), before any code.
2. The ranking (~60 min). One row per Kalshi family in our four leagues: dollars traded a day (price times contracts), open boards, spread, fee, who the buyer probably is, whether an engine can price it, whether
   it is exclusive (only one can win), and the registered cells it would light. Then families Kalshi trades that our registry does not even list.
3. The order (~25 min). Top ten to build next, with the reason and the hours each needs. Say which of the 91 should be dropped from the plan and why; the window decides.
4. The fix (~70 min). Connect the player layer to the NHL board draws so goals, points, assists, shots and saves get a price. Point-in-time inputs only; a missing player is counted, never invented. Behind a
   default-OFF switch, byte-identical while off (test). Dry run on five finished October games: rows produced, prices against the closing mid, peak memory.

The bar: a ranked table the window can plan Waves 175 to 181 from, and NHL player rows that exist in a dry run where today there are none.

Output: a new BREADTH_W174_5.md, the ranking as a CSV, the fix with tests. No DESK row: nothing is tested against results.

Handoff (/session-end): the top ten, cells to drop, families missing from the registry, NHL rows before and after, peak memory, switch name and state, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

### W174.6 — HYGIENE: EVERY FOLDER UP TO DATE

```
W174.6 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING — operator 12-23: "1 hygiene check block that cleans up our project files to bring it completely up to date". Seven scaffolding folders have not kept up with the project: validation, security
and integration were last touched on 10-19 and the governance folder on 11-18. A new reader, or an auditor, should be able to open any folder and read what is true today.
EXPERT: a records and controls auditor; would reject a date refreshed on a page nobody checked, or a file removed without a trace.
METHODS: M11 (governance records), M10 (reproducibility), M13 (security of a public repo), M14 (contracts and pointers). Work as the leading expert in project controls.
Inputs:
- `00_ADMIN/`, `01_SPEC/`, `06_CODE_EXECUTION_REPRODUCIBILITY/`, `07_TEST_VALIDATION_EVIDENCE/`, `08_MODEL_RISK_GOVERNANCE/`, `09_SECURITY_PRIVACY_COMPLIANCE/`, `09_INTEGRATION_PATCHES/`, `10_INFRA_OPERATIONS/`: about 127 files.
- `04_EXECUTION/HYGIENE_W172_8.md`: what was fixed on 12-22 and what was left. Do not redo it. Repo read.
- `README.md`, `11_MEMORY_HANDOFF/MEMORY_BANK.md`, `04_EXECUTION/PLAN.md`, `04_EXECUTION/TODO_NEXT.md`.
- The main project folder on this Mac: 72 files git does not track (old queue copies in "Claude outputs" and strays). Look, list, do not commit.

Known limits: DOCTRINE.md and CLAUDE.md win over every page here. ADRs are immutable: propose a superseding one, never edit. Archived files keep their text. Frozen pre-registrations and their scorers are not
touched, not even a typo. Nothing is deleted: "Don't fucking delete anything that's important". Never run git clean, gc or worktree prune on this Mac.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY "How a block uses it", M10 / M11 / M13 / M14; DOCTRINE.md; `03_DECISIONS/GOVERNANCE_GAP_LOG.md` (open entries only).

1. Expert sheet and an inventory first (~30 min), committed before any edit: every file in those folders, one line each: true today, wrong (what), superseded (by what), or history.
2. Bring them up to date (~75 min). Fix what is wrong from code or a dated source, never from memory. Superseded pages get a one-line banner at the top naming what replaced them. Every page you checked gets
   "Last reviewed: 2026-12-23"; a page you did not check keeps its old date.
3. The two that matter most before real money (~30 min): `08_MODEL_RISK_GOVERNANCE/G6_GATE_CHECKLIST.md` and `MODEL_CARD.md` in the same folder. Each line: met, not met, or not applicable, with evidence. Then the security folder
   against the repo as it is: public, with a deploy path to a trading box. List every workflow without a `permissions:` block. Findings, not fixes, for anything touching secrets or deploy.
4. One front door (~20 min). `README.md` and the MEMORY_BANK index: a stranger reaches the doctrine, the queue, the hypotheses, the results of Waves 171 to 173 and the gaps in one click each.
5. Loose ends (~20 min). The two switches nobody reads (`PM_LEAF_MAP_NEXT`, `PM_SLATE_COVERAGE`): remove the names or mark them dead, with a test. A PROPOSED ADR that settles "closes the FADE arm" (ADR-0078
   item 2) the way DOCTRINE says it. The untracked Mac files: move exact copies and older versions of tracked files into one dated folder inside "Claude outputs"; list the rest for the operator.

The bar: every file in those folders is in the inventory with a verdict, zero are known wrong and unmarked, and prepush is CLEAN.

Output: a new HYGIENE_W174_6.md with the inventory, before and after counts, and at most ten items for the window, ranked by what they cost us.

Handoff (/session-end): files checked, fixed, bannered and left, G6 lines met and not met, security findings, files moved on the Mac, what was not verified, and the LIBRARY: line.
END OF BLOCK
```

## ✅ Wave 173, closed 2026-12-23 (landed as #886; 173.4 as #879)

| Block | Result |
|---|---|
| 173.1 | NBA refit on 884 games arms nothing; 0 bets on 421 new games. No factor flipped a leaf. Serving map on the same games: -0.1c. |
| 173.2 | Taking the other side of cheap NHL overs before the game: -3.3c [-6.2, -0.8], hypothesis closed, parked for R&D. NHL refit -3.2c, not better than serving. Lead: goal scorers hit 15.5% at an 11.2c mid (139 rows). |
| 173.3 | MLB engine adds nothing to the price: its side made -2.5c [-5.0, -0.1] on 729 games. MLB refit arms nothing. |
| 173.4 | Post, then take: saves 0.50c in the worst place in line, about a quarter of the cost of entry. |
| 173.5 | 462 bets a night act like 81; a 1-in-100 night is 1.68 times worse than sizing assumes. Switch `PM_SAME_GAME_DRAWS` built, OFF. |
| 173.6 | The map on 2025 football: claimed +3.2c, made -1.8c [-3.3, -0.3] on 284 games. Totals -3.6c, spreads +0.4c. The refit did no better. |
| 173.7 | **A fair market would arm 124 leaves by luck; the map arms 113.** None passes 10% false-discovery control. A leaf needs about 1,100 games. |

## Needs your decision

> **Ruled 2026-12-23 09:12 PT: "Yes count hockey."** H-POOLED-1 Amendment 1, written before any look (GG-2169). Look 1 READ 2026-12-23 (due since 12-22 10:00Z once hockey counted, Amendment 1): -0.0435 net per contract [-0.0866, -0.0014], 118 games, z -1.70 against 4.23, not crossed, UNDECIDED, the test continues; Look 2 at 235 games (`looks/LOOK_1.json`).

**OPEN 12-23: stop demo orders from the leaf map in NBA and NHL, and park H-EXEC-4?** Recommended: yes to both. The map was judged 12-05: one leaf passed (NFL); NHL pooled -2.65c [-4.46, -0.90], NBA -1.14c
[-2.54, +0.20]. Its rule sends the rest to no bet. H-EXEC-4 needs 310 fills in its lead window and had 98 at Look 3 (12-17). Switch `PM_MAP_ORDERS_OFF`, built, OFF. Shadow rows and H-POOLED-1 are unaffected.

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

