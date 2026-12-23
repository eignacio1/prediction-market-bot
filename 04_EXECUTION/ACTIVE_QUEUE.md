# Active queue — the only prompt file to read

> **Wave 172 is out (SW-12, 2026-12-23 UTC): eight blocks below, 172.1-172.8, and one fee addendum. Wave 171 is landed (#869). No decision is waiting on Earl. Box memory NOT green.**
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

| Part of the project | Now (12-23) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 77 of 171 cells logging · 22 of 40 families · 5 of 5 bands | rank the 91 by 172.1's pools, build from the top; **was missing from SW-12's goals** | 159-160 (12-16) |
| **DEPTH** engines, factors | applied: NFL 18 of 27, NBA 11 of 17, NHL 8 of 12, MLB 0 | wire what 172.5 shows can move a bet; main-line work paused to Wave 180 | 171 (pooled test, no split added) |
| **DEPTH** PAM | tested pooled: no gain shown; no route changed | give it a decision it can change, props first, before more records | 171.5 |
| **DEPTH** Muse, qualitative | 35 files with no reader · 0 qualitative factors in any model | a reader for each job we pay for, or the job stops | intake only, 12-22 |
| **EXECUTION** | fills 6.5%, +4.9c a filled contract, 451 settled orders (box, 12-03: stale) | fresh read this week; 172.2 | none since 12-03 |
| **PROOF** | 64 live tests, 8 cannot reach their n | 172.4 | 171.1 |
| **RUNNING** | 150 components off or not writing | memory first, then the six groups worth turning on; **was only half in the goals** | 171.3 |
| **Risk and sizing** | Kelly 0; correlated exposure across a slate not measured (B-184) | needed before any real-money page: Confirm phase; **was missing** | none in SW-12 |
| **MLB** | engine built, 0 factors applied, idle to March | questions pre-tested on 2026 history; factor work in the Test phase | none in SW-12 |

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
first five waves. **Early handoff:** a logged mistake repeats, or the operator makes the same strategic catch twice.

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
| Wave 171 | #869 merged 12-23 02:20Z; #864-#868 closed | GitHub REST 12-23 |
| Wave 170 | #863 merged 21:20Z (before 12-23T00:00Z); #856-#862 closed or merged | GitHub REST 12-22 |
| Highest GG / ADR / EXP | GG-2168 · ADR-0079 · EXP-047 (never pre-assigned here) | SW-11 handoff 12-22 |
| Gap log | **88 OPEN** | land-wave check 12-23 02Z |
| Registry | **171 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 91 not built** | registry code 12-22 |
| Box code | HEAD = origin/main | `deploy_truth_read` 20261222T051520Z |
| Capital | **$0 real.** Kelly 0 on every live band; flat demo stakes only | code 12-22 |
| Open PRs | #824 (W165.4) · #800 (W160.3) · #686 (parked draft) | GitHub REST 12-22 |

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
| Box memory | NOT green: 216 / 167 / 220 MB at 00Z / 01Z / 02Z against 280 | box 20261222T045740Z |
| Disk | 77%, +0.5 points a day, **90% in 26 days** | box 20261222T053352Z |

### The five look dates that had passed

| Look | What happened |
|---|---|
| E03, E04 (NFL cells) | Scored by the box, never read. Read today, above. |
| E07, E08 (NBA engines) | Never missed. The registry carried a superseded date; the frozen pre-registrations say 01-31 and 04-20. Corrected. |
| H-INPLAY-NFL-1 | **Dead recorder.** Blind since ESPN blocked the box on 12-04 (GG-2037). It cannot reach 40 games this season. |

---

## ▶ NOW — WAVE 172 · SW-12 · eight blocks, 172.1-172.8 (operator 12-22 18:03 PT: "Once you've answered - give me the next wave, send 5")

**What 172 is for.** Stop asking whether we predict better and find out who overpays. Kalshi's free history holds every trade with the side that
crossed the spread, and one-minute quotes, back to April 2025. Checked from the operator's Mac 12-23 02:10Z: at least 4,000 MLB, 1,605 NBA and
1,826 NHL game-winner events. Questions that need only market data do not have to wait for this winter's games.

- **172.1** measures which bettors lose money, where, and how much of it there is.
- **172.2** tests whether posting a price would have collected any of it, on real trades instead of 20-minute snapshots.
- **172.3** tests whether prices overshoot after sudden in-game moves. Only pre-game moves were ever tested.
- **172.4** sorts all 64 live tests and answers what history can answer now, starting with late entry.
- **172.5** finds which inputs can change a bet at all, and builds the missing wire on one NBA path.
- **172.6 and 172.7** were added 12-22 18:36 PT (operator: "Send me 2 more blocks for this wave -- let's close out the residuals so the next wave can run
  clean on execution"): the fee table and order log, then box memory and the stranded MLB engine PR.

**Pillars:** PROOF (172.1, 172.3, 172.4) · EXECUTION (172.2) · DEPTH (172.5) · EXECUTION (172.6) · PLUMBING (172.7, the one allowed; 172.8, asked for by the operator 19:02 PT).

**Dependencies:** none. Wave 171 is on main (#869). No block needs the box to finish or another block's result.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Challenger only, Kelly 0, no order, no install, no switch
turned on. Results are EXPLORATORY look-backs. A new pre-registration is a DRAFT; the window freezes it.

**Shared pull rule (172.1-172.4 pull at the same time from one address).** One request at a time, 1.2 seconds between requests, about 3 calls per
second across all four. On a 429, wait 5 seconds and double the gap for the next minute. Append each response as it arrives so a restart resumes.
Stop at the block's call cap and score what you have. Raw pulls stay out of git; commit the compact table the score needs, under 5 MB.

**API facts, read 12-23.** Base `https://api.elections.kalshi.com/trade-api/v2`, no login. Settled on or after 2026-11-02: `/markets?series_ticker=S&status=settled`,
`/series/S/markets/T/candlesticks`, `/markets/trades?ticker=T`. Settled before: `/historical/markets?series_ticker=S`,
`/historical/markets/T/candlesticks`, `/historical/trades?ticker=T`. `limit=1000`, `cursor`, `min_ts` / `max_ts`. The two sets name fields
differently: live candles use `yes_bid.close_dollars` and `volume_fp`, historical use `yes_bid.close` and `volume`. A trade carries `taker_side`,
`yes_price_dollars`, `count_fp`, `created_time`. NBA, NFL and NHL start = `expected_expiration_time` minus 3 hours; MLB start is in the ticker,
Eastern time. Check that rule against `start_ts` in `12_EXPLORATORY/market_calibration/rows.parquet` before using it.

| Block | Owns |
|---|---|
| 172.1 | new `12_EXPLORATORY/who_pays/` |
| 172.2 | new `12_EXPLORATORY/posted_price/` |
| 172.3 | new `12_EXPLORATORY/inplay_overshoot/` |
| 172.4 | new `12_EXPLORATORY/evidence_budget/` |
| 172.6 | `src/prediction_market_bot/quant/money.py`, `kalshi_fees.json` and `costs.py` beside it, the inlined fee sites, new `scripts/refresh_kalshi_fees.py`, `demo_fill_policy.py`, `kalshi_client.py`, `scripts/d6_trace_read.py`, new `12_EXPLORATORY/fees_exact/RESULT_W172_6.md` |
| 172.7 | the shadow runners it slims, `src/prediction_market_bot/nba_engine/` live arms, `scripts/web_dashboard.py` (memory only), `deploy/cron.conf`, `scripts/nfl_inplay_install.py`, `silent_arms.py`, `src/prediction_market_bot/mlb_engine/`, `src/prediction_market_bot/board_draws/adapters.py` |
| 172.8 | new `04_EXECUTION/HYGIENE_W172_8.md`, the 11 stale doctrine files, `04_EXECUTION/LOOK_DAY.md`, `04_EXECUTION/TODO_NEXT.md`, registry rows for the 8 unregistered files, new guards |
| 172.5 | new `12_EXPLORATORY/route_ablation/`, new `scripts/path_trace.py`, new `tests/test_w172_5_path_trace.py` |

Shared: `scripts/box_tasks.py` (172.5 only); `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` and `12_EXPLORATORY/research_desk/theses.toml` (each block
adds only its own DESK row, in BOTH files; a test fails if they disagree).

---

### W172.1 — WHO LOSES MONEY ON KALSHI, AND HOW MUCH?

```
W172.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. Every trade has a taker who crossed the spread and a maker who was paid to wait. Settle every trade and find where
takers lose more than the maker's fee. That is the pool of money a price-setter could collect without out-predicting anyone.
METHODS: M7 (who is on the other side and why), M3 (taker and maker accounting), M4 (BH, game clusters). Work as the leading expert in retail order flow.
Inputs:
- Kalshi public trades and settled markets, endpoints in the wave header. Cap 2,900 calls at 1.2 s, about 60 minutes.
- `12_EXPLORATORY/market_calibration/seal.py` (sealed(series, start): excludes H-POOLED-1's spread games) and `builder.py` beside it. Repo read.
- `src/prediction_market_bot/quant/money.py` `fee(series, price, contracts, side)`. Repo read.

Known limits: (added after sending, covered by the fee addendum) `kalshi_fees.json` is out of date and GG-2167 is open; use the addendum's fees.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M4 / M7; `12_EXPLORATORY/market_calibration/RESULT_W170_1.md` (it priced mids, not who traded; do not
repeat it); the pull rule and API facts in the wave header.

1. SPEC first (~15 min). Commit a new `12_EXPLORATORY/who_pays/SPEC.md` before any outcome is joined: cells, split, measures, bar. Fit on games before
   2026-11-06; judge on games from 11-06 to 12-22, one look. Apply today's fees to every trade: the question is what the pool is worth now.
2. Sample (~65 min, the pull runs while you write step 3). Sample games, not markets, seed 172, then every sampled market's trades.
   - Families: game winner, total, team total, player points / rebounds / threes / touchdowns, NHL goals, MLB hits. NBA, NFL, NHL, MLB.
   - Game winners print 10,000+ trades a game: take the last 3 hours before start plus five random 5-minute in-game slices, and weight back.
   - Print calls, games and prints per family every 200 calls. Aim for 60+ judge games in each NBA and NHL family.
3. Account for every print (~40 min). Taker net = settlement value of the side taken - price paid - taker fee. Maker net = the other side - maker fee.
   Settle `scalar` results at `settlement_value_dollars`; never drop them. Check: taker gross + maker gross = 0 on every print.
4. The map (~45 min). Net per contract, dollars per game and share of volume, 90% game-clustered intervals, by: family; price bucket; YES or NO taken;
   favourite or longshot; print size (under $10, $10-100, $100-1,000, over $1,000); over 6 h, 0-6 h, in game. BH at q 0.10 across all cells.
5. Name the payer (~15 min). For the five largest pools that hold on the judge set: who is this, why do they keep doing it, what would make it stop,
   and how many dollars a night. State plainly that a pool is what ALL makers earned together, not what we would have earned.

The bar: a pool counts only if maker net is above zero on fit AND on judge, with the judge interval clear of zero after BH. If none does, say so first.

Output: `12_EXPLORATORY/who_pays/RESULT_W172_1.md` with the ranked table, code and SPEC beside it, one DESK row (doctrine and theses.toml).

Handoff (/session-end): the ranked pools with n games, cents and dollars per night; pools that held on fit and failed on judge; calls used; what was
not verified.
END OF BLOCK
```

### W172.2 — IF WE POSTED A PRICE, WOULD ANYONE GOOD TRADE WITH US?

```
W172.2 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — SW-12 goal 4. Posting instead of crossing saves the spread and most of the fee, but the trades you get may be the ones you do not
want. Replay a posted price against real trades, with a best case and a worst case for our place in line.
METHODS: M3 (adverse selection, queue position, markouts), M5 (replay of a policy not run), M4. Work as the leading expert in market making.
Inputs:
- Kalshi one-minute candles and trades, endpoints in the wave header. Cap 2,900 calls at 1.2 s, about 60 minutes (two calls a market).
- `src/prediction_market_bot/quant/money.py` `fee(series, price, contracts, side="maker")`. Repo read.
- `12_EXPLORATORY/market_calibration/seal.py`. Repo read.

Known limits: (added after sending, covered by the fee addendum) `kalshi_fees.json` is out of date and GG-2167 is open; use the addendum's fees.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M5; `12_EXPLORATORY/edge_location/h4_execution/RESULT.md` (H-EDGE-4 tested quoting on snapshots 19-30
minutes apart and says trades between them and queue position were not tested: that is this block); the pull rule and API facts in the wave header.

1. SPEC first (~15 min). Commit a new `12_EXPLORATORY/posted_price/SPEC.md` before scoring. Fit on games before 2026-11-06, judge on 11-06 to 12-22, one look.
   Policies, fixed now: join the best bid, or improve it by 1c when the spread is 3c or more; both YES and NO sides; posted at 6 h, 2 h and 30 min
   before start; cancelled after 30 minutes or at start. One contract.
2. Pull (~65 min, in the background). About 1,400 markets sampled by game, seed 1722: NBA and NHL winner, total, team total and points; NFL total and team
   total; MLB total and team total from history. Only markets with a two-sided quote at posting time.
3. Fills with bounds (~45 min). For a posted bid at price b, using prints where the taker sold into bids:
   - best case: filled at the first such print at b or lower;
   - worst case: filled only when a print goes below b, so everyone ahead of us was served first.
   Report both, always side by side. If they disagree on the sign, the answer is "undecided", not the average.
4. What the fills were worth (~40 min). Per filled contract: net held to settlement; price move 1, 5 and 30 minutes after the fill; the same for posts that
   did not fill. Filled minus unfilled is the cost of being picked off. By family, side, hours to start and spread; 90% game-clustered; BH q 0.10.
5. Against taking (~15 min). The same side at the same minute, taken at the touch with the taker fee. Is posting better, and by how much, after counting
   the good trades it missed?

The bar: a policy survives only if WORST-case net per fill is above zero on fit and on judge, with the judge interval clear of zero after BH.

Output: `12_EXPLORATORY/posted_price/RESULT_W172_2.md`, first line one of: survives (which), undecided (what would settle it), or hypothesis closed (id,
parked for R&D). Code and SPEC beside it; one DESK row (doctrine and theses.toml).

Handoff (/session-end): both bounds per family, fill rate, cost of being picked off, posting against taking, contracts a night, what was not verified.
END OF BLOCK
```

### W172.3 — DO PRICES OVERSHOOT WHEN SOMETHING HAPPENS IN THE GAME?

```
W172.3 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 1. A goal or a run makes bettors rush. If they push the price too far, the fade pays without any engine. Pre-game moves were
tested and are a random walk (W90.3). In-game moves never were, and there are thousands of finished games to test them on.
METHODS: M7 (overreaction), M1 (calibration after a move), M4 (one pooled primary test, BH on the rest). Work as the leading expert in event studies.
Inputs:
- Kalshi one-minute candles for game-winner markets, endpoints in the wave header. One market per game, one call. Cap 2,800 calls at 1.2 s, about 60 minutes.
- `src/prediction_market_bot/quant/money.py` `fee`. Repo read.

Known limits: (added after sending, covered by the fee addendum) `kalshi_fees.json` is out of date and GG-2167 is open; use the addendum's fees.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M1 / M4 / M7; `12_EXPLORATORY/momentum_j/results_W90.md`; the EXP-NHLINPLAY-003 row in HYPOTHESIS_DOCTRINE (a
forward test with no rows yet; do not touch it); the pull rule and API facts in the wave header.

1. SPEC first (~20 min). Commit a new `12_EXPLORATORY/inplay_overshoot/SPEC.md` before any settlement is joined.
   - A jump: the mid moves 8c or more within 3 minutes, after start, mid between 5c and 95c before and after. First three jumps a game, 10 minutes apart.
   - Entry: the touch at the close of the NEXT full minute after the jump. A candle is a minute wide, so this never trades on the jump minute itself.
   - Primary, one test: fade every jump, all sports pooled, held to settlement, net of spread and taker fee. Its mirror, follow every jump, beside it.
   - Fit: MLB, NBA and NHL games before 2026-07-01. Judge: all games after, one look.
2. Pull (~65 min, in the background). Game winner, first market of each event, seed 1723: all current-season NBA, NHL and NFL games, then MLB 2026 and the
   2025-26 NBA and NHL seasons at random until the cap. Print games by sport every 200 calls.
3. The pooled answer (~35 min). Net per contract for fade and for follow, game-clustered 90% intervals, games and jumps. State the smallest effect the test
   could have seen. Then the plain check: after a jump to price p, how often does that side win?
4. Where it lives (~40 min). By sport, jump size (8-12c, 12-20c, 20c+), toward the favourite or the underdog, quarter of the game, spread at entry. Also net
   if closed 10 and 30 minutes later instead of held, paying the spread twice. Choose on fit, judge once, BH q 0.10.
5. Could we have done it (~20 min)? For anything that survives: seconds between the jump and our entry, contracts traded in that minute, and whether one
   more minute of delay kills it.

The bar: fade or follow survives only if judge net at the touch is above zero with its interval clear of zero, and it still stands one minute later.

Output: `12_EXPLORATORY/inplay_overshoot/RESULT_W172_3.md` with the pooled answer in the first line, code and SPEC beside it, one DESK row (doctrine and
theses.toml).

Handoff (/session-end): pooled fade and follow with n games and detectable effect, surviving cells, the delay check, games by sport, what was not verified.
END OF BLOCK
```

### W172.4 — WHICH OF OUR 64 TESTS CAN HISTORY ANSWER TODAY?

```
W172.4 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — SW-12 goal 2. We run 64 live tests, 8 cannot reach their sample this season, and most wait on games that have not been played. Sort them
all, and answer what the free history can answer now. Start with late entry, whose first forward look is 2027-01-05.
METHODS: M4 (power, sequential looks), M5 (paired policy comparison), M3 (spread by hours to start). Work as the leading expert in experimental design.
Inputs:
- `scripts/forward_look_ledger.py --json` (64 rows with need, sport and projection) and `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md`. Repo read.
- `12_EXPLORATORY/desk_confirm/PREREG_H-DESK-LATE-1.md`, `PREREG_H-DESK-LATE-MLB-1.md` and `PREREG_H-DESK-MID-1.md` in the same folder. Repo read.
- Kalshi hourly candles (`period_interval=60`) for NBA and MLB team totals, endpoints in the wave header. Cap 2,000 calls at 1.2 s, about 45 minutes.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M4 / M5; the frozen-test list in HYPOTHESIS_DOCTRINE; the pull rule and API facts in the wave header.

1. SPEC (~10 min). Commit a new `12_EXPLORATORY/evidence_budget/SPEC.md`: the sorting rule in step 2 and the late-entry measure in step 3, before any number.
2. Sort all 64 (~55 min). One row each in the new `12_EXPLORATORY/evidence_budget/BUDGET.md`: what it decides, games needed, games it will have by season end,
   the smallest effect it can see, and one call:
   - REACHES (date);
   - HISTORY (market data alone answers it; name the series and seasons that exist);
   - NEEDS OUR ROWS (it scores our own forecast or routing, so history cannot);
   - PARK (neither; say what is lost).
   Recommend only. Do not change, stop or reword any test, and never read a sealed outcome.
3. Late entry on history (~70 min). NBA 2025-26 plus this season to 12-22, and MLB 2026 team totals: 500 games each, seed 1724, the two rungs nearest 50c at
   the first quote. Price plus fee for the same side at 24 h, 6 h, 2 h and the last quote before start. Paired difference, later against earlier, 90%
   game-clustered, for the favoured side (RIDE's proxy) and the other side (FADE's proxy). Outcomes are never read.
   Then: how much is spread narrowing, how much is price drift? This is a proxy for the frozen H-DESK tests and does not replace their looks; say so.
4. The one or two questions to spend this season on (~30 min). From step 2, propose at most two pooled questions with n, detectable effect, date and what each
   answer would change in the router. Then two or three for MLB 2027, with samples sized from 2,430 games, noting which 2026 history can pre-test now.

The bar: every one of the 64 rows has a call and a reason a non-statistician can follow.

Output: the new `BUDGET.md`, `RESULT_W172_4.md` and SPEC in `12_EXPLORATORY/evidence_budget/`, one DESK row (doctrine and theses.toml).

Handoff (/session-end): counts by call, the late-entry saving by sport and side with n, the proposed questions, tests you recommend parking, what was not
verified.
END OF BLOCK
```

### W172.5 — WHICH OF OUR INPUTS CAN ACTUALLY CHANGE A BET?

```
W172.5 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — SW-12 goal 3. We built engines, lineups, rest, referees and PAM. The engine split changed 0 routes (W169.4). Before adding another factor,
find out which inputs can move the router at all, why the rest cannot, and build the missing wire on one NBA path.
METHODS: M5 (ablation and replay of routing), M2 (what each factor means), M9. Work as the leading expert in decision systems.
Inputs:
- `src/prediction_market_bot/decision_trees/router.py` (Situation, Evidence, route), `leaf_map.py`, `leaf_map.json` (365 leaves, 252 NO_BET),
  `filter_splits.json` (411 splits, 36 kept), `filter_supply.py`, `coverage.py` (d6_layers). Repo read.
- `12_EXPLORATORY/market_calibration/rows.parquet`: NBA mids and spreads by horizon, 2026-10 to 12-22. DROP the outcome column `y` on load; routes are
  counted here, nothing is scored, so no sealed result is read. No pull in this block.

Known limits: (added after sending, for the record) a kept filter split can re-arm a NO_BET leaf (GG-2079), so a filter counted here as "changes a route" may do it
that way; the NHL precomputed-filter stamp (GG-2078) does not touch NBA.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M5; `12_EXPLORATORY/engine_split/RESULT_W169_4.md` and `replay_w169_4.py` beside it (how rows become
Situations); `12_EXPLORATORY/nba_depth_pool/RESULT_W171_5.md`; DOCTRINE section 1.

1. Baseline (~30 min). Turn the NBA winner, total, spread and team-total rows into Situations and route them with the shipped maps. Report arms by family and
   band, and the top reasons for NO_BET with counts.
2. Move one input at a time (~55 min). For each input the router accepts (engine probability up and down 5c, engine_delta, each filter family, depth leaves,
   prop leaves, move, spread), set it to its most extreme real value and count how many routes change. Do it with the shipped switches, then with every
   switch on in a scratch process only.
3. Say why (~30 min). One row per input: changes routes today / only with a switch (name it) / cannot (name the line of code or the empty map that stops
   it). Include the ones built and never read: `game_routes.py`, `src/prediction_market_bot/nba_engine/availability.py`,
   `src/prediction_market_bot/archive_intake/nba_refs.py`.
4. One path, end to end (~50 min). Pick the NBA family with the most usable leaves. New `scripts/path_trace.py` takes one row and prints all seven layers in
   order: simulated price, market state, factors, arm chosen and why, that leaf's held-out net, size, order and fill, then the result. A missing layer
   prints MISSING and the file that should fill it. Build the single most valuable missing wire as a challenger, default OFF, with a test that routing is
   byte-identical while it is off.
5. Box key (~15 min). Add `path_trace_read` (new, read-only, MemoryMax 200M) to `scripts/box_tasks.py`: 20 finished NBA decisions, one line per layer.

The bar: every built NBA input has a one-line answer to "can this change a bet today?"

Output: `12_EXPLORATORY/route_ablation/RESULT_W172_5.md`, the script, the wire and tests. No DESK row unless a hypothesis was tested.

Handoff (/session-end): inputs by answer, the count of routes each can move, the wire built, which layers are MISSING on the chosen path, TO RUN
`path_trace_read`, what was not verified.
END OF BLOCK
```

### ADDENDUM TO 172.1, 172.2, 172.3 AND 172.4 — THE FEE TABLE IS WRONG (12-23 02:45Z; paste into those four terminals)

```
ADDENDUM - FEES. src/prediction_market_bot/quant/kalshi_fees.json is out of date. Read from Kalshi's series endpoint 12-23. Use these in your block instead of
money.fee(), and rescore anything already scored:
- Taker, every NBA, NFL, NHL and MLB series: 0.07 x p x (1-p) a contract. MLB is back to full fee since 12-14; the table still says half.
- Maker: 0.0175 x p x (1-p) on KXNBAGAME, KXNBASPREAD, KXNBATOTAL, KXNFLGAME, KXNFLSPREAD, KXNFLTOTAL, KXNHLGAME, KXMLBGAME. Zero on team totals,
  props, NHL spread and total, MLB spread and total.
Do not edit money.py or kalshi_fees.json: block 172.6 owns them. State the fees you used in your RESULT. Everything else in your block stands.
```

### W172.6 — ONE FEE, READ FROM KALSHI, AND AN ORDER LOG THAT NEVER LOSES A ROW

```
W172.6 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — SW-12 goal 4. Every execution number rests on two things: the fee we charge ourselves and the order log we read back. Both are wrong today.
The fee table shows no maker fee on NBA game lines and half the MLB fee. Fix both at the root so the next wave can measure execution without asterisks.
METHODS: M3 (cost accounting), M9 (append-only logs, loud failure). Work as the leading expert in trade cost and order reconciliation.
Inputs:
- Kalshi `/series/<S>` (fee_type, fee_multiplier) and `/series/fee_changes?show_historical=true` (dated changes), base URL in the wave header, no login. A pull of
  about 80 calls at 1.2 s, 2 minutes. Read 12-23: `quadratic` = taker only; `quadratic_with_maker_fees` = taker plus maker;
  `quadratic_with_combo_maker_fees` on KXMVECROSSCATEGORY and KXMVESPORTSMULTIGAMEEXTENDED; plain `quadratic` on KXMVENBASINGLEGAME.
- `src/prediction_market_bot/quant/money.py`, `src/prediction_market_bot/quant/kalshi_fees.json`, `tests/test_w92_2_fees.py`. Repo read.
- Gap log entries GG-2167, GG-755, GG-402, GG-675, GG-2024, GG-2065. Repo read.

Known limits: `kalshi_fees.json` is out of date; replacing it is this block.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M9; those six gaps in full; the frozen-test list in HYPOTHESIS_DOCTRINE.

1. The table (~45 min). New `scripts/refresh_kalshi_fees.py` rebuilds `kalshi_fees.json` from the endpoint for every series our code names, with fetch time and
   effective dates, so a past trade gets the fee of its day and a new one today's. Cover combo prefixes and shards (GG-2167). A series that is not in the
   table must raise or print UNLISTED and be counted, never silently cost zero. No new cron: it is run by hand and by the wave close.
2. Blast radius BEFORE switching (~35 min). List every caller of fee, fee_rate, fee_multiplier and `costs.py`, and every committed result that used a wrong fee:
   which series, which side, cents a contract, and whether the conclusion could change. Name the frozen tests (H-POOLED-1, H-EXEC-4, router-v2 / LEAF-MAP-FWD, the
   three H-DESK) and prove each one's scorer gives the same numbers on a fixture. If any would change, keep its old fee pinned by version and report it to the
   window. Never alter a frozen test.
3. One fee in the code (~35 min). Point the inlined copies in `src/` (GG-755 lists them; `paper_trader.py`, the `run_*` runners, `coherence.py`,
   `pregame_shadow/fees.py`) at `money.py`, with a test per site that the number is unchanged where the multiplier is 1. A test fails if a new inline copy appears
   in `src/`. Leave frozen scoring code alone and say so.
4. The order log (~40 min, GG-675). `demo_fill_policy.py` drops an audit row when the write fails, never retries a failed cancel, and `kalshi_client.py` returns a
   partial page as if it were complete. Make each one loud and counted: failed write to stderr plus a counter, a bounded cancel retry, ok=False on a partial read.
   Test each failure. No change to what is ordered, its price or its size.
5. The readers (~20 min). GG-2024: `scripts/d6_trace_read.py` uses the complete fill join, as `d6_read` does. GG-2065: the dashboard parser reads every row of the
   fill join, the earned-leaf row included.

The bar: `fee_multiplier` matches Kalshi's endpoint for every series in our code, and no lost write, failed cancel or partial read can pass silently.

Output: the code and tests, `12_EXPLORATORY/fees_exact/RESULT_W172_6.md` with the blast-radius table, the six gaps resolved or updated with evidence.

Handoff (/session-end): series whose fee changed and by how much, results that need restating, frozen tests proven unchanged, gaps closed, TO RUN
`fill_join_read` and `d6_read` (the window runs them), what was not verified.
END OF BLOCK
```

### W172.7 — CLEAR THE BOX AND LAND THE STRANDED MLB ENGINE

```
W172.7 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING — the wave's one. RUNNING R1 / R2, and D4 for MLB. Approved installs wait on evening memory; two installers and a silence alarm would misfire
the day we use them; and finished MLB engine work has sat in an open PR since 12-17. Close all three so the next wave starts on a clean box.
METHODS: M9 (peak memory, streaming, lock behaviour). Work as the leading expert in small-server reliability.
Inputs:
- `04_EXECUTION/BOX_TASKS/results/20261222T045740Z_mem_sample_read.md` (hourly minimum and the top two processes). Repo read.
- `11_MEMORY_HANDOFF/SESSION_HANDOFF_20261223T0136Z_W171_3.md` (the combo writer is already cut; do not redo it). Repo read.
- PR #800, branch `session/20261216T032137Z-w160-3-mlb-board-draws`: new `board_draws_v1.py` and `bullpen.py`, park factors, a 2,429-game backtest. Repo read.
- Gap log entries GG-1773, GG-1774, GG-2030, GG-2059, GG-2080. Repo read. No pull from any site in this block.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M9; those five gaps in full; ADR-0074 (surface grows only on green).

1. The evening overlap (~70 min). The gate is 280 MB free at every hour 00Z-07Z; 12-22 read 216 / 167 / 220 MB at 00Z / 01Z / 02Z. In the hours under the floor the
   big ones are `run_pregame_shadow.py` (150-185 MB), the `nba_engine` live arms (about 145), `thin_market_depth_capture.py` (up to 230),
   `run_nhl_shadow_staked.py` (139) and `scripts/web_dashboard.py` (136). For each: does it load everything before asking whether a game is due (GG-1773)? Ask
   first and exit early. Then stream or project columns. Then, only if still needed, move cron minutes so two never peak together, keeping every pre-start read a
   test depends on. Fixture peak before and after, rows byte-identical, projected minimum hour by hour.
2. No silent lock loss (~15 min, GG-1774). Every `flock -w` line in `deploy/` writes one line when it gives up. Audit all lanes and list them.
3. Two traps (~30 min). GG-2080: `scripts/nfl_inplay_install.py` must replace its cron block, not add a second one; apply the prepared patch in
   `12_EXPLORATORY/nfl_inplay_switch/patches/flip_1_capture.patch` for the installer only and turn nothing on. GG-2059: the in-play silence probe must not read
   healthy on capture rows alone. Then say in one paragraph what it takes to un-blind H-INPLAY-NFL-1, whose recorder has written nothing since 12-04.
4. Land #800's work (~50 min). New branch from main, bring its code, tests and result over by hand (its gap and log files conflict; keep main's and add its
   lines). Check that nothing on main replaced it since, that every new behaviour is default OFF, and that the MLB forecasts running today are byte-identical.
   Carry over its finding in plain words: the engine prices 2026 totals about 7 points low and batter props about 3 points high.

The bar: a projected minimum of 280 MB or more at every hour 00Z-07Z, or the exact hours that still fail and what is left in them.

Output: code and tests, `04_EXECUTION/MEMORY_W172_7.md` (new), five gaps resolved or updated with evidence, #800's work in this block's PR.

Handoff (/session-end): before and after by process, projected hourly minimum, lock lines changed, what #800 added, TO RUN `mem_sample_read` a day after
deploy, what was not verified. No install and no switch turned on.
END OF BLOCK
```

### W172.8 — HYGIENE SWEEP: STRUCTURE AND CONCEPTS, ACROSS THE WHOLE PROJECT

```
W172.8 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING (OPERATOR-REQUESTED) — "strictly for a hygiene check. Across the board sweep with the project -- both structural and conceptual. Give it tools
to address what can be addressed in its window -- everything else comes to you for the next wave." Fix what is safe now; hand the window a ranked list of the rest.
METHODS: M9 (scripted scans before opinions), M4 (a finding counts only with its evidence). Work as the leading expert in auditing large research codebases.
Inputs:
- `scripts/doctrine_freshness.py`: 11 files past 14 days. `scripts/hypothesis_registry_check.py`: 8 of 126 pre-registration files have no registry row.
- `scripts/doc_registry.py`, `scripts/gap_sweep_triage.py`, `scripts/runtime_registry.py`, `scripts/running_inventory.py`, `scripts/proof_scoreboard.py`,
  `scripts/forward_look_ledger.py`, `scripts/check_register_parity.py`. Repo read.
- The window's scan of 12-23 03:05Z: 56 dead file references in 19 live docs (LOOK_DAY.md 13, TODO_NEXT.md 9); 20 `src/` modules and 101 of 416 scripts that no
  other code or deploy file names; TODO_NEXT.md at 299 KB although its own header says it is no longer the live list. No pull from any site in this block.

Known limits: `runtime_registry.py` status can say "paused" for something that is installed (GG-2013), so status alone never proves what runs;
`running_inventory.py` maps its probes from the repo and was never fully checked against the box. Treat both as leads. The window reads the box.

READ FIRST: COMMON_RULES.md; `CLAUDE.md`; `02_ARCHITECTURE_DESIGN/DOCTRINE.md` in full; "Whole-project view" in `04_EXECUTION/ACTIVE_QUEUE.md`. You are judging
the project against those three.

HOW TO WORK. Scan with scripts first, read second. You may run up to four read-only helper agents in parallel, one per part below; you are the only writer.
Every finding is one row: what, evidence (file and line, or command output), why it matters, FIXED or FOR THE WINDOW, and its cost if left alone.

1. Structure (~50 min).
   - Dead ends: for each of the 20 modules and 101 scripts, is it run by hand, by a box key, by a test only, or by nothing? Classify; delete nothing.
   - Dead references in live docs, stale counts, two files stating the same fact differently, a generated file edited by hand.
   - Switches, cells, box keys and registry entries that point at something that no longer exists.
   - Tests that cannot fail: no assertion, always skipped, or skipped on every machine we run.
2. Concepts (~60 min). This is the part no script does.
   - Does the code do what DOCTRINE says? Take its ten strongest claims (arms, layers, three phases, unit of testing, horizon, Kelly 0, frozen tests) and find the
     code that carries out each. Say: built, partly, or only written down.
   - Contradictions between DOCTRINE, CLAUDE.md, ADRs, the frozen addenda and code. Known: two frozen addenda say a RULED_OUT look closes the FADE arm; DOCTRINE
     says no arm closes. Quote both sides of each one.
   - Retired ideas still steering code or live docs: the evaluations-per-game target, Polymarket work, "beat the market" as the goal, "no edge" as a verdict.
     Dated quotes and archives are history and stay.
   - Parts that do not feed each other: something produced that nothing reads (engines, PAM, Muse, qualitative data, edge map, capacity, risk). Name the missing link.
3. Tests and evidence (~25 min). Add a registry row for each of the 8 unregistered files, stating its true status. Three are committed, not drafts:
   EXP-NHLINPLAY-002, the EXP-NFLINPLAY-003 addendum and EXP-MLBENGINE-SPLIT-2027 (it may sit under another name). Say whether any was collecting or due a
   look that nobody was tracking. Change no test.
4. Fix (~35 min). Fix now: dead references, wrong counts, missing rows, stale generated files, mislabelled status, a guard for any class of error found three times
   or more. Re-review the 11 stale files against DOCTRINE; correct what is wrong before changing a date. Never re-date a file you did not read.

DO NOT: delete or move files; edit DOCTRINE.md, CLAUDE.md, ACTIVE_QUEUE.md, the backlog, ADRs, frozen tests or scoring code; touch files owned by 172.1-172.7; change
what is ordered, priced or routed; open a gap for something that is not consequential now. Those go on the list for the window.

The bar: every finding has evidence, every fix is in the PR, and the window's list is ranked by what it costs us, ten items at most in the top tier.

Output: the new `04_EXECUTION/HYGIENE_W172_8.md` (three parts: fixed, for the window ranked, looked at and clean), the fixes, any new guard with its test.

Handoff (/session-end): counts found, fixed and handed over; the three findings that matter most in plain words; what you did not get to; what was not verified.
END OF BLOCK
```

## ✅ Wave 171, closed 2026-12-23 02:20Z (landed as #869)

| Block | Result |
|---|---|
| 171.1 | Every live test has a state: 41 OK, 13 no recorder, 8 cannot reach their n, 1 past its date, 1 per-leaf. No unread look. |
| 171.2 | Selling long combos: the rule survived on 7 trades only; the looser quote rule lost 8.5c and 2.8c a contract. H-COMBO-SELL-1 parked, not frozen. |
| 171.3 | Combo writer memory cut about two thirds on a Mac fixture (box not measured); per-day logs; six switch groups worth turning on. |
| 171.4 | Thin markets: 0 of 17 cells pass. Hypothesis closed (T3 on these families, parked for R&D). |
| 171.5 | PAM + rest pooled: -0.57c a game [-1.32, +0.21]. H-DEPTH-NBAPOOL-1 closed, parked for R&D. |

## Needs your decision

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

