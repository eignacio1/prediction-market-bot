# Active queue — the only prompt file to read

> **SW-10 · Wave 146 (12-05 02:15 PT): six Sonnet blocks, 146.1-146.6 (146.5-146.6 added 08:40 PT), five pillar + one plumbing, all independent. Wave 145 closed: first forward verdicts (1 leaf earned: NFL spread T3 favourite >= 80c, RIDE), profit bands live (0 cells on the regression basis), PAM WR split, A/B reader, markout fix. Gaps 212 -> 173. Muse dark to 12-07.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **214 (2026-12-05) → under 100** (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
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
Start with the 2 CRITICAL (GG-166, GG-170: MLB 2026 resolution; the season is over) and the 13 HIGH, then the 101 MEDIUM, then the 97 LOW.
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

**Verified against:** `origin/main` at the SW-9 handoff (2026-11-26 ~04:30 UTC, after the Wave 130 close commit 675a2366). Box facts
come from the box bridge: `STATE_OF_THE_BOT.md` (box read 2026-11-26T03:15Z), `DISTANCE_TABLE_W129.md`, and the install results of
11-26 02:52Z / 02:53Z.

| Fact | Value |
|---|---|
| Highest GG / T / ADR / EXP | **GG-2013** · **T-1752** · **ADR-0078** · EXP ids in 05_RESEARCH_EXPERIMENTS and 12_EXPLORATORY (newest: EXP-NBAPROPS-002, EXP-COMBOORD-001, H-DEPTH-PAM-5) |
| Gap log | **185 OPEN** · 349 headers = 349 status lines · no duplicate ids (live + archive) |
| Registry | **129 cells: 71 shadow · 1 active · 2 blocked · 1 dark · 54 not built** (CLAUDE.md Right-now, generated 11-26) |
| Surface (ADR-0074) | 97 registry-live · 0 unreviewed · 9 no-alarm with reasons · budget **GREEN** (02:53Z) · **GG-2013: registry "paused" is not proof a job is not installed** (evidence_weekly and nfl_inplay are installed but still marked paused) |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072). Kill switch ENFORCING |
| Installed this window's last day | `nfl_inplay_install` (02:52Z) and `nba_combo_shadow_install` (02:53Z, shadow + daily demo RFQ line), both approved by the operator by name in a terminal |
| Open PRs | #149 only (stale, from Wave 34) |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-10 from Wave 131, 2026-11-25 →**; SW-9 ran Waves 101 → 130. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-9 handoff, 2026-11-26, Wave 130 CLOSED** (SW-10 recomputes at the Wave 131 close). The table below was stale from 11-11 to this handoff; it was not recomputed
at the Wave 111-129 closes (window error W69). SW-10 recomputes it at every wave close.*

**Wave 132 close (SW-10, 2026-11-28 17:40 PT):** EXECUTION E1 / E2 / E3 now come from the complete fill join (`20261128T235303Z_fill_join_read`, all 3,715 post-epoch orders resolved): **E1 258 / 3,715 filled (6.9%)**: NBA 239 / 2,998, NFL 16 / 63, NHL 3 / 654 · **E2 +0.085 before / +0.075 after fees per filled contract (n 706 contracts)** · **E3 fills won 54.5% (n 253) vs non-fills 47.9% (n 3,362)**. Descriptive only; no frozen test reads this. H-EXEC-4 is the look (12-01). DEPTH: H-DEPTH-PAM-5 scorer built, 2,413 PIT archetypes shipped (`c1349b9`); NBA engine v4 matchup class merged flag OFF, EXP-NBAMATCHUP-001 pre-registered (#614). PLUMBING: main CI green (GG-2015 resolved); memory fixes #612 / #616 on the box, #617 NOT (deploy gap); box at 00:17Z 72 MB free, 35 OOM kills / 24 h, still RED. Distance table still not recomputed (no distance_read since 11-26); W133.1 runs it.

**Wave 131 close (SW-10, 2026-11-28):** the distance table below was NOT recomputed. This window can't run box reads, and W131's blocks ran no distance_read after their changes. W132.1 runs distance_read, d6_read and state_of_the_bot_read after tonight's slate; SW-10 recomputes the table from those results at the W132 close. Moved in W131: DEPTH D3, H-DEPTH-PAM-5 factor table frozen (`8505aad`, sha256 b7e51d99…70cc) · PLUMBING: memory fix merged (#609), not yet verified · EXECUTION: fill join merged (#608), first read pending. Box at 23:29Z 11-28: 131 MB free, 39 OOM kills / 24 h, budget RED.

### 📏 DISTANCE TO OPTIMUM — read this first (SW-10, Wave 133 close 11-28 22:40 PT; D6, B4 and box rows updated at the Wave 134 close 11-30 17:45 PT from box reads 12-01 00:22-01:33Z)

| Pillar | Measure | Now (source, date) | Moved since 11-26 (SW-10 start) |
|---|---|---|---|
| **BREADTH** | B1 cells logging / registered | **72 / 129** (registry; distance_read 11-29 05:49Z) | — |
| | B2 families logging / registered | **20 / 26** | — |
| | B3 bands logging | **4 of 5** (no T5) · T4NFL in-play installed 11-26 | — |
| | B4 props · parlays logging | **5 · 1**: NBA combo shadow writes (88 / 156 / 263 rows on 11-28). distance_read prints 0 because the registry lags (GG-2013 pattern). NFL combo shadow built, not installed (62 of 4,024 combos priced, 1.5%) | parlays 0 → 1 |
| **DEPTH** | D1 factor classes per pre-game model | personnel, team, venue. **NBA engine v4 adds matchup, merged flag OFF** (#614); counts once on | built, not on |
| | D3 challengers pre-registered | script 6. This window: H-DEPTH-PAM-5 table frozen + scorer; EXP-NBAMATCHUP-001; H-DEPTH-PAM-6 (NFL); EXP-NFLCOMBO-001; H-EXEC-5 (placement) | +4 |
| | D5 (b) applied | NFL 18 / 26 · NBA 11 / 17 · NHL 8 / 12 (SEATS 11-26) | — |
| | PAM | NBA 469 PIT archetypes + 2,413 PAM5 records on the box · **NFL 3,058 PIT records (QB / RB / WR / TE), logging flag OFF** · MLB / NHL none | NFL 0 → 3,058 |
| | **D6 wired end to end** | **19 / 129** (d6_read 12-03 03:20Z): NBA 7 · NHL 7 · NFL 5 · MLB 0 · multi 0. **NBA layer 1 15 → 24** (W137.2); the 12 NBA prop cells stop at layer 2 (market state, B-148) | layer 1 +9 |
| **EXECUTION** | E1 demo orders filled / placed | **453 / 6,931 = 6.5%**: NBA 421 / 5,833 (7.2%) · NFL 16 / 63 · NHL 16 / 1,035 (1.5%) (fill join 12-03 01:51Z) | more orders, same rate |
| | E2 P&L per filled contract | **+0.059 before / +0.049 after fees** (n 1,273 contracts, 451 settled; fill join 12-03). H-EXEC-4 forward export: +0.079, interval [-0.089, +0.202], 294 fills / 70 games | down from +0.075, interval spans 0 |
| | E3 fills vs non-fills win rate | **52.1% (n 451) vs 48.4% (n 4,677)**: no adverse selection visible | — |
| | **PRIZE** ($/day ceiling at $10k, real fills) | **$163 [-$213, +$539], spans 0; 0 / 54 cells judged** (capacity_read 12-03 01:45Z; W137.6). Ceiling, not sizing; Kelly 0 | new row (paper ceiling 11-20: ~$1,300) |
| **PROOF** | P1 · P2 | **25 / 49 · 25 verdicts routed** (12 hypotheses closed, 0 arms, 0 cells; engine JSON 11-28) | — |
| | P3 next looks | **H-EXEC-4 Look 2 Tue 12-08 10:00Z** (Look 1 = continue) · H-EXEC-5 switch-on: gate met, operator's call · EXP-045 2027-01-12 · H-DEPTH-PAM-6 end of 2027 season | Look 1 done |

**Box (W134.6, 12-01 00:22-00:45Z):** SURFACE BUDGET **GREEN** (97 live); 0 OOM kills since #633 (11-29 06:53Z); combo RFQ writing again (11-29 and 11-30: 12 quoted, 6 executed each). Slate-peak memory **not yet measured**: the 1/min sampler went live 12-01 00:44Z (first sample 105 MB, mid-slate). GREEN needs tonight's slate read. Five installs wait on it. NFL combo shadow prices 2,847 of 87,938 live combos (3.2%, was 0.2%), still not installed. Memory guardrails live (#638: alarm, install gate, ledger-read CI test, ADR-0079).

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.

**Wave 137 close (SW-10, 12-02 19:40 PT):** distance recomputed (`distance_to_optimum.py` + box d6_read 12-03 03:20Z). Moved: D6 NBA layer 1 +9; E rows refreshed from the fill join; PRIZE row added. The forest read: **the evidence rate binds** (W137.1 calendar). Wave 138 attacks it directly (138.1) and finishes the connectors 137.1 / 137.3 left open (138.2). Box GREEN read: after tonight's slate.

**Close notes (SW-10, 12-01 02:45 PT):** the distance table was NOT recomputed at the Wave 135 or 136 closes (rule 12). From W136.4 on, `distance_read` computes E1-E3 from the fill join and marks rows STALE after 7 days. The window recomputes the table at the Wave 137 close from one distance_read. PAM row correction: NHL now has 853 players / 1,814 PIT records (W136.2), not "none". **Box 12-01 (mem_sample_read 10:31Z, 587 samples since 00:45Z): min MemAvailable 29 MB at 10:24Z (run_nba_pregame_shadow_settle.py 519 MB), 30 samples under 250 MB, 0 OOM kills (swap absorbed it); at 10:31Z run_evidence_weekly.py rss 537 MB, peak 736 MB, swap 773 MB. NOT GREEN. The five installs were not filed.**

## ▶ NOW — WAVE 146 · SW-10 · four Sonnet blocks, 146.1-146.4 (operator 12-05 01:26 PT: "145 is finished ... set up next wave -- give me 4")

**Pillar count (W81): three pillar (146.1 PROOF / EXECUTION, 146.2 DEPTH connector, 146.3 BREADTH), one plumbing (146.4).**

**Wave 145 result (GitHub 12-05 ~09:45Z):**
- **145.4 (#716): the first verdicts.** LEAF-MAP-FWD's forward scorer ran its first look: 107 of 113 leaves, 3 of 3 family leads and
  2 of 4 pooled tests had reached judged n. 83 looks read (the box's output cap cut the rest; 29 more via #721).
  **1 leaf earned its arm: `L|NFL|NFL_SPREAD|T3|4|down`: NFL spread strikes 15-60 min before kickoff, favoured side at 80c or more,
  after the YES mid fell >= 0.5c; RIDE (buy the favoured side) +7.5c per contract [+4.5, +10.4], p 0.0005, 39 games, 116 rows,
  BH-rejected.** In the fit every row was NO-favoured, so in practice: buy NO on a spread strike whose YES is 20c or less, after the
  favourite firmed. A taker (paper) number. Its neighbours (65-80c bin +9.2c p 0.032; team total T3 bin 4 p 0.05) share games:
  correlated support, not independent confirmation. 82 routed away ("hypothesis closed, parked for R&D"); the 3 family leads span 0.
  **Window read 12-05 09:53Z (box at 910f758): the remaining 29 first looks, none BH-rejected** (BH pool 110; the earned leaf holds).
  Pooled per sport: NBA -1.1c [-2.5, +0.2], NHL -2.7c [-4.5, -0.9]: v1's routed arms, pooled, route to no bet ("parked for R&D").
- **145.1 on the box (profit_bands_read 09:53Z): 0 cells at any band** on the regression-backed, held-out basis (v1's pre-11-12 corpus);
  2 cells loose on realised fills (H-EXEC-4 Look 1, descriptive). The fit-rule overstates: predicted +1.9c, held out -1.3c. Wider spread at
  decision costs net in every arm (FADE -0.65c per 1c of spread, se 0.04). 81 of 82 armed leaves have no held-out games, so most leaves
  cannot be judged on that corpus at all (median detectable effect ~8c). Its strict band does not yet read LEAF-MAP-FWD's earned leaf (146.1).
- 145.3 (#718): NFL WR PAM archetype mix x pass defence, a logged split behind `PM_NFL_PAM_WR_SPLITS` (OFF).
- 145.1 (#717), 145.2 (#720), 145.5 (#719), 145.4's follow-up (#721): held by one CI check that skipped a test between 09:00 and 15:00
  UTC (GG-2055). **Window 12-05: the test pins its clock now (6c4d3d2); all four merged after green CI.** 145.1 = profit as loose / middle / strict bands on constants already pre-registered, D6 as a range. 145.2 = the Look 3
  cut and the A/B reader. 145.5 = the markout collector's fixture peak 266 → 52 MB.
- **145.5 found the markout collector has made nothing since 11-19** (`new_rows=0` every run; its input, shadow orders, ended 11-18): it
  reads ~116 MB of log and pages ~38k fills every 10 minutes for no output; top process at 6 of the 36 hours under 250 MB (12-01..12-05).
  Retiring it is your call (146.4 builds the task).
- Gap burner: OPEN 212 → 173 (GA-7..GA-9), working stray branches now.

**Pre-flight (WINDOW_RULES 26 + strategic audit 12-05 10:00Z: "rework 146.2", 8 must-fixes acted on).**
- The earned leaf was mislabelled (65-80c is bin 3; the earned leaf is bin 4, >= 80c). Fixed everywhere.
- 146.2 was rebuilt: the "next map" already has a pre-registered route (LEAF-MAP-V2-FWD: T-E earned pairs, then the operator's approval);
  what is missing is its scorer, and pot of gold's reachability.
- 146.1's decay watch could never alarm as drafted (router v2's e-process only gathers evidence FOR net > 0): now a mirrored test.
  Its stake draft now feeds D3's lift of NFL withholding after Look 2 (RIDE never crosses; the +7.5c is a taker number).

**Why these blocks / what they move:**
- 146.1 (B-185 + B-186): PROOF / EXECUTION. The first earned leaf gets what a desk gives it: a pre-registered decay watch, a measured
  capacity, and a stake-proposal pre-registration **drafted for you** (ADR-0076; nothing switches, Kelly 0).
- 146.2 (B-188 + B-178): PROOF / DEPTH D6, rule-25 connector (quant measurement into the trees). The LEAF-MAP-V2-FWD scorer (T-A: does
  no bet beat v1's arm; T-E: which leaf-arm pairs earn; the per-leaf arm table) so the next map can be built from earned pairs when you
  approve; plus pot of gold reachable from a leaf map (GG-2051) and a small addendum adding it to the arm table.
- 146.3 (B-181 + B-183): BREADTH B1 / B3, honestly. NHL in-play FLOW with a real flow adjustment (3 cells), and B1 counts a SHADOW cell
  only if its ledger wrote rows on its sport's last game day (the 8 NFL in-play cells, 4 ARITH + 4 identity FLOW, have written nothing
  since ESPN's 403, GG-2037).
- 146.4 (B-189, GG-2054): PLUMBING. The markout collector's retirement as a named task for your approval, and session_guard refusing to
  run a block from a checkout not on origin/main (the cause of the two vanished blocks).

**Pushback:** no new depth factor this wave: the depth that exists is still switched off, and the first earned leaf is worth more
attention than another split. 146.3 may lower B1 (honest count). Drift risk is real (the auditor's flag): what moves at close is
146.2's scorer (P1 / P2 for the challenger) and B1 made honest; the switch-ons are the window's as memory allows (145.5 just deployed).
**Surface:** 0 new crons / services (146.4 builds a retire task; it runs only on your approval). **Dependencies: none.**

**File owners (no overlap):**
- **146.1:** new `12_EXPLORATORY/earned_leaves/` (decay watch, capacity, the qualification PREREG draft), new `scripts/earned_leaf_read.py`,
  `decision_trees/evidence/profit_bands.py` (strict band reads the forward looks) and its test.
- **146.2:** `decision_trees/leaf_map.py` (decide: POT_OF_GOLD branch only), new `quant/leaf_map_v2_forward.py`, new
  `scripts/leaf_map_v2_forward_read.py`, new `12_EXPLORATORY/leaf_map_v2/POT_ADDENDUM.md` and results files. Not `shadow_route.py`.
- **146.3:** `scripts/nhl_inplay_shadow.py`, the three NHL T4NHL-FLOW cells in `market_type_registry.py`, FLOW entries in `SEATS/nhl.toml`
  + `NHL_SEAT.md`, `scripts/distance_to_optimum.py` (B1 only), new `12_EXPLORATORY/nhl_inplay_flow/`.
- **146.4:** `.claude/hooks/session_guard.sh` (and its test), the session-end check (`.claude/commands/session-end.md` step), new
  `scripts/demo_fill_markout_retire.py`. **Not** `scripts/demo_fill_markout_collector.py` (Look 2 loads it by path).
- **Shared, own line each, rebase:** `scripts/box_tasks.py` (146.1, 146.2, 146.4), `HYPOTHESIS_DOCTRINE.md` (own rows), the SHADOW pin (146.3 +3).

**Wave 146 common rules:** the Wave 145 rules hold. Pre-registration before any scored row. Kelly 0. Never "no edge". D1. Switch lines
ship OFF. **Nothing changes what H-EXEC-4 Look 2 reads before 12-08 10:00Z** (Look 2 imports: exec_fills.py, look_1_run.py,
exec_fills_export.py, fill_join.py, scripts/arm_orders_read.py, quant/inference.py, _fence.py, and by path
scripts/demo_fill_forward_report.py and scripts/demo_fill_markout_collector.py). Every new read streams; peak RSS measured, <= 60 MB
unless the block says otherwise (capacity_read.py hit 574 MB on 12-03). Added MB/day of any logged field measured (disk 75%, gate 80%). No time-dependent step ("TO RUN" in the
handoff). Confirm box HEAD contains your merge before claiming a read ran. **Push your branch and open the PR within your first 30 minutes
and after every step.** Docs Guard green on your merge commit. Needs-your-decision lines go in handoffs.

**Added 12-05 08:40 PT (operator: "Give me two more blocks to run"): 146.5 (PROOF) and 146.6 (DEPTH challenger). Pillar count now five pillar,
one plumbing. File owners below add to the list above; no overlap with 146.1-146.4. `scripts/box_tasks.py` is shared by 146.1, 146.2,
146.4, 146.5, 146.6 (own line each); HYPOTHESIS_DOCTRINE by 146.2, 146.6 (own rows).**
**Pushback (146.6):** it moves D3, not D6; B-148 (NBA props layer 2, D6) may be unblocked since props_arm_orders_install landed 12-04 and
is next. 146.6 goes first because the first earned leaf's definition is the open question.**
- **146.5:** `scripts/kalshi_settlement_crosscheck.py`, `scripts/run_nba_pregame_shadow_settle.py`, `scripts/nhl_shadow_settle.py` (the
  settle_source stamp only), `pregame_shadow/nba_settlement.py`, `pregame_shadow/settled_schema.py`, `scripts/assert_ledger_invariants.py` (settle_source only),
  new `12_EXPLORATORY/settle_second_source/`.
- **146.6:** new `quant/leaf_key_fav.py`, new `scripts/leaf_map_fav_read.py`, new `12_EXPLORATORY/leaf_map_fav/`. **Not** `quant/retro_route.py`
  or `decision_trees/leaf_map.json` (frozen; read-only).

### W146.5 — A SECOND SETTLEMENT SOURCE: KALSHI'S OWN RESULT FOR NBA GAME ROWS (B-177)

```
W146.5 - PROOF - NBA GAME-MARKET SHADOW ROWS SETTLE FROM FINALS ONE FREE SOURCE WRITES (API-NBA, 100 CALLS/DAY, SINCE ESPN 403s THE BOX);
WHEN ESPN DIED, NBA SETTLEMENT STALLED FOR TWO DAYS WITHOUT AN ALARM. KALSHI'S OWN MARKET `result` IS THE PAYOUT TRUTH, AND
scripts/kalshi_settlement_crosscheck.py (W59.2, GG-487) ALREADY READS IT - FOR NFL AND MLB ONLY. MAKE IT NBA's SECOND SOURCE (NHL ALREADY
SETTLES FROM KALSHI `result`, nhl_shadow_settle.py ~21-29) - MODEL: Sonnet
PURPOSE: PROOF. Every theoretical-net number (D6, the profit bands, the forward looks) rests on settled rows; one free source is a single
point of failure.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read kalshi_settlement_crosscheck.py, run_nba_pregame_shadow_settle.py
   (finals_index, typed_join), nhl_shadow_settle.py, nba_settlement.py, settled_schema.py, assert_ledger_invariants.py, GG-2033 / GG-2036,
   DATA_SOURCES.toml, D1 (SW-10). Kalshi only, public market data, rate-limited like the crosscheck.
1. Cross-check first (read-only): extend the crosscheck to NBA; on every NBA row already settled from finals, Kalshi result vs the
   assigned outcome, by date; disagreements listed (target 0), voids and pushes explicit. One fetch per market_ticker, an on-disk cache
   of settled results (never fetched twice), a per-run call cap, run time measured. A read-only box task, streaming, peak <= 60 MB.
2. Fallback behind `PM_NBA_SETTLE_KALSHI_FALLBACK` (pre-committed, OFF): a row whose game has no final after its settle window settles
   from Kalshi `result`, carrying the same y / p_clim / game_key fields as join_row (fixture proof), and `settle_source` ("finals" /
   "kalshi_result") on every new settled row, NBA and NHL (NHL stamps "kalshi_result"); schema + invariants check; append-only; finals
   first; rows settled today unchanged; preseason / non-regular rows keep excluded_from_judged_n. The settle script loads the key via
   load_logging_switches(). Report how many standing rows it would settle. The window switches it on only after step 1 prints 0
   disagreements and with a DECISION_LOG line on how the frozen scorers (LEAF-MAP-FWD, LEAF-MAP-V2-FWD read settled/) treat
   kalshi_result rows: in only for games in the finals scope, or filtered out until their looks close.
3. A finals-lag alarm (finals behind Kalshi results by more than a day, any sport) in the governance scan beside silent_arms: the settle
   cron's staleness alarm checks only log mtime, so a run that settles 0 new rows looked fresh, which is why 12-02 raised nothing.
4. Tests; merge on green; deploy_truth_read; run the cross-check. Handoff: agreement table, rows the fallback would settle now, what you
   did NOT verify.
END OF BLOCK W146.5
```

### W146.6 — CHALLENGER: MEASURE THE MOVE ON THE FAVOURED SIDE (THE EARNED LEAF'S OWN DEFINITION PROBLEM)

```
W146.6 - DEPTH D3 (A PRE-REGISTERED CHALLENGER) - v1's LEAF KEY (quant/retro_route.leaf_key) BINS THE FAVOURED SIDE'S PRICE BUT TAKES THE
MOVE ON THE YES MID. SO "down" MEANS THE FAVOURITE FIRMED WHEN NO IS FAVOURED AND WEAKENED WHEN YES IS FAVOURED: ONE LEAF HOLDS TWO
OPPOSITE SITUATIONS. THE FIRST EARNED LEAF (L|NFL|NFL_SPREAD|T3|4|down): IN THE FIT (117 ROWS) EVERY ROW WAS NO-FAVOURED (RIDE = MOMENTUM NET,
leaf_map.json ~4110-4127), SO THERE "down" MEANT "FAVOURITE FIRMED"; THE FORWARD ROWS' MIX IS UNVERIFIED. THE SAME KEY IS IN EVERY MAP (v1,
challenger_w141, leaf_map_v2, nhl_v2, nba_props_v2, mlb_2026_lookback). BUILD
THE CHALLENGER KEY ON THE FAVOURED SIDE, PRE-REGISTERED, WITHOUT TOUCHING v1 - MODEL: Sonnet
PURPOSE: DEPTH. Leaves that mean one thing each, so a tree split routes a situation, not a mixture.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read quant/retro_route.py (FAV_BINS and _bin ~82-87, the move ~62-77 and
   ~91-96, leaf_key ~98-99, side_net, dedupe ~52-57: moneyline keeps the higher-mid ticker, so it is YES-favoured by construction), decision_trees/leaf_map.json (v1, frozen), the LEAF-MAP-FWD PREREG and LOOKS.json, the
   LEAF-MAP-V2-FWD PREREG (challenger pattern), DOCTRINE §1.
1. quant/leaf_key_fav.py: the same bins, with the move signed on the favoured side (firmed / flat / weakened), same flat band. A table
   of how v1's leaves split under it (rows and games per new leaf), on the pre-11-12 corpus only; moneyline must come out unchanged (check).
   Every read projects each row to the ~12 fields it uses, streamed per ticker (the corpus is ~106k deduped rows; full dicts don't fit).
2. PREREG (before any forward row): the challenger's forward population from its commit, arms scored per leaf (RIDE, FADE, MODEL_FADE,
   MOMENTUM, POT_OF_GOLD where priced), judged n 15 games per leaf, BH q 0.10, "a later look needs a new pre-registration"; it switches
   nothing (the operator decides any map). HYPOTHESIS_DOCTRINE row.
3. Descriptive look-back on the pre-11-12 corpus only (excluded from verdicts): does splitting the earned leaf's neighbours by favoured-side
   move separate winners from losers? No forward row is read before its judged n.
4. A read-only box task (streaming, peak <= 60 MB measured, results to a file). Tests; merge on green; deploy_truth_read. Handoff: the split
   table, the PREREG, `pattern_sweep:` (every map with this key named, all frozen ones left untouched), what you did NOT verify.
END OF BLOCK W146.6
```

### W146.1 — THE FIRST EARNED LEAF: DECAY WATCH, CAPACITY, THE QUALIFICATION PREREG (B-185, B-186)

```
W146.1 - PROOF / EXECUTION - LEAF-MAP-FWD's FIRST LOOK (12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json) BH-REJECTED LEAF
L|NFL|NFL_SPREAD|T3|4|down (FAVOURED SIDE >= 80c, YES MID FELL >= 0.5c; RIDE +0.0750 [+0.0448, +0.1041], p 0.0005, 39 GAMES, 116 ROWS; IN THE
FIT EVERY ROW WAS NO-FAVOURED). THE PREREG: "the leaf keeps its arm and is a candidate for a stake proposal (needs its own pre-registration,
ADR-0076 gates; none here)". GIVE IT A WATCH, A SIZE AND ITS QUALIFICATION PRE-REGISTRATION - MODEL: Sonnet
PURPOSE: PROOF and EXECUTION: the first leaf with evidence gets what a desk gives it.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the LEAF-MAP-FWD PREREG and LOOKS.json (this leaf, and any other
   BH-rejected leaf in the window's close note), quant/retro_route.py (FAV_BINS, leaf_key, side_net, dedupe), decision_trees/evidence/
   sequential.py, placement_branch.py (RIDE never crosses), arm_orders.py ~203-211 (NFL per-leaf withholding, SW-10 D3), ADR-0076 §2,
   ADR-0072, B-140 and capacity_read.py (do NOT call its whole-ledger path), DOCTRINE §1, §8, DECISION_LOG D8 / D10.
1. Decay watch (B-185), pre-registered first: population = this leaf's rows with start_time_utc at or after the PREREG's commit, deduped
   as retro_route.dedupe. A mirrored e-process testing H0: net >= delta against net < delta (delta pre-registered: 0, or the look's lower
   bound +0.0448), increments by game start, prior fixed from the look's rows only; it alarms when it crosses 1/alpha. Closing-line value
   (entry price vs the last pre-start mid) reported beside it, as the fastest early sign. It never recomputes the frozen look.
2. Capacity (B-186): dollars per week at the far touch (taker), as a band from the lower bound to the mean (D8 / D10): fillable size from
   the books on its rows x net per contract x qualifying games per week on NFL's remaining calendar. Formula and numbers shown.
3. profit_bands' strict band reads LEAF-MAP-FWD's BH-rejected leaves (it printed 0 on 12-05 while one leaf had earned): fix it in
   evidence/profit_bands.py and its test, so D6's range shows the earned leaf at the strict end.
4. The ADR-0076 §2 qualification PREREG for this leaf's demo fills once D3 lifts NFL withholding after Look 2: placement stated (rest per
   ADR-0072 / H-EXEC-5, or a taker variant kept out of the W144.3 A/B population), judged n, win rule, stop rule. Committed as DRAFT for
   Earl (a Needs-your-decision line); nothing switches, Kelly 0.
5. One read-only box task (earned_leaf_read: streaming, peak <= 60 MB measured). Tests; merge on green; deploy_truth_read; run it.
   Handoff: the watch's state, CLV, the capacity band, the draft's path, what you did NOT verify.
END OF BLOCK W146.1
```

### W146.2 — CONNECTOR: THE LEAF-MAP-V2-FWD SCORER, AND POT OF GOLD REACHABLE (B-188, B-178)

```
W146.2 - PROOF / DEPTH D6, RULE-25 CONNECTOR - THE NEXT MAP ALREADY HAS A PRE-REGISTERED ROUTE: LEAF-MAP-V2-FWD (12_EXPLORATORY/leaf_map_v2/
PREREG.md): T-A (DOES NO_BET BEAT v1's ARM), T-E (A LEAF-ARM PAIR EARNS: LOWER BOUND > 0, BH q 0.10) AND THE PER-LEAF ARM TABLE; A SWITCH
NEEDS LEAF-MAP-FWD READ OUT, AN EARNED T-E PAIR, AND THE OPERATOR'S APPROVAL. ITS SCORER WAS NEVER BUILT. AND LeafMap.decide RETURNS NO_BET
"unknown_arm:POT_OF_GOLD" (GG-2051). BUILD BOTH - MODEL: Sonnet
PURPOSE: PROOF and DEPTH: the measured arm per leaf ready for the next map; every arm, pot of gold included, reachable from a leaf.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the LEAF-MAP-V2-FWD PREREG word for word, the LEAF-MAP-FWD PREREG,
   quant/leaf_map_forward.py (W145.4, the pattern), quant/retro_route.py (side_net, extra_nets), decision_trees/leaf_map.py,
   longshot_bias.route_side, scripts/candidate_arms_read.py (descriptive only), DOCTRINE §1, §6, GG-2051.
1. The scorer, exactly as pre-registered: forward rows from its freeze, each in its challenger leaf; the arm table (all four arms per leaf,
   descriptive); T-A and T-E with judged-n gates (counts only below n; scored once when n is reached; BH across tests at n). A read-only
   box task, streaming, peak <= 60 MB, output bounded (the 60 KB result cap cut W145.4's run: write results to a file, print a summary).
2. POT_OF_GOLD in LeafMap.decide: side = longshot_bias.route_side(BUY_LONGSHOT, mid), as retro_route.extra_nets; NO_BET
   "pot_needs_longshot_price" when it returns None (mid 15-85c). v1's decisions byte-identical (it carries no POT leaf). Test.
3. A small addendum PREREG (POT_ADDENDUM.md; the frozen PREREG's four-arm list is not edited) adding POT_OF_GOLD to the arm table,
   population from its own commit; HYPOTHESIS_DOCTRINE row.
4. Tests; merge on green; deploy_truth_read; run the read. Handoff: tests at n, any earned pair, the arm table's summary, what you did NOT verify.
END OF BLOCK W146.2
```

### W146.3 — BREADTH, HONESTLY: NHL IN-PLAY FLOW, AND B1 COUNTS ONLY CELLS THAT WRITE (B-181, B-183)

```
W146.3 - BREADTH B1 / B3 - THE THREE NHL T4NHL-FLOW CELLS STAY NOT_IMPLEMENTED (NO FLOW ADJUSTMENT EXISTS). B1 COUNTS EVERY SHADOW CELL,
INCLUDING THE 8 NFL IN-PLAY CELLS (4 T4NFL-ARITH + 4 T4NFL-FLOW, THE FLOW FOUR AN IDENTITY COPY) THAT HAVE WRITTEN NOTHING SINCE ESPN BEGAN
403ing THE BOX (GG-2037). BUILD NHL FLOW FOR REAL, BEHIND PM_NHL_INPLAY_FLOW (PRE-COMMITTED, OFF), AND MAKE B1 HONEST - MODEL: Sonnet
PURPOSE: BREADTH. More cells that really log, and a count that says logging only when rows exist.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read nhl_inplay_shadow.py (STATE_FILE ~198, the NHL data rule at the top),
   EXP-NHLINPLAY-001 / -002 PREREGs, run_nfl_inplay_shadow.py (flow_identity), GG-2037 (option b, the API-Sports T5 path, is the operator's
   open W140.1 call: do not decide it), distance_to_optimum.py (B1, distance_read), market_type_registry.py (~1088), SEATS/nhl.toml.
1. NHL FLOW: the mid's move over the last k minutes beyond ARITH's own price change, shrunk, capped; k, shrink and cap fixed in the PREREG
   (not fitted) before any row; HYPOTHESIS_DOCTRINE row. History in its own bounded, pruned state file (not _last_state.json); never read a
   ledger whole per pass. FLOW rows in their own files; ARITH and T5 rows byte-identical (fixture proof). Memory per pass <= 5 MB; MB/day.
2. Registry: the three FLOW cells to SHADOW when rows exist (the window flips if the key is off at merge); SHADOW pin +3; seats + render.
3. B1, honest: per cell, the ledger's last row time against its sport's last game day, computed on the box in distance_read; "n/a" off
   the box, never 0. Identity-copy cells shown separately. Old and honest B1 both printed for one wave.
4. Tests; merge on green; deploy_truth_read. Handoff: FLOW rows, MB/day, B1 old vs honest, what you did NOT verify.
END OF BLOCK W146.3
```

### W146.4 — BOX HYGIENE: THE IDLE MARKOUT COLLECTOR'S RETIRE TASK, AND NO MORE LOST BLOCKS (B-189, GG-2054)

```
W146.4 - PLUMBING - (a) W145.5: demo_fill_markout_collector HAS WRITTEN new_rows=0 ON EVERY RUN SINCE 11-19 (ITS INPUT, shadow_order EVENTS,
ENDED 11-18) WHILE READING ~116 MB OF LOG EVERY 10 MINUTES; TOP PROCESS AT 6 OF THE 36 HOURS UNDER 250 MB (12-01..12-05). (b) GG-2054: TWO
BLOCKS (W139.2, W142.5) COMMITTED ON A MAC CHECKOUT 1,105 COMMITS BEHIND AND NEVER REACHED MAIN; THEY SKIPPED STEP 0 - MODEL: Sonnet
PURPOSE: PLUMBING (the one slot): memory headroom for the switches, and no more lost blocks.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the W145.5 handoff, deploy/cron.demo_fill_markout, RUNTIME_REGISTRY's
   entry and its staleness alarm (~1154), the *_install / uninstall pattern in scripts/box_tasks.py, scripts/arm_orders_read.py (it loads the
   collector by path), fill_join (arm-order markouts / E3), .claude/hooks/session_guard.sh, scripts/claim_session.sh (~47-49, GG-419),
   .claude/commands/session-end.md, GG-2054, branch rescue/mac-w120-2-20261205's README.
1. Retire task demo_fill_markout_retire, run ONLY after Earl approves it by name and not before 12-08 10:00Z: removes the cron line only
   (the file stays; Look 2 and arm_orders_read load it); a readback proves the line is gone; the registry entry flips to retired and its
   staleness alarm is removed only in the change that follows the readback. First confirm arm-order markouts and E3 are covered by
   arm_orders_read / fill_join (the collector reads only shadow_order events). The approval line goes to Earl.
2. Lost blocks: the guard fires at session start only (not before every commit: main takes ~100 commits a day), measures behind from the
   merge-base, warns (not refuses) when the fetch fails; and session-end refuses to write a handoff until the session's commits are on
   origin/main (`git branch -r --contains`), which is the real failure. Tested on a stale fixture repo.
3. Tests; merge on green. Handoff: the approval line for Earl, the guard's behaviour, what you did NOT verify.
END OF BLOCK W146.4
```

---

## Needs your decision

> **DRAFT 12-05, your call (W146.1):** the first earned leaf's demo-fill qualification (`12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`).
> (1) Placement: **taker variant for this leaf only (recommended)**, or leave RIDE resting. (2) Lift the NFL withholding for **this leaf only
> (recommended)**, or for all NFL per-leaf leaves as D3 reads today. Accepting changes nothing by itself: the build (a leaf-scoped crossing rule,
> an order tag the placement A/B excludes) is its own block, Kelly stays 0, and it qualifies a leaf, not the NFL book or G6.

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **Decided 12-04 15:35 PT (D8, D9):** D6 profit is to be "regression backed against quant mechanics based on the type of bet that's being
> made, market, size etc etc" (B-179, next wave); interim counts reported as both numbers. NFL engine v3: "yes - switch NFL on" (ON).
> **Decided 12-04 15:39 PT (D10):** "our ACCEPTANCE for "profitability" can be banded ... we can proceed with a range". D6 is reported as a
> range (today 1-14 cells, interim); B-179 pre-registers the band edges on the regression-backed estimate.

> **New 12-05, your call (from W146.4 when it lands):** retire the idle markout collector (`demo_fill_markout_retire`, not before 12-08 10:00Z).
> It has written nothing since 11-19 and reads ~116 MB of log every 10 minutes.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **Decided 12-03 16:33 PT** (operator: "proceed w recommendations for these operator decisions"; DECISION_LOG SW-10 D1-D4):
> 1. ESPN (GG-2033): no routing around the block; tips from a vendored schedule (W139.1); other ESPN consumers get permitted sources or GGs.
> 2. Leaf map (GG-2010): v1 stays frozen until LEAF-MAP-FWD's judged n; v2 is a pre-registered shadow challenger after W139.2's brief.
> 3. NFL per-leaf withholding: stays on until Look 2 (12-08 10:00Z), switched off in the first wave after.
> 4. Pot-of-gold weekly: `evidence_weekly_install` with PM_POT_OF_GOLD_ARM=1, approved; filed by the window once the budget is GREEN.

> **W139.1 (12-04), one line to confirm:** the vendored NBA tip times come from the `sportsdataverse-data` GitHub release (MIT; ESPN's schedule republished there, which the box already reads for its event store), not from an ESPN or NBA host. If you want a league-published file instead, say so and only the by-hand builder changes (GG-2040). The two ESPN hosts that still answer the box (`site.web.api.espn.com`, `sports.core.api.espn.com`) were NOT used. NFL kicked off 12-04 01:15Z with no injury snapshot and no in-play feed (GG-2037); nothing can recover that game.

> **W140.1 (12-04), a source decision for the NFL in-play pricer (GG-2037):** it is installed and live (your 11-25 approval), but it cannot see which game is live: its game list is the ESPN scoreboard (`site.api.espn.com`), which 403s the box. It now logs BLIND instead of IDLE. No permitted source for a live NFL game list exists in the repo (nflverse is post-game only). Two ESPN hosts still answer the box and were NOT used under your 12-03 rule: `site.web.api.espn.com` (scoreboard) and `sports.core.api.espn.com` (the plays feed it already reads once it has a game id). Choose: **(a)** permit one of them for the in-play pricer's game list only; **(b)** the window finds a non-ESPN free live feed (none known); **(c)** leave it BLIND until ESPN lets the box back. Under (b) or (c) the ~12-15 EXP-NFLINPLAY-001 forward look cannot reach its n (>= 40 games) this season. The injury snapshot and the position resolver no longer need ESPN (nflverse injuries / schedule; Kalshi settlement).

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **W134.6 (2026-12-01): combo RFQ writing rows, 0 OOM kills since #633, budget GREEN, but slate-peak memory unmeasured, so NOT GREEN; 0 of 5 installed.** `mem_sample_install` approved and DONE 00:44Z (logger live, once a minute, read-only, removable with `mem_sample_uninstall`). Next: after one full slate run `mem_sample_read` + `box_memory_read_w134`; GREEN gates the five installs. No yes needed from you now.
>
> **OPEN:**
> - **Muse's GitHub token expires ~2027-02-28** (fine-grained, sports-intel-archive only, made 11-30). Renew it before then: same steps, paste the new one into Muse's Settings → Secure store.
> - **Muse's git transport (Muse, 11-27):** Muse's runtime strips the SSH setting from its git config on every call, so Muse can't pull its queue or push snapshots. Fix it on Muse's side before runs resume Mon 11-30: allowlist that setting there, or give Muse HTTPS access with a token scoped to the archive repo only. Window recommends the scoped HTTPS token; never disable the safety wrapper.
> - ~~SW-9's Monday check-in~~ DONE 2026-11-25 20:49 PT: cancelled (operator); re-scheduled into SW-10's chat for Mon 11-30 21:00 PT (`trig_01F9qqN998ufNNN7w9Vo1WXU`).
> - Muse goalie / referee files on the box (W129.1): (a) read-only token in box .env, or (b) vendor small files at a pinned SHA. Window recommends (b), pinned past 11-24 after Muse resumes.
> - Long-carried: GG-529 (EXP-038 second look before January) · leaf map v2 promotion (GG-2010) · PM_LEAF_MAP_VERSION is yours.
> - **Markout collector cron minute (W145.5, 12-05):** `deploy/cron.demo_fill_markout` runs `4-54/10`, so :14 :24 :44 :54 land on the same minute as `nba_player_points_t3`
>   (`14,24,44,54`). The memory cut makes the overlap cheap (peak ~52 MB on the fixture vs 266), so this is tidiness, not urgency. Candidate: `9,29,49 * * * *` (every 20 min; the only
>   other jobs on :29 / :49 are the daily 13Z `nhl_event_store_refresh` and the 13:49 job). A 20-min cadence delays a +30 min markout by under 10 min. There is no install task for this
>   cron yet; it needs a `demo_fill_markout_cron_install` box task built first, then your approval of that name. **Also yours:** the job has written 0 new rows since 11-19 06:24Z
>   (no shadow orders logged after 11-18 00:51Z); retire it or keep it for when shadow orders return.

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

